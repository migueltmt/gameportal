import json
import os
import sys
import tempfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
TMP = tempfile.mkdtemp()
os.environ.update(PORTAL_DIR=TMP + "/portal", INSTANCES_DIR=TMP + "/inst", CATALOG_DIR=str(ROOT.parent / "catalog"),
                  PORT_PROBE="0", PORTERO_TOKEN="x" * 20)

from fastapi.testclient import TestClient  # noqa: E402

from app import auth, catalog, checks, config, db, main, portero  # noqa: E402


@pytest.fixture()
def client(monkeypatch, tmp_path):
    db.init(":memory:")
    monkeypatch.setattr(config, "INSTANCES_DIR", tmp_path / "inst")
    monkeypatch.setattr(auth.config, "PBKDF2_ITERATIONS", 1000)
    monkeypatch.setattr(checks, "meminfo_mb", lambda path="/proc/meminfo": {"total_mb": 16384, "available_mb": 8000})
    calls = []

    async def fake_call(method, path, body=None):
        calls.append((method, path))
        if method == "POST" and path == "/v1/containers":
            return {"id": "cid1", "name": "gp-" + body["instance_id"]}
        return {}

    async def fake_pull(image):
        yield {"id": "a", "status": "Downloading", "progressDetail": {"current": 50, "total": 100}}
        yield {"id": "a", "status": "Downloading", "progressDetail": {"current": 100, "total": 100}}

    async def fake_logs(cid, tail=200):
        return "all good\nERROR something broke\n"

    monkeypatch.setattr(portero, "logs", fake_logs)
    monkeypatch.setattr(portero, "call", fake_call)
    monkeypatch.setattr(portero, "pull", fake_pull)
    with TestClient(main.app) as c:
        c.calls = calls
        yield c


def login(c):
    assert c.post("/api/auth/setup", json={"password": "supersecret"}).status_code == 200


def test_catalog_validates():
    assert "project-zomboid" in catalog.load_all()


def test_auth_flow_and_lockout(client):
    assert client.get("/api/instances").status_code == 401
    login(client)
    assert client.get("/api/instances").status_code == 200
    ck = client.cookies.get("gp_session")
    assert ck
    client.cookies.clear()
    for i in range(4):
        assert client.post("/api/auth/login", json={"password": "bad"}).status_code == 401
    assert client.post("/api/auth/login", json={"password": "bad"}).status_code == 429
    assert client.post("/api/auth/login", json={"password": "supersecret"}).status_code == 429


def test_password_hash_format():
    h = auth.hash_password("abc", iterations=1000)
    assert h.startswith("pbkdf2_sha256$1000$") and auth.verify_password("abc", h) and not auth.verify_password("x", h)


def test_install_flow_sse(client):
    login(client)
    r = client.post("/api/install", json={"template": "project-zomboid", "instance_id": "pz1"})
    assert r.status_code == 202, r.text
    jid = r.json()["job_id"]
    with client.stream("GET", f"/api/jobs/{jid}/events") as s:
        body = "".join(s.iter_text())
    stages = [json.loads(l[6:])["stage"] for l in body.splitlines() if l.startswith("data: ")]
    assert stages[0] == "queued" and "pull" in stages and stages[-1] == "done"
    assert client.get("/api/instances/pz1").json()["status"] == "running"
    assert ("POST", "/v1/containers") in client.calls


def test_port_conflict_409_with_suggestion_and_override(client):
    login(client)
    assert client.post("/api/install", json={"template": "project-zomboid", "instance_id": "pz1"}).status_code == 202
    r = client.post("/api/install", json={"template": "project-zomboid", "instance_id": "pz2", "memory_mb": 1024})
    assert r.status_code == 409
    d = r.json()["detail"]
    assert {c["name"] for c in d["port_conflicts"]} == {"game", "direct", "rcon"}
    assert all(c["suggestion"] for c in d["port_conflicts"])
    ov = {c["name"]: c["suggestion"] for c in d["port_conflicts"]}
    r = client.post("/api/install", json={"template": "project-zomboid", "instance_id": "pz2", "memory_mb": 1024,
                                          "port_overrides": ov})
    assert r.status_code == 202, r.text


def test_ram_budget_409(client):
    login(client)
    r = client.post("/api/install", json={"template": "project-zomboid", "instance_id": "big", "memory_mb": 15000})
    assert r.status_code == 409
    assert r.json()["detail"]["ram"]["safe_budget_mb"] == 16384 - 2048


