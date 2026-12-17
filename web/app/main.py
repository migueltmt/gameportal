import json
import re
import shutil
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.responses import FileResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

import asyncio

from . import auth, catalog, checks, config, db, installer, portero, query, rcon, safefs, scheduler

VERSION = "0.9.0"


@asynccontextmanager
async def lifespan(app: FastAPI):
    if db._conn is None:
        db.init()
    installer.start_worker()
    sched = asyncio.create_task(scheduler.loop(_sched_restart, _sched_backup))
    yield
    sched.cancel()
    await installer.stop_worker()


app = FastAPI(title="GamePortal", version=VERSION, lifespan=lifespan)
api_dep = [Depends(auth.require_session)]


@app.exception_handler(portero.PorteroError)
async def _portero_err(request: Request, exc: portero.PorteroError):
    from fastapi.responses import JSONResponse
    return JSONResponse({"error": exc.message}, status_code=exc.status if exc.status in (400, 404, 409) else 502)


# ---------- auth ----------
class PasswordIn(BaseModel):
    password: str = Field(min_length=1, max_length=256)


@app.get("/api/auth/status")
def auth_status(request: Request):
    try:
        auth.require_session(request)
        logged = True
    except HTTPException:
        logged = False
    return {"configured": auth.is_configured(), "authenticated": logged, "version": VERSION}


@app.post("/api/auth/setup")
def auth_setup(body: PasswordIn, request: Request, response: Response):
    if auth.is_configured():
        raise HTTPException(409, detail={"error": "already_configured"})
    if len(body.password) < 8:
        raise HTTPException(400, detail={"error": "password_too_short", "min": 8})
    db.set_setting("password_hash", auth.hash_password(body.password))
    auth.create_session(response)
    return {"ok": True}


@app.post("/api/auth/login")
def auth_login(body: PasswordIn, request: Request, response: Response):
    ip = auth.client_ip(request)
    auth.check_lock(ip)
    stored = db.get_setting("password_hash")
    if not stored or not auth.verify_password(body.password, stored):
        auth.register_fail(ip)
        auth.check_lock(ip)  # the 5th failure already answers 429
        raise HTTPException(401, detail={"error": "invalid_credentials"})
    auth.clear_fails(ip)
    auth.create_session(response)
    return {"ok": True}


@app.post("/api/auth/logout")
def auth_logout(request: Request, response: Response):
    auth.destroy_session(request, response)
    return {"ok": True}


# ---------- catalog ----------
@app.get("/api/catalog", dependencies=api_dep)
def catalog_list():
    return [{k: t[k] for k in ("id", "name", "tier", "capabilities", "memory_mb", "cpus", "ports")}
            for t in catalog.load_all().values()]


@app.get("/api/system", dependencies=api_dep)
def system():
    m = checks.meminfo_mb()
    return {**m, "safe_budget_mb": m["total_mb"] - config.RESERVED_RAM_MB, "reserved_mb": config.RESERVED_RAM_MB}


# ---------- install ----------
class InstallIn(BaseModel):
    template: str
    instance_id: str = Field(pattern=r"^[a-z0-9][a-z0-9_-]{0,47}$")
    name: str | None = None
    memory_mb: int | None = Field(default=None, ge=256, le=262144)
    cpus: float | None = Field(default=None, gt=0, le=256)
    port_overrides: dict[str, int] = {}
    env: dict[str, str] = {}


def _plan(body: InstallIn) -> dict:
    t = catalog.load_all().get(body.template)
    if not t:
        raise HTTPException(404, detail={"error": "unknown_template"})
    with db.cur() as c:
        if c.execute("SELECT 1 FROM instances WHERE id=?", (body.instance_id,)).fetchone():
            raise HTTPException(409, detail={"error": "instance_exists"})
    ports = []
    for p in t["ports"]:
        host = body.port_overrides.get(p["name"], p["default"])
        if not 1 <= host <= 65535:
            raise HTTPException(400, detail={"error": "bad_port", "name": p["name"]})
        ports.append({"name": p["name"], "host": host, "container": p["container"], "proto": p["proto"]})
    root = config.INSTANCES_DIR / body.instance_id
    volumes = [{"host": str(root / v["subdir"]), "container": v["container"]} for v in t["volumes"]]
    return {
        "instance_id": body.instance_id, "template": t["id"], "name": body.name or t["name"], "image": t["image"],
        "env": {**{k: str(v) for k, v in t["env"].items()}, **body.env}, "ports": ports, "volumes": volumes,
        "cmd": t.get("cmd") or [], "memory_mb": body.memory_mb or t["memory_mb"], "cpus": body.cpus or t["cpus"],
        "stdin_open": "stdin" in t["capabilities"], "working_dir": t.get("working_dir", ""),
        "user": str(t.get("user", "")), "cap_add": t.get("cap_add", []),
    }


