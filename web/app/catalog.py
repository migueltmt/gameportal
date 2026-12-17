import re
from functools import lru_cache
from pathlib import Path

import yaml

from . import config

ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{0,47}$")
CAPS = {"rcon", "stdin", "logs_only", "config_editor", "mods", "world", "settings"}


class TemplateError(ValueError):
    pass


def validate_template(t: dict, source: str = "") -> dict:
    def need(cond: bool, msg: str):
        if not cond:
            raise TemplateError(f"{source}: {msg}")

    need(isinstance(t, dict), "template must be a mapping")
    need(bool(ID_RE.match(str(t.get("id", "")))), "invalid or missing id")
    need(bool(t.get("name")), "missing name")
    need(bool(t.get("image")), "missing image")
    ports = t.get("ports") or []
    for p in ports:
        need(isinstance(p.get("container"), int) and 1 <= p["container"] <= 65535, "bad container port")
        need(p.get("proto", "tcp") in ("tcp", "udp"), "bad proto")
        p.setdefault("proto", "tcp")
        p.setdefault("default", p["container"])
        p.setdefault("name", f"{p['container']}-{p['proto']}")
    vols = t.get("volumes") or []
    for v in vols:
        need(str(v.get("container", "")).startswith("/"), "volume container path must be absolute")
        sub = str(v.get("subdir", "data"))
        need(".." not in sub and not sub.startswith("/"), "bad volume subdir")
        v["subdir"] = sub
    t["ports"], t["volumes"] = ports, vols
    t.setdefault("env", {})
    t.setdefault("memory_mb", 2048)
    t.setdefault("cpus", 2)
    caps = t.setdefault("capabilities", [])
    need(set(caps) <= CAPS, f"unknown capabilities {set(caps) - CAPS}")
    t.setdefault("tier", "gold")
    # Optional per-game feature blocks; the UI shows a tab only when the block exists.
    q = t.get("query")  # optional generic player-count query: {type: a2s|mc|bedrock, port: <port name>}
    if q:
        need(q.get("type") in ("a2s", "mc", "bedrock"), "bad query type")
        need(q.get("port") in {p["name"] for p in ports}, "query port must name one of the template ports")
    if t.get("settings"):  # form-based editor over a key=value config file
        st = t["settings"]
        st.setdefault("source", "file")  # file: key=value config file | env: container environment variables
        need(st["source"] in ("file", "env"), "bad settings source")
        if st["source"] == "file":
            need(bool(st.get("file")) and ".." not in str(st["file"]) and not str(st["file"]).startswith("/"), "bad settings file")
        st.setdefault("fields", [])
        st.setdefault("format", "keyvalue")
        need(st["format"] in ("keyvalue", "shellvars", "xmlprops", "json"), "bad settings format")
        need(isinstance(st["fields"], list) and (st["fields"] or st["source"] == "file"), "settings needs fields")
        for f in st["fields"]:
            need(bool(f.get("key")) and re.fullmatch(r"[A-Za-z0-9_.\-]+", str(f["key"])) is not None, "bad settings key")
            f.setdefault("type", "text")
            need(f["type"] in ("text", "number", "bool", "select", "password"), "bad settings field type")
            if f["type"] == "select":
                need(isinstance(f.get("options"), list) and f["options"], "select needs options")
            if not isinstance(f.get("label"), dict):
                f["label"] = {"en": str(f.get("label") or f["key"])}
        st.setdefault("requires_stopped", False)
        if "settings" not in caps:
            caps.append("settings")
    if t.get("mods"):
        m = t["mods"]
        need(bool(m.get("file")) and isinstance(m.get("keys"), list) and m["keys"], "mods needs file and keys")
        need(".." not in str(m["file"]) and not str(m["file"]).startswith("/"), "bad mods file")
        for k in m["keys"]:
            need(bool(k.get("key")), "mods key missing")
            k.setdefault("label", k["key"])
            k.setdefault("separator", ";")
        if "mods" not in caps:
            caps.append("mods")
    if t.get("world"):
        w = t["world"]
        need(isinstance(w.get("paths"), list) and w["paths"], "world needs paths")
        for p in w["paths"]:
            need(".." not in str(p) and not str(p).startswith("/"), "bad world path")
        if "world" not in caps:
            caps.append("world")
    return t


def _linuxgsm_settings(t: dict) -> None:
    """LinuxGSM games all keep their launcher settings in lgsm/config-lgsm/<code>server/<code>server.cfg (shell vars):
    expose them through the generic editor (every key found in the file is editable)."""
    code = str(t["image"]).rsplit(":", 1)[-1]
    if t.get("source") == "linuxgsm" and not t.get("settings") and re.fullmatch(r"[a-z0-9]+", code):
        t["settings"] = {"source": "file", "format": "shellvars", "file": f"{(t['volumes'] or [{'subdir': 'data'}])[0]['subdir']}/lgsm/config-lgsm/{code}server/{code}server.cfg",
                         "fields": [], "requires_stopped": False}
        if "settings" not in t["capabilities"]:
            t["capabilities"].append("settings")


@lru_cache(maxsize=1)
def load_all() -> dict[str, dict]:
    out: dict[str, dict] = {}
    for tier in ("gold", "linuxgsm"):
        d = Path(config.CATALOG_DIR) / tier
        if not d.is_dir():
            continue
        for f in sorted(d.glob("*.yaml")):
            try:
                t = validate_template(yaml.safe_load(f.read_text(encoding="utf-8")), f.name)
            except (TemplateError, yaml.YAMLError):
                continue
            t["tier"] = tier
            _linuxgsm_settings(t)
            out.setdefault(t["id"], t)
    return out


def reload() -> None:
    load_all.cache_clear()