def test_delete_requires_confirm_and_backs_up(client):
    login(client)
    client.post("/api/install", json={"template": "project-zomboid", "instance_id": "pz1"})
    d = config.INSTANCES_DIR / "pz1" / "data"
    d.mkdir(parents=True, exist_ok=True)
    (d / "x.ini").write_text("a=1")
    assert client.delete("/api/instances/pz1").status_code == 400
    r = client.delete("/api/instances/pz1?confirm=pz1&purge_data=true")
    assert r.status_code == 200 and Path(r.json()["backup"]).exists()
    assert not (config.INSTANCES_DIR / "pz1").exists()


def test_host_probe_via_portero(client, monkeypatch):
    login(client)
    monkeypatch.setattr(config, "PORT_PROBE", "portero")
    real = portero.call

    async def call(method, path, body=None):
        if path == "/v1/ports/probe":
            return {"busy": [{"port": 16261, "proto": "udp"}]}  # e.g. a foreign Zomboid on the host
        return await real(method, path, body)

    monkeypatch.setattr(portero, "call", call)
    r = client.post("/api/install/check", json={"template": "project-zomboid", "instance_id": "pz9"})
    d = r.json()
    assert not d["ok"] and [c["name"] for c in d["port_conflicts"]] == ["game"]
    assert d["port_conflicts"][0]["reason"] == "busy_on_host" and d["port_conflicts"][0]["suggestion"] == 16263
    assert client.post("/api/install", json={"template": "project-zomboid", "instance_id": "pz9"}).status_code == 409


def test_files_edit_makes_bak_and_blocks_escape(client):
    login(client)
    client.post("/api/install", json={"template": "project-zomboid", "instance_id": "pz1"})
    d = config.INSTANCES_DIR / "pz1" / "data"
    d.mkdir(parents=True, exist_ok=True)
    (d / "s.ini").write_text("old")
    (config.INSTANCES_DIR / "secret.txt").write_text("nope")
    (d / "link").symlink_to(config.INSTANCES_DIR / "secret.txt")
    assert client.get("/api/instances/pz1/file", params={"path": "data/s.ini"}).json()["content"] == "old"
    assert client.put("/api/instances/pz1/file", json={"path": "data/s.ini", "content": "new"}).status_code == 200
    assert (d / "s.ini.bak").read_text() == "old" and (d / "s.ini").read_text() == "new"
    for bad in ("../secret.txt", "data/../../secret.txt", "data/link"):
        assert client.get("/api/instances/pz1/file", params={"path": bad}).status_code == 400, bad
    # absolute paths are re-rooted inside the instance, never the real /etc
    assert client.get("/api/instances/pz1/file", params={"path": "/etc/passwd"}).status_code == 404
    assert client.put("/api/instances/pz1/file", json={"path": "../secret.txt", "content": "x"}).status_code == 400


def test_backup_restore_roundtrip_with_safety_backup(client):
    login(client)
    client.post("/api/install", json={"template": "project-zomboid", "instance_id": "pz1"})
    d = config.INSTANCES_DIR / "pz1" / "data"
    d.mkdir(parents=True, exist_ok=True)
    (d / "w.txt").write_text("v1")
    name = client.post("/api/instances/pz1/backups").json()["name"]
    (d / "w.txt").write_text("v2")
    assert client.post(f"/api/instances/pz1/backups/{name}/restore?confirm=pz1").status_code == 409  # running
    client.post("/api/instances/pz1/stop")
    assert client.post(f"/api/instances/pz1/backups/{name}/restore").status_code == 400  # no confirm
    r = client.post(f"/api/instances/pz1/backups/{name}/restore?confirm=pz1")
    assert r.status_code == 200, r.text
    assert (d / "w.txt").read_text() == "v1"
    names = [b["name"] for b in client.get("/api/instances/pz1/backups").json()]
    assert r.json()["safety_backup"] in names
    assert client.get("/api/instances/pz1/backups/..%2Fx.tar.gz").status_code in (400, 404)
    assert client.delete(f"/api/instances/pz1/backups/{name}").status_code == 400
    assert client.delete(f"/api/instances/pz1/backups/{name}?confirm={name}").status_code == 200