@app.post("/api/install/check", dependencies=api_dep)
async def install_check(body: InstallIn):
    spec = _plan(body)
    busy = await portero.probe_busy(checks.candidate_ports(spec["ports"]))
    conflicts = checks.port_check(spec["ports"], busy=busy)
    ram = checks.ram_check(spec["memory_mb"])
    return {"ok": not conflicts and ram["ok"], "port_conflicts": conflicts, "ram": ram, "ports": spec["ports"]}


@app.post("/api/install", status_code=202, dependencies=api_dep)
async def install(body: InstallIn):
    spec = _plan(body)
    busy = await portero.probe_busy(checks.candidate_ports(spec["ports"]))
    checks.raise_conflict(checks.port_check(spec["ports"], busy=busy), checks.ram_check(spec["memory_mb"]))
    with db.cur() as c:
        c.execute("INSERT INTO instances(id,template,name,status,ports,memory_mb,cpus,created_at,env) VALUES(?,?,?,?,?,?,?,?,?)",
                  (spec["instance_id"], spec["template"], spec["name"], "queued", json.dumps(spec["ports"]),
                   spec["memory_mb"], spec["cpus"], time.time(), json.dumps(spec["env"])))
    db.log_event(spec["instance_id"], "install_queued", spec["template"])
    job = installer.Job(spec["instance_id"])
    await installer.enqueue(job, spec)
    return {"job_id": job.id, "instance_id": spec["instance_id"]}