def _fake_rcon_server(responses):
    import asyncio, struct

    async def handle(reader, writer):
        async def rd():
            (size,) = struct.unpack("<i", await reader.readexactly(4))
            d = await reader.readexactly(size)
            rid, t = struct.unpack("<ii", d[:8])
            return rid, t, d[8:-2].decode()

        def pk(rid, t, body):
            p = struct.pack("<ii", rid, t) + body.encode() + b"\x00\x00"
            return struct.pack("<i", len(p)) + p

        rid, t, pw = await rd()
        if pw != "changeme-please":
            writer.write(pk(-1, 2, ""))
        else:
            writer.write(pk(rid, 2, ""))
            rid, t, cmd = await rd()
            writer.write(pk(rid, 0, responses.get(cmd, "unknown")))
        await writer.drain()
        writer.close()

    return handle


def test_players_kick_and_problems(client, monkeypatch):
    import asyncio, threading
    login(client)
    loop = asyncio.new_event_loop()
    resp = {"players": "Players connected (2):\n-alice\n-bob\n", 'kickuser "bob"': "ok"}

    async def start():
        return await asyncio.start_server(_fake_rcon_server(resp), "127.0.0.1", 0)

    holder = {}
    ready = threading.Event()

    def runner():
        asyncio.set_event_loop(loop)
        holder["srv"] = loop.run_until_complete(start())
        ready.set()
        loop.run_forever()

    th = threading.Thread(target=runner, daemon=True)
    th.start()
    ready.wait()
    port = holder["srv"].sockets[0].getsockname()[1]
    monkeypatch.setattr(config, "RCON_HOST", "127.0.0.1")
    r = client.post("/api/install", json={"template": "project-zomboid", "instance_id": "pz1",
                                          "port_overrides": {"rcon": port}})
    assert r.status_code == 202, r.text
    with client.stream("GET", f"/api/jobs/{r.json()['job_id']}/events") as s:
        "".join(s.iter_text())
    assert client.get("/api/instances/pz1").json().get("env") is None  # secrets never leave the API
    p = client.get("/api/instances/pz1/players").json()
    assert [x["name"] for x in p["players"]] == ["alice", "bob"]
    assert client.post("/api/instances/pz1/players/kick", json={"name": 'bob"; quit'}).status_code in (200, 502)
    assert client.post("/api/instances/pz1/players/kick", json={"name": "bob"}).json()["output"] == "ok"
    pr = client.get("/api/instances/pz1/problems").json()
    assert any(x["code"] == "log_errors" for x in pr)
    client.post("/api/instances/pz1/stop")
    assert client.get("/api/instances/pz1/players").status_code == 409
    loop.call_soon_threadsafe(loop.stop)


def test_instances_expose_capabilities(client):
    login(client)
    client.post("/api/install", json={"template": "project-zomboid", "instance_id": "pz1"})
    i = client.get("/api/instances").json()[0]
    assert i["rcon"] is True and "rcon" in i["capabilities"] and "env" not in i


def _installed(client, iid="pz1"):
    client.post("/api/install", json={"template": "project-zomboid", "instance_id": iid})
    return config.INSTANCES_DIR / iid


def test_mods_edit_generic_ini_list(client):
    login(client)
    root = _installed(client)
    (root / "data" / "Server").mkdir(parents=True, exist_ok=True)
    ini = root / "data" / "Server" / "servertest.ini"
    ini.write_text("PVP=false\nMods=a;b\nPublic=true\n")
    r = client.get("/api/instances/pz1/mods").json()
    assert r["lists"][0]["values"] == ["a", "b"] and r["lists"][1]["values"] == []
    assert client.put("/api/instances/pz1/mods", json={"key": "Mods", "values": ["a", "c"]}).status_code == 200
    assert client.put("/api/instances/pz1/mods", json={"key": "WorkshopItems", "values": ["123"]}).status_code == 200
    txt = ini.read_text()
    assert "Mods=a;c\n" in txt and "WorkshopItems=123" in txt and "PVP=false" in txt
    assert (ini.parent / "servertest.ini.bak").exists()
    assert client.put("/api/instances/pz1/mods", json={"key": "Mods", "values": ["x;rm"]}).status_code == 400
    assert client.put("/api/instances/pz1/mods", json={"key": "Evil", "values": ["x"]}).status_code == 400


def test_games_without_feature_get_409(client):
    login(client)
    client.post("/api/install", json={"template": "rust", "instance_id": "r1"})
    assert client.get("/api/instances/r1/mods").status_code == 409
    caps = client.get("/api/instances").json()[0]["capabilities"]
    assert "mods" not in caps and "world" not in caps


def test_world_backup_restore_reset_only_touch_world(client):
    login(client)
    root = _installed(client)
    (root / "data" / "Saves").mkdir(parents=True, exist_ok=True)
    (root / "data" / "Saves" / "w.bin").write_text("v1")
    (root / "data" / "keep.txt").write_text("keep")
    assert client.get("/api/instances/pz1/world").json()["paths"][0]["size"] == 2
    name = client.post("/api/instances/pz1/world/backup").json()["name"]
    assert name.endswith("-world.tar.gz")
    (root / "data" / "Saves" / "w.bin").write_text("v2")
    (root / "data" / "keep.txt").write_text("changed")
    client.post("/api/instances/pz1/stop")
    assert client.post("/api/instances/pz1/world/reset").status_code == 400
    r = client.post("/api/instances/pz1/world/reset?confirm=pz1")
    assert r.status_code == 200 and not (root / "data" / "Saves").exists()
    assert (root / "data" / "keep.txt").read_text() == "changed"
    assert client.post(f"/api/instances/pz1/backups/{name}/restore?confirm=pz1").status_code == 200
    assert (root / "data" / "Saves" / "w.bin").read_text() == "v1"
    assert (root / "data" / "keep.txt").read_text() == "changed"  # world restore leaves the rest alone


def _install(client, iid="pz1"):
    jid = client.post("/api/install", json={"template": "project-zomboid", "instance_id": iid}).json()["job_id"]
    with client.stream("GET", f"/api/jobs/{jid}/events") as s:
        "".join(s.iter_text())


def test_schedule_api_and_settings_and_rename(client):
    login(client)
    _install(client)
    s = client.get("/api/instances/pz1/schedule").json()
    assert s["restart_on"] is False and s["backup_keep"] == 7
    r = client.put("/api/instances/pz1/schedule", json={"restart_on": True, "restart_time": "05:30", "restart_days": [0, 2],
                                                      "backup_on": True, "backup_time": "02:00", "backup_days": [6], "backup_keep": 3})
    assert r.status_code == 200 and r.json()["restart_days"] == [0, 2] and r.json()["backup_keep"] == 3
    assert client.put("/api/instances/pz1/schedule", json={"restart_time": "25:99"}).status_code == 422
    assert client.put("/api/instances/pz1/schedule", json={"restart_days": [9]}).status_code == 400
    st = client.get("/api/instances/pz1/settings").json()
    assert not any("pass" in k.lower() and v != "********" for k, v in st["env"].items())
    assert client.put("/api/instances/pz1/name", json={"name": "Mi servidor"}).status_code == 200
    assert client.get("/api/instances/pz1").json()["name"] == "Mi servidor"


def test_scheduler_runs_due_jobs(client, monkeypatch):
    import asyncio
    from datetime import datetime
    from app import scheduler
    login(client)
    _install(client)
    now = datetime.now(scheduler.TZ)
    client.put("/api/instances/pz1/schedule", json={"restart_on": True, "restart_time": now.strftime("%H:%M"), "restart_days": [now.weekday()],
                                                  "backup_on": True, "backup_time": now.strftime("%H:%M"), "backup_days": [now.weekday()], "backup_keep": 2})
    ran = []

    async def rr(iid): ran.append(("restart", iid))
    async def rb(iid, keep): ran.append(("backup", iid, keep))

    async def go():
        t = asyncio.create_task(scheduler.loop(rr, rb))
        await asyncio.sleep(0.3)
        t.cancel()
    asyncio.run(go())
    assert ("restart", "pz1") in ran and ("backup", "pz1", 2) in ran and len(ran) == 2


def test_config_change_ports_env_recreates_container(client):
    login(client)
    _install(client)
    st = client.get("/api/instances/pz1/settings").json()
    assert any(v == "********" for v in st["env"].values())  # secrets are masked
    base = {p["name"]: p["host"] for p in st["ports"]}
    first = st["ports"][0]["name"]
    r = client.put("/api/instances/pz1/config", json={"ports": {first: base[first] + 100}, "check_only": True})
    assert r.status_code == 200 and r.json()["ok"] and r.json()["changed_ports"] == [first]
    # needs confirmation
    r = client.put("/api/instances/pz1/config", json={"ports": {first: base[first] + 100}})
    assert r.status_code == 400
    n = len(client.calls)
    r = client.put("/api/instances/pz1/config", json={"ports": {first: base[first] + 100}, "env": {**st["env"], "NEW_VAR": "1"}, "confirm": "pz1"})
    assert r.status_code == 200, r.text
    assert [c[0] for c in client.calls[n:]] == ["DELETE", "POST"]
    inst = client.get("/api/instances/pz1").json()
    assert {p["name"]: p["host"] for p in inst["ports"]}[first] == base[first] + 100 and inst["status"] == "running"
    st2 = client.get("/api/instances/pz1/settings").json()
    assert "NEW_VAR" in st2["env"]
    # a secret kept masked keeps its stored value
    from app import db as _db
    with _db.cur() as c:
        stored = json.loads(c.execute("SELECT env FROM instances WHERE id='pz1'").fetchone()["env"])
    assert all(v != "********" for v in stored.values())