@app.get("/api/jobs/{job_id}/events", dependencies=api_dep)
async def job_events(job_id: str):
    job = installer.JOBS.get(job_id)
    if not job:
        raise HTTPException(404, detail={"error": "unknown_job"})
    return StreamingResponse(installer.stream(job), media_type="text/event-stream",
                             headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


# ---------- instances ----------
def _inst(iid: str) -> dict:
    with db.cur() as c:
        r = c.execute("SELECT * FROM instances WHERE id=?", (iid,)).fetchone()
    if not r:
        raise HTTPException(404, detail={"error": "unknown_instance"})
    d = dict(r)
    d["ports"] = json.loads(d["ports"])
    d["env"] = json.loads(d.get("env") or "{}")
    return d


@app.get("/api/instances", dependencies=api_dep)
def instances():
    with db.cur() as c:
        rows = c.execute("SELECT * FROM instances ORDER BY created_at").fetchall()
    cat = catalog.load_all()
    return [{**{k: v for k, v in dict(r).items() if k != "env"}, "ports": json.loads(r["ports"]),
             "capabilities": cat.get(r["template"], {}).get("capabilities", []),
             "rcon": bool(cat.get(r["template"], {}).get("rcon"))} for r in rows]


@app.get("/api/instances/{iid}", dependencies=api_dep)
def instance(iid: str):
    i = _inst(iid)
    i.pop("env", None)
    return i


async def _action(iid: str, act: str):
    i = _inst(iid)
    if not i["container_id"]:
        raise HTTPException(409, detail={"error": "not_installed"})
    await portero.call("POST", f"/v1/containers/{i['container_id']}/{act}")
    status = "running" if act == "start" else "stopped"
    with db.cur() as c:
        c.execute("UPDATE instances SET status=? WHERE id=?", (status, iid))
    db.log_event(iid, act)
    return {"status": status}


async def _sched_restart(iid: str):
    i = _inst(iid)
    if not i["container_id"] or i["status"] != "running":
        return  # only restart servers that are up
    await portero.call("POST", f"/v1/containers/{i['container_id']}/stop")
    await portero.call("POST", f"/v1/containers/{i['container_id']}/start")
    db.log_event(iid, "scheduled_restart")


async def _sched_backup(iid: str, keep: int):
    _inst(iid)
    p = await asyncio.to_thread(safefs.create_backup, iid, "-auto")
    db.log_event(iid, "scheduled_backup", p.name)
    old = [b for b in safefs.list_backups(iid) if b["name"].endswith("-auto.tar.gz")][max(1, keep):]
    for b in old:
        try:
            safefs.delete_backup(iid, b["name"])
        except Exception:
            pass


class ScheduleIn(BaseModel):
    restart_on: bool = False
    restart_time: str = Field(default="04:00", pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    restart_days: list[int] = Field(default=[0, 1, 2, 3, 4, 5, 6], max_length=7)
    backup_on: bool = False
    backup_time: str = Field(default="03:00", pattern=r"^([01]\d|2[0-3]):[0-5]\d$")
    backup_days: list[int] = Field(default=[0, 1, 2, 3, 4, 5, 6], max_length=7)
    backup_keep: int = Field(default=7, ge=1, le=60)


_SECRET = re.compile(r"pass|secret|token|key", re.I)
MASK = "********"


@app.get("/api/instances/{iid}/settings", dependencies=api_dep)
def inst_settings(iid: str):
    """Everything editable/inspectable about one server, driven by its template (game-agnostic)."""
    i = _inst(iid)
    t = catalog.load_all().get(i["template"], {})
    return {"template": t.get("id"), "image": t.get("image"), "capabilities": t.get("capabilities", []), "rcon": bool(t.get("rcon")),
            "env": {k: (MASK if _SECRET.search(k) else v) for k, v in i["env"].items()}, "secret_env": [k for k in i["env"] if _SECRET.search(k)],
            "ports": i["ports"], "volumes": [v["container"] for v in t.get("volumes", [])]}


class ConfigIn(BaseModel):
    ports: dict[str, int] = {}          # port name -> new host port
    env: dict[str, str] = {}            # full desired env (secrets sent as MASK keep their stored value)
    check_only: bool = False
    confirm: str = ""


def _container_spec(i: dict, ports: list[dict], env: dict, memory_mb: int, cpus: float, start: bool) -> dict:
    t = catalog.load_all()[i["template"]]
    root = config.INSTANCES_DIR / i["id"]
    return {"instance_id": i["id"], "image": t["image"], "env": env, "ports": ports,
            "volumes": [{"host": str(root / v["subdir"]), "container": v["container"]} for v in t["volumes"]],
            "cmd": t.get("cmd") or [], "memory_mb": memory_mb, "cpus": cpus, "stdin_open": "stdin" in t["capabilities"],
            "working_dir": t.get("working_dir", ""), "user": str(t.get("user", "")), "cap_add": t.get("cap_add", []), "start": start}


@app.put("/api/instances/{iid}/config", dependencies=api_dep)
async def inst_config(iid: str, body: ConfigIn):
    """Change host ports and/or game variables. The container is recreated (data folders are bind mounts
    and stay untouched). Port collisions are checked first; a restart happens, so confirmation = instance id."""
    i = _inst(iid)
    if i["status"] in ("installing", "queued"):
        raise HTTPException(409, detail={"error": "busy"})
    if i["template"] not in catalog.load_all():
        raise HTTPException(409, detail={"error": "unknown_template"})
    names = {p["name"] for p in i["ports"]}
    if set(body.ports) - names:
        raise HTTPException(400, detail={"error": "unknown_port"})
    new_ports = [{**p, "host": body.ports.get(p["name"], p["host"])} for p in i["ports"]]
    if any(not 1 <= p["host"] <= 65535 for p in new_ports):
        raise HTTPException(400, detail={"error": "bad_port"})
    env = dict(i["env"]) if not body.env else {}
    for k, v in body.env.items():
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]{0,63}", k) or len(v) > 4096:
            raise HTTPException(400, detail={"error": "bad_env", "name": k})
        env[k] = i["env"].get(k, "") if (v == MASK and k in i["env"]) else v
    changed = [p for p, o in zip(new_ports, i["ports"]) if p["host"] != o["host"]]
    conflicts = []
    if changed:  # unchanged ports are held by this very container, so only changed ones are checked
        busy = await portero.probe_busy(checks.candidate_ports(changed))
        conflicts = checks.port_check(changed, exclude_instance=iid, busy=busy)
        flagged = {c["name"] for c in conflicts}
        for p in changed:  # collides with another port of this same server
            if p["name"] not in flagged and any(o["name"] != p["name"] and (o["host"], o["proto"]) == (p["host"], p["proto"]) for o in new_ports):
                conflicts.append({"name": p["name"], "host": p["host"], "proto": p["proto"], "reason": "duplicate_in_request", "suggestion": None})
    if body.check_only:
        return {"ok": not conflicts, "port_conflicts": conflicts, "changed_ports": [p["name"] for p in changed],
                "env_changed": env != i["env"]}
    if conflicts:
        raise HTTPException(409, detail={"error": "conflict", "port_conflicts": conflicts, "ram": {"ok": True}})
    if body.confirm != iid:
        raise HTTPException(400, detail={"error": "confirmation_required", "expected": iid})
    if not changed and env == i["env"]:
        return {"ok": True, "unchanged": True}
    was_running = i["status"] == "running"
    new = _container_spec(i, new_ports, env, i["memory_mb"], i["cpus"], was_running)
    old = _container_spec(i, i["ports"], i["env"], i["memory_mb"], i["cpus"], was_running)
    if i["container_id"]:
        try:
            await portero.call("DELETE", f"/v1/containers/{i['container_id']}")
        except portero.PorteroError as e:
            if e.status != 404:
                raise
    try:
        res = await portero.call("POST", "/v1/containers", new)
    except portero.PorteroError as e:  # roll back to the previous configuration
        try:
            res = await portero.call("POST", "/v1/containers", old)
            _set_inst(iid, i["ports"], i["env"], "running" if was_running else "stopped", res["id"])
        except portero.PorteroError:
            _set_inst(iid, i["ports"], i["env"], "error", None)
        db.log_event(iid, "config_failed", e.message)
        raise HTTPException(502, detail={"error": "recreate_failed", "message": e.message, "rolled_back": True})
    _set_inst(iid, new_ports, env, "running" if was_running else "stopped", res["id"])
    db.log_event(iid, "config_changed", {"ports": {p["name"]: p["host"] for p in changed}, "env_keys": sorted(env)})
    return {"ok": True, "status": "running" if was_running else "stopped"}


def _set_inst(iid: str, ports: list, env: dict, status: str, cid: str | None) -> None:
    with db.cur() as c:
        c.execute("UPDATE instances SET ports=?, env=?, status=?, container_id=? WHERE id=?",
                  (json.dumps(ports), json.dumps(env), status, cid, iid))


class NameIn(BaseModel):
    name: str = Field(min_length=1, max_length=64)


@app.put("/api/instances/{iid}/name", dependencies=api_dep)
def inst_rename(iid: str, body: NameIn):
    _inst(iid)
    with db.cur() as c:
        c.execute("UPDATE instances SET name=? WHERE id=?", (body.name.strip(), iid))
    db.log_event(iid, "renamed", body.name.strip())
    return {"ok": True}


@app.get("/api/instances/{iid}/schedule", dependencies=api_dep)
def schedule_get(iid: str):
    _inst(iid)
    return scheduler.get(iid)


@app.put("/api/instances/{iid}/schedule", dependencies=api_dep)
def schedule_put(iid: str, body: ScheduleIn):
    _inst(iid)
    if any(not 0 <= d <= 6 for d in body.restart_days + body.backup_days):
        raise HTTPException(400, detail={"error": "bad_days"})
    scheduler.save(iid, body.model_dump())
    db.log_event(iid, "schedule_updated", body.model_dump())
    return scheduler.get(iid)


@app.post("/api/instances/{iid}/start", dependencies=api_dep)
async def inst_start(iid: str):
    return await _action(iid, "start")


@app.post("/api/instances/{iid}/stop", dependencies=api_dep)
async def inst_stop(iid: str):
    return await _action(iid, "stop")


class ResourcesIn(BaseModel):
    memory_mb: int = Field(ge=256, le=262144)
    cpus: float = Field(gt=0, le=256)


@app.post("/api/instances/{iid}/resources", dependencies=api_dep)
async def inst_resources(iid: str, body: ResourcesIn):
    i = _inst(iid)
    ram = checks.ram_check(body.memory_mb, exclude_instance=iid)
    if not ram["ok"]:
        raise HTTPException(409, detail={"error": "conflict", "port_conflicts": [], "ram": ram})
    if i["container_id"]:
        await portero.call("POST", f"/v1/containers/{i['container_id']}/resources", body.model_dump())
    with db.cur() as c:
        c.execute("UPDATE instances SET memory_mb=?, cpus=? WHERE id=?", (body.memory_mb, body.cpus, iid))
    db.log_event(iid, "resources", body.model_dump())
    return {"ok": True}


@app.get("/api/instances/{iid}/logs", dependencies=api_dep)
async def inst_logs(iid: str, tail: int = 200):
    i = _inst(iid)
    if not i["container_id"]:
        return {"logs": ""}
    return {"logs": await portero.logs(i["container_id"], max(1, min(tail, 5000)))}


@app.get("/api/instances/{iid}/stats", dependencies=api_dep)
async def inst_stats(iid: str):
    i = _inst(iid)
    if not i["container_id"]:
        raise HTTPException(409, detail={"error": "not_installed"})
    return await portero.call("GET", f"/v1/containers/{i['container_id']}/stats")


@app.delete("/api/instances/{iid}", dependencies=api_dep)
async def inst_delete(iid: str, confirm: str = "", purge_data: bool = False):
    """Removes the container. Data stays on disk unless purge_data=true, in which
    case a tar.gz backup is written first. `confirm` must equal the instance id."""
    i = _inst(iid)
    if confirm != iid:
        raise HTTPException(400, detail={"error": "confirmation_required", "expected": iid})
    backup = None
    if purge_data:
        backup = safefs.create_backup(iid, "-pre-delete")
    if i["container_id"]:
        try:
            await portero.call("DELETE", f"/v1/containers/{i['container_id']}")
        except portero.PorteroError as e:
            if e.status != 404:
                raise
    if purge_data:
        shutil.rmtree(config.INSTANCES_DIR / iid, ignore_errors=True)
    with db.cur() as c:
        c.execute("DELETE FROM instances WHERE id=?", (iid,))
    db.log_event(iid, "deleted", {"purged": purge_data, "backup": str(backup) if backup else None})
    return {"ok": True, "backup": str(backup) if backup else None}


@app.get("/api/history", dependencies=api_dep)
def history(limit: int = 50):
    with db.cur() as c:
        rows = c.execute("SELECT * FROM history ORDER BY id DESC LIMIT ?", (max(1, min(limit, 500)),)).fetchall()
    return [dict(r) for r in rows]


# ---------- RCON: players & server ----------
def _rcon_spec(iid: str) -> tuple[dict, dict, dict]:
    i = _inst(iid)
    t = catalog.load_all().get(i["template"], {})
    spec = t.get("rcon")
    if not spec:
        raise HTTPException(409, detail={"error": "rcon_not_supported"})
    if i["status"] != "running":
        raise HTTPException(409, detail={"error": "not_running"})
    return i, t, spec


async def _rcon(iid: str, command: str) -> str:
    i, _, spec = _rcon_spec(iid)
    port = next((p["host"] for p in i["ports"] if p["name"] == spec["port"]), None)
    password = i["env"].get(spec["password_env"], "")
    if not port or not password:
        raise HTTPException(409, detail={"error": "rcon_not_configured"})
    try:
        return await rcon.run(config.RCON_HOST, port, password, command)
    except rcon.RconError as e:
        raise HTTPException(502, detail={"error": "rcon_failed", "message": str(e)})


def _q(s: str) -> str:
    return re.sub(r'[\r\n"\\]', " ", s).strip()


@app.get("/api/instances/{iid}/players", dependencies=api_dep)
async def players(iid: str):
    _, _, spec = _rcon_spec(iid)
    out = await _rcon(iid, spec["players_cmd"])
    return {"players": rcon.parse_players(spec, out), "raw": out}


_PC: dict[str, tuple[float, dict]] = {}   # player-count cache (10 s)


async def _player_count(i: dict) -> dict:
    """{count, max, source} or {count: None}. Generic query protocol first, then RCON if the template has a player list."""
    if i["status"] != "running":
        return {"count": None, "max": None, "source": None}
    hit = _PC.get(i["id"])
    if hit and time.time() - hit[0] < 10:
        return hit[1]
    t = catalog.load_all().get(i["template"], {})
    res = {"count": None, "max": None, "source": None}
    q, spec = t.get("query"), t.get("rcon") or {}
    port = lambda name: next((p["host"] for p in i["ports"] if p["name"] == name), None)  # noqa: E731
    try:
        if q and port(q["port"]):
            r = await query.QUERIES[q["type"]](config.RCON_HOST, port(q["port"]))
            res = {**r, "source": q["type"]}
        elif spec.get("players_cmd") and (spec.get("players_regex") or spec.get("players_list_regex")):
            pw = i["env"].get(spec["password_env"], "")
            rp = port(spec["port"])
            if pw and rp:
                out = await rcon.run(config.RCON_HOST, rp, pw, spec["players_cmd"], timeout=3.0)
                res = {"count": len(rcon.parse_players(spec, out)), "max": None, "source": "rcon"}
    except (query.QueryError, rcon.RconError, OSError):
        pass
    _PC[i["id"]] = (time.time(), res)
    return res


@app.get("/api/players/summary", dependencies=api_dep)
async def players_summary():
    with db.cur() as c:
        rows = [dict(r) for r in c.execute("SELECT * FROM instances").fetchall()]
    for r in rows:
        r["ports"] = json.loads(r["ports"])
        r["env"] = json.loads(r.get("env") or "{}")
    res = await asyncio.gather(*[_player_count(r) for r in rows])
    return {r["id"]: v for r, v in zip(rows, res)}


class CmdIn(BaseModel):
    command: str = Field(min_length=1, max_length=500)


@app.post("/api/instances/{iid}/rcon", dependencies=api_dep)
async def rcon_command(iid: str, body: CmdIn):
    out = await _rcon(iid, body.command)
    db.log_event(iid, "rcon", body.command[:80])
    return {"output": out}


class NameIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    id: str | None = Field(default=None, max_length=64)


class MsgIn(BaseModel):
    message: str = Field(min_length=1, max_length=300)


@app.post("/api/instances/{iid}/players/kick", dependencies=api_dep)
async def players_kick(iid: str, body: NameIn):
    _, _, spec = _rcon_spec(iid)
    if not spec.get("kick_cmd"):
        raise HTTPException(409, detail={"error": "not_supported"})
    cmd = spec["kick_cmd"].format(name=_q(body.name), id=_q(body.id or body.name))
    out = await _rcon(iid, cmd)
    db.log_event(iid, "kick", _q(body.name))
    return {"output": out}


@app.post("/api/instances/{iid}/say", dependencies=api_dep)
async def say(iid: str, body: MsgIn):
    _, _, spec = _rcon_spec(iid)
    if not spec.get("say_cmd"):
        raise HTTPException(409, detail={"error": "not_supported"})
    msg = _q(body.message)
    if spec.get("say_underscores"):
        msg = msg.replace(" ", "_")
    return {"output": await _rcon(iid, spec["say_cmd"].format(msg=msg))}


@app.post("/api/instances/{iid}/save", dependencies=api_dep)
async def save_world(iid: str):
    _, _, spec = _rcon_spec(iid)
    if not spec.get("save_cmd"):
        raise HTTPException(409, detail={"error": "not_supported"})
    out = await _rcon(iid, spec["save_cmd"])
    db.log_event(iid, "save")
    return {"output": out}


@app.get("/api/instances/{iid}/server", dependencies=api_dep)
def server_info(iid: str):
    i = _inst(iid)
    t = catalog.load_all().get(i["template"], {})
    return {"image": t.get("image"), "capabilities": t.get("capabilities", []), "ports": i["ports"],
            "rcon": bool(t.get("rcon")), "connect_host": config.PUBLIC_HOST,
            "env_keys": sorted(k for k in i["env"] if not re.search(r"PASS|TOKEN|SECRET|PW", k, re.I))}


# ---------- problems ----------
LOG_ERR = re.compile(r"\b(ERROR|FATAL|Exception|Traceback|OutOfMemory|Segmentation fault|Killed)\b")


@app.get("/api/instances/{iid}/problems", dependencies=api_dep)
async def problems(iid: str):
    i = _inst(iid)
    found = []
    if i["status"] == "error":
        found.append({"level": "error", "code": "install_failed"})
    ram = checks.ram_check(0, exclude_instance=None)
    if ram["committed_mb"] > ram["safe_budget_mb"]:
        found.append({"level": "warn", "code": "ram_overcommitted", "committed": ram["committed_mb"], "budget": ram["safe_budget_mb"]})
    if i["container_id"]:
        try:
            ins = await portero.call("GET", f"/v1/containers/{i['container_id']}")
            st = ins.get("State", {})
            if i["status"] == "running" and not st.get("Running"):
                found.append({"level": "error", "code": "container_stopped", "exit_code": st.get("ExitCode")})
            if st.get("OOMKilled"):
                found.append({"level": "error", "code": "oom_killed"})
            if st.get("Restarting"):
                found.append({"level": "warn", "code": "restart_loop"})
        except portero.PorteroError as e:
            found.append({"level": "error", "code": "container_missing" if e.status == 404 else "portero_unreachable"})
        try:
            lines = [l for l in (await portero.logs(i["container_id"], 400)).splitlines() if LOG_ERR.search(l)]
            if lines:
                found.append({"level": "warn", "code": "log_errors", "count": len(lines), "sample": lines[-5:]})
        except portero.PorteroError:
            pass
    if not (config.INSTANCES_DIR / iid).exists():
        found.append({"level": "warn", "code": "data_dir_missing"})
    return found


# ---------- backups ----------
@app.get("/api/instances/{iid}/backups", dependencies=api_dep)
def backups_list(iid: str):
    _inst(iid)
    return safefs.list_backups(iid)


@app.post("/api/instances/{iid}/backups", status_code=201, dependencies=api_dep)
def backups_create(iid: str):
    _inst(iid)
    p = safefs.create_backup(iid)
    db.log_event(iid, "backup_created", p.name)
    return {"name": p.name}


@app.get("/api/instances/{iid}/backups/{name}", dependencies=api_dep)
def backups_download(iid: str, name: str):
    _inst(iid)
    return FileResponse(safefs.backup_file(iid, name), filename=name)


@app.delete("/api/instances/{iid}/backups/{name}", dependencies=api_dep)
def backups_delete(iid: str, name: str, confirm: str = ""):
    _inst(iid)
    if confirm != name:
        raise HTTPException(400, detail={"error": "confirmation_required", "expected": name})
    safefs.delete_backup(iid, name)
    db.log_event(iid, "backup_deleted", name)
    return {"ok": True}


@app.post("/api/instances/{iid}/backups/{name}/restore", dependencies=api_dep)
def backups_restore(iid: str, name: str, confirm: str = ""):
    i = _inst(iid)
    if confirm != iid:
        raise HTTPException(400, detail={"error": "confirmation_required", "expected": iid})
    if i["status"] == "running":
        raise HTTPException(409, detail={"error": "stop_instance_first"})
    t = catalog.load_all().get(i["template"], {})
    res = safefs.restore_backup(iid, name, (t.get("world") or {}).get("paths"))
    db.log_event(iid, "backup_restored", {"from": name, **res})
    return res


# ---------- per-template features: mods & world ----------
def _feature(iid: str, block: str) -> tuple[dict, dict]:
    i = _inst(iid)
    spec = catalog.load_all().get(i["template"], {}).get(block)
    if not spec:
        raise HTTPException(409, detail={"error": f"{block}_not_supported"})
    spec = dict(spec)
    if spec.get("file"):  # file names may depend on the instance env, e.g. {SERVER_NAME}.ini
        import collections
        spec["file"] = spec["file"].format_map(collections.defaultdict(str, i["env"]))
    return i, spec


@app.get("/api/instances/{iid}/mods", dependencies=api_dep)
def mods_get(iid: str):
    _, spec = _feature(iid, "mods")
    return {"file": spec["file"], "lists": safefs.read_mod_lists(iid, spec)}


class ModListIn(BaseModel):
    key: str
    values: list[str] = Field(max_length=500)


@app.put("/api/instances/{iid}/mods", dependencies=api_dep)
def mods_put(iid: str, body: ModListIn):
    _, spec = _feature(iid, "mods")
    res = safefs.write_mod_list(iid, spec, body.key, body.values)
    db.log_event(iid, "mods_changed", body.key)
    return res


@app.get("/api/instances/{iid}/gamesettings", dependencies=api_dep)
def gamesettings_get(iid: str):
    i, spec = _feature(iid, "settings")
    base = {"file": spec.get("file", ""), "source": spec["source"], "fields": spec["fields"],
            "requires_stopped": spec["requires_stopped"], "running": i["status"] == "running"}
    if spec["source"] == "env":  # values live in the container environment (applied by recreating it via /config)
        vals = {f["key"]: (MASK if (f["type"] == "password" or _SECRET.search(f["key"])) and i["env"].get(f["key"]) else i["env"].get(f["key"], str(f.get("default", ""))))
                for f in spec["fields"]}
        return {**base, "exists": True, "values": vals}
    return {**base, "format": spec.get("format", "keyvalue"), **safefs.read_settings(iid, spec)}


class SettingsIn(BaseModel):
    values: dict[str, str] = Field(max_length=200)


@app.put("/api/instances/{iid}/gamesettings", dependencies=api_dep)
def gamesettings_put(iid: str, body: SettingsIn):
    i, spec = _feature(iid, "settings")
    if spec["source"] == "env":
        raise HTTPException(400, detail={"error": "use_config_endpoint"})
    if spec["requires_stopped"] and i["status"] == "running":
        raise HTTPException(409, detail={"error": "stop_first"})
    res = safefs.write_settings(iid, spec, body.values)
    db.log_event(iid, "settings_changed", sorted(body.values))
    return res


@app.get("/api/instances/{iid}/world", dependencies=api_dep)
def world_get(iid: str):
    _, spec = _feature(iid, "world")
    return {"paths": safefs.world_info(iid, spec["paths"])}


@app.post("/api/instances/{iid}/world/backup", status_code=201, dependencies=api_dep)
def world_backup(iid: str):
    _, spec = _feature(iid, "world")
    p = safefs.create_backup(iid, "-world", only=spec["paths"])
    db.log_event(iid, "world_backup", p.name)
    return {"name": p.name}


@app.post("/api/instances/{iid}/world/reset", dependencies=api_dep)
def world_reset(iid: str, confirm: str = ""):
    i, spec = _feature(iid, "world")
    if confirm != iid:
        raise HTTPException(400, detail={"error": "confirmation_required", "expected": iid})
    if i["status"] == "running":
        raise HTTPException(409, detail={"error": "stop_instance_first"})
    res = safefs.reset_world(iid, spec["paths"])
    db.log_event(iid, "world_reset", res["safety_backup"])
    return res


# ---------- files ----------
@app.get("/api/instances/{iid}/files", dependencies=api_dep)
def files_list(iid: str, path: str = ""):
    _inst(iid)
    return safefs.list_dir(iid, path)


@app.get("/api/instances/{iid}/file", dependencies=api_dep)
def file_read(iid: str, path: str):
    _inst(iid)
    return {"content": safefs.read_text(iid, path)}


class FileIn(BaseModel):
    path: str
    content: str


@app.put("/api/instances/{iid}/file", dependencies=api_dep)
def file_write(iid: str, body: FileIn):
    _inst(iid)
    res = safefs.write_text(iid, body.path, body.content)
    db.log_event(iid, "file_edited", body.path)
    return res


# ---------- static UI (step 4) ----------
@app.get("/")
def index():
    f = config.STATIC_DIR / "index.html"
    if f.exists():
        return FileResponse(f, headers={"Cache-Control": "no-cache"})
    return {"app": "GamePortal", "version": VERSION}


if config.STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=config.STATIC_DIR), name="static")


@app.middleware("http")
async def _no_stale_ui(request, call_next):
    res = await call_next(request)
    if request.url.path.startswith("/static/"):
        res.headers["Cache-Control"] = "no-cache"  # always revalidate so UI updates show up
    return res