def test_config_port_conflict_and_bad_env(client):
    login(client)
    _install(client, "pz1")
    st = client.get("/api/instances/pz1/settings").json()
    assert client.put("/api/instances/pz1/config", json={"env": {"bad name": "x"}, "confirm": "pz1"}).status_code == 400
    assert client.put("/api/instances/pz1/config", json={"ports": {"nope": 5}, "confirm": "pz1"}).status_code == 400
    p = st["ports"]
    if len(p) > 1:  # two of this server's own ports on the same number+proto is a conflict
        same = {p[1]["name"]: p[0]["host"]} if p[1]["proto"] == p[0]["proto"] else None
        if same:
            r = client.put("/api/instances/pz1/config", json={"ports": same, "check_only": True})
            assert r.json()["ok"] is False


def test_player_summary_and_query_protocols(client, monkeypatch):
    import asyncio
    from app import query, rcon as rc
    login(client)
    _install(client)

    async def fake_run(host, port, pw, cmd, timeout=5.0):
        return "Players connected (2):\n-Miguel\n-Andrea\n"
    monkeypatch.setattr(rc, "run", fake_run)
    main._PC.clear()
    r = client.get("/api/players/summary").json()
    assert r["pz1"]["source"] in ("rcon", None)  # zomboid: rcon players list
    # A2S parser against a fake UDP server
    async def go():
        loop = asyncio.get_running_loop()

        class S(asyncio.DatagramProtocol):
            def connection_made(self, tr): self.tr = tr
            def datagram_received(self, data, addr):
                if data.endswith(b"\x00") and len(data) == 25:
                    self.tr.sendto(b"\xff\xff\xff\xffA\x01\x02\x03\x04", addr)
                else:
                    self.tr.sendto(b"\xff\xff\xff\xffI\x11name\x00map\x00folder\x00game\x00\x01\x00\x05\x10\x00dl", addr)
        tr, _ = await loop.create_datagram_endpoint(S, local_addr=("127.0.0.1", 0))
        port = tr.get_extra_info("sockname")[1]
        try:
            return await query.a2s("127.0.0.1", port)
        finally:
            tr.close()
    assert asyncio.run(go()) == {"count": 5, "max": 16}
    # no server listening: QueryError, not a crash
    with pytest.raises(query.QueryError):
        asyncio.run(query.mcping("127.0.0.1", 1))


def test_game_settings_form_roundtrip(client, tmp_path):
    login(client)
    jid = client.post("/api/install", json={"template": "minecraft-java", "instance_id": "mc1"}).json()["job_id"]
    with client.stream("GET", f"/api/jobs/{jid}/events") as s:
        "".join(s.iter_text())
    r = client.get("/api/instances/mc1/gamesettings").json()
    assert r["exists"] is False and r["values"]["max-players"] == "20"
    assert client.put("/api/instances/mc1/gamesettings", json={"values": {"pvp": "false"}}).status_code == 409  # no file yet
    f = config.INSTANCES_DIR / "mc1" / "data" / "server.properties"
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text("#comment\nmotd=Hi\nmax-players=10\nother=keep\n")
    r = client.get("/api/instances/mc1/gamesettings").json()
    assert r["exists"] and r["values"]["motd"] == "Hi" and r["values"]["max-players"] == "10"
    ok = client.put("/api/instances/mc1/gamesettings", json={"values": {"max-players": "30", "pvp": "false", "difficulty": "hard"}})
    assert ok.status_code == 200 and ok.json()["backup"] == "server.properties.bak"
    txt = f.read_text()
    assert "max-players=30" in txt and "pvp=false" in txt and "other=keep" in txt and "#comment" in txt and "motd=Hi" in txt
    assert (f.parent / "server.properties.bak").read_text().startswith("#comment")
    for bad in ({"max-players": "abc"}, {"max-players": "99999"}, {"pvp": "maybe"}, {"difficulty": "nightmare"}, {"nope": "1"}, {"motd": "a\nb"}):
        assert client.put("/api/instances/mc1/gamesettings", json={"values": bad}).status_code == 400, bad


def test_game_settings_env_source_via_config(client):
    login(client)
    jid = client.post("/api/install", json={"template": "valheim", "instance_id": "vh1"}).json()["job_id"]
    with client.stream("GET", f"/api/jobs/{jid}/events") as s:
        "".join(s.iter_text())
    g = client.get("/api/instances/vh1/gamesettings").json()
    assert g["source"] == "env" and g["exists"] and g["values"]["SERVER_NAME"] == "GamePortal Valheim" and g["values"]["SERVER_PASS"] == "********"
    assert client.put("/api/instances/vh1/gamesettings", json={"values": {"SERVER_NAME": "x"}}).status_code == 400
    env = client.get("/api/instances/vh1/settings").json()["env"]
    n = len(client.calls)
    assert client.put("/api/instances/vh1/config", json={"env": {**env, "SERVER_NAME": "Nuevo"}, "confirm": "vh1"}).status_code == 200
    assert [c[0] for c in client.calls[n:]] == ["DELETE", "POST"]
    assert client.get("/api/instances/vh1/gamesettings").json()["values"]["SERVER_NAME"] == "Nuevo"
    # the secret was preserved through the mask
    from app import db as _db
    with _db.cur() as c:
        assert json.loads(c.execute("SELECT env FROM instances WHERE id='vh1'").fetchone()["env"])["SERVER_PASS"] == "changeme-please"


def test_game_settings_extra_keys_json_xml_shell(client):
    login(client)
    for tpl, iid in (("factorio", "fa1"), ("7-days-to-die", "sd1"), ("lgsm-mc", "lg1")):
        jid = client.post("/api/install", json={"template": tpl, "instance_id": iid, "port_overrides": {}}).json().get("job_id")
        if jid:
            with client.stream("GET", f"/api/jobs/{jid}/events") as s:
                "".join(s.iter_text())
    base = config.INSTANCES_DIR
    (base / "fa1/data/config").mkdir(parents=True, exist_ok=True)
    (base / "fa1/data/config/server-settings.json").write_text('{"name":"F","max_players":0,"visibility":{"public":false},"autosave_interval":10,"admins":["x"]}')
    g = client.get("/api/instances/fa1/gamesettings").json()
    assert g["format"] == "json" and g["values"]["visibility.public"] == "false"
    assert {e["key"] for e in g["extra"]} == {"autosave_interval"}  # curated keys excluded, lists skipped
    assert client.put("/api/instances/fa1/gamesettings", json={"values": {"autosave_interval": "5", "visibility.public": "true", "name": "G"}}).status_code == 200
    import json as _j
    d = _j.loads((base / "fa1/data/config/server-settings.json").read_text())
    assert d["autosave_interval"] == 5 and d["visibility"]["public"] is True and d["name"] == "G" and d["admins"] == ["x"]
    assert client.put("/api/instances/fa1/gamesettings", json={"values": {"autosave_interval": "abc"}}).status_code == 400
    assert client.put("/api/instances/fa1/gamesettings", json={"values": {"made_up": "1"}}).status_code == 400
    (base / "sd1/serverfiles").mkdir(parents=True, exist_ok=True)
    (base / "sd1/serverfiles/sdtdserver.xml").write_text('<ServerSettings>\n<property name="ServerName" value="A"/>\n<property name="LootRespawnDays" value="7"/>\n</ServerSettings>')
    g = client.get("/api/instances/sd1/gamesettings").json()
    assert [e["key"] for e in g["extra"]] == ["LootRespawnDays"] and g["extra"][0]["type"] == "number"
    assert client.put("/api/instances/sd1/gamesettings", json={"values": {"LootRespawnDays": "30"}}).status_code == 200
    assert 'name="LootRespawnDays" value="30"' in (base / "sd1/serverfiles/sdtdserver.xml").read_text()
    (base / "lg1/data/lgsm/config-lgsm/mcserver").mkdir(parents=True, exist_ok=True)
    (base / "lg1/data/lgsm/config-lgsm/mcserver/mcserver.cfg").write_text('# c\nmaxplayers="16"\nservername="S"\nstartparameters="${x}"\n')
    g = client.get("/api/instances/lg1/gamesettings").json()
    assert {e["key"] for e in g["extra"]} == {"maxplayers", "servername"}
    assert client.put("/api/instances/lg1/gamesettings", json={"values": {"maxplayers": "20"}}).status_code == 200
    assert 'maxplayers="20"' in (base / "lg1/data/lgsm/config-lgsm/mcserver/mcserver.cfg").read_text()
