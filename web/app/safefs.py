"""Backups and file editing for instance data. Everything is confined to
INSTANCES_DIR/<instance_id>/ ; backups live in INSTANCES_DIR/_backups/."""
import re
import shutil
import tarfile
import time
from pathlib import Path

from fastapi import HTTPException

from . import config

MAX_EDIT_BYTES = 1_000_000


def root_of(iid: str) -> Path:
    return (config.INSTANCES_DIR / iid).resolve()


def safe_path(iid: str, rel: str) -> Path:
    """Resolve rel inside the instance directory; reject traversal and symlink escapes."""
    root = root_of(iid)
    if "\x00" in rel:
        raise HTTPException(400, detail={"error": "bad_path"})
    p = (root / rel.lstrip("/")).resolve()
    if p != root and root not in p.parents:
        raise HTTPException(400, detail={"error": "path_outside_instance"})
    return p


def list_dir(iid: str, rel: str = "") -> list[dict]:
    p = safe_path(iid, rel)
    if not p.is_dir():
        raise HTTPException(404, detail={"error": "not_a_directory"})
    out = []
    for c in sorted(p.iterdir(), key=lambda x: (not x.is_dir(), x.name.lower())):
        try:
            st = c.stat()
        except OSError:
            continue
        out.append({"name": c.name, "dir": c.is_dir(), "size": st.st_size, "mtime": st.st_mtime,
                    "editable": c.is_file() and st.st_size <= MAX_EDIT_BYTES and not c.is_symlink()})
    return out


def read_text(iid: str, rel: str) -> str:
    p = safe_path(iid, rel)
    if not p.is_file():
        raise HTTPException(404, detail={"error": "not_a_file"})
    if p.stat().st_size > MAX_EDIT_BYTES:
        raise HTTPException(413, detail={"error": "file_too_large", "max": MAX_EDIT_BYTES})
    data = p.read_bytes()
    if b"\x00" in data:
        raise HTTPException(415, detail={"error": "binary_file"})
    return data.decode("utf-8", errors="replace")


def write_text(iid: str, rel: str, content: str) -> dict:
    """Overwrite an existing file, always leaving <name>.bak with the previous content."""
    p = safe_path(iid, rel)
    if not p.is_file():
        raise HTTPException(404, detail={"error": "not_a_file"})
    if len(content.encode()) > MAX_EDIT_BYTES:
        raise HTTPException(413, detail={"error": "file_too_large", "max": MAX_EDIT_BYTES})
    bak = p.with_name(p.name + ".bak")
    shutil.copy2(p, bak)
    p.write_text(content, encoding="utf-8")
    return {"ok": True, "backup": bak.name}


# ---------- backups ----------
def backups_dir() -> Path:
    d = config.INSTANCES_DIR / "_backups"
    d.mkdir(parents=True, exist_ok=True)
    return d


def _name_re(iid: str) -> re.Pattern:
    return re.compile(rf"^{re.escape(iid)}-\d{{8}}-\d{{6}}(-pre-restore|-pre-delete|-pre-reset|-world|-auto)?\.tar\.gz$")


def create_backup(iid: str, kind: str = "", only: list[str] | None = None) -> Path:
    """only: relative paths to include (world backups); default is the whole instance."""
    assert kind in ("", "-pre-restore", "-pre-delete", "-pre-reset", "-world", "-auto")
    src = root_of(iid)
    dest = backups_dir() / f"{iid}-{time.strftime('%Y%m%d-%H%M%S')}{kind}.tar.gz"
    n = 1
    while dest.exists():  # two backups in the same second
        time.sleep(1.05)
        dest = backups_dir() / f"{iid}-{time.strftime('%Y%m%d-%H%M%S')}{kind}.tar.gz"
        n += 1
        if n > 3:
            raise HTTPException(500, detail={"error": "backup_name_clash"})
    with tarfile.open(dest, "w:gz") as tar:
        if only is not None:
            for rel in only:
                p = safe_path(iid, rel)
                if p.exists():
                    tar.add(p, arcname=f"{iid}/{rel.strip('/')}")
        elif src.exists():
            tar.add(src, arcname=iid)
    return dest


def list_backups(iid: str) -> list[dict]:
    rx = _name_re(iid)
    out = []
    for f in backups_dir().iterdir():
        if rx.match(f.name):
            st = f.stat()
            out.append({"name": f.name, "size": st.st_size, "mtime": st.st_mtime})
    return sorted(out, key=lambda b: b["mtime"], reverse=True)


def backup_file(iid: str, name: str) -> Path:
    if not _name_re(iid).match(name):
        raise HTTPException(400, detail={"error": "bad_backup_name"})
    p = backups_dir() / name
    if not p.is_file():
        raise HTTPException(404, detail={"error": "backup_not_found"})
    return p


def delete_backup(iid: str, name: str) -> None:
    backup_file(iid, name).unlink()


def _check_members(tar: tarfile.TarFile, iid: str) -> None:
    for m in tar.getmembers():
        parts = Path(m.name).parts
        if m.name.startswith("/") or ".." in parts or not parts or parts[0] != iid:
            raise HTTPException(400, detail={"error": "unsafe_archive", "member": m.name})
        if m.issym() or m.islnk() or m.isdev() or m.isfifo():
            raise HTTPException(400, detail={"error": "unsafe_archive", "member": m.name})


def restore_backup(iid: str, name: str, world_paths: list[str] | None = None) -> dict:
    """Destructive: a '-pre-restore' backup of the current data is written first."""
    arc = backup_file(iid, name)
    with tarfile.open(arc, "r:gz") as tar:
        _check_members(tar, iid)  # validate before touching anything
        safety = create_backup(iid, "-pre-restore")
        tmp = config.INSTANCES_DIR / f"_restore-{iid}-{int(time.time())}"
        tmp.mkdir(parents=True)
        try:
            tar.extractall(tmp, filter="data")
        except Exception:
            shutil.rmtree(tmp, ignore_errors=True)
            raise
    cur = root_of(iid)
    if name.endswith("-world.tar.gz"):
        # A world backup only replaces the world paths; the rest of the instance is untouched.
        for rel in world_paths or []:
            src, dst = tmp / iid / rel.strip("/"), safe_path(iid, rel)
            if src.exists():
                if dst.exists():
                    shutil.rmtree(dst) if dst.is_dir() else dst.unlink()
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(src), str(dst))
    else:
        if cur.exists():
            shutil.rmtree(cur)
        shutil.move(str(tmp / iid), str(cur))
    shutil.rmtree(tmp, ignore_errors=True)
    return {"ok": True, "safety_backup": safety.name}


# ---------- mods (key=a;b;c lists in a game's config file) ----------
def read_mod_lists(iid: str, spec: dict) -> list[dict]:
    p = safe_path(iid, spec["file"])
    text = p.read_text(encoding="utf-8", errors="replace") if p.is_file() else ""
    out = []
    for k in spec["keys"]:
        m = re.search(rf"^{re.escape(k['key'])}=(.*)$", text, re.M)
        raw = m.group(1).strip() if m else ""
        out.append({"key": k["key"], "label": k["label"], "separator": k["separator"],
                    "values": [v.strip() for v in raw.split(k["separator"]) if v.strip()]})
    return out


def write_mod_list(iid: str, spec: dict, key: str, values: list[str]) -> dict:
    k = next((x for x in spec["keys"] if x["key"] == key), None)
    if not k:
        raise HTTPException(400, detail={"error": "unknown_key"})
    for v in values:
        if k["separator"] in v or "\n" in v or "\r" in v or not v.strip():
            raise HTTPException(400, detail={"error": "bad_value", "value": v})
    p = safe_path(iid, spec["file"])
    if not p.is_file():
        raise HTTPException(409, detail={"error": "config_not_found", "file": spec["file"]})
    text = p.read_text(encoding="utf-8")
    line = f"{key}={k['separator'].join(v.strip() for v in values)}"
    rx = re.compile(rf"^{re.escape(key)}=.*$", re.M)
    new = rx.sub(lambda _: line, text, count=1) if rx.search(text) else text.rstrip("\n") + "\n" + line + "\n"
    return write_text(iid, spec["file"], new)


# ---------- game settings (form over a key=value config file) ----------
SECRET_MASK = "********"


def _kv(text: str, key: str):
    return re.search(rf"^{re.escape(key)}[ \t]*=[ \t]*(.*?)[ \t]*$", text, re.M)


def read_settings(iid: str, spec: dict) -> dict:
    p = safe_path(iid, spec["file"])
    exists = p.is_file()
    text = p.read_text(encoding="utf-8", errors="replace") if exists else ""
    values = {}
    for f in spec["fields"]:
        m = _kv(text, f["key"])
        v = m.group(1) if m else str(f.get("default", ""))
        values[f["key"]] = SECRET_MASK if (f["type"] == "password" and v) else v
    return {"exists": exists, "values": values}


def write_settings(iid: str, spec: dict, values: dict[str, str]) -> dict:
    fields = {f["key"]: f for f in spec["fields"]}
    p = safe_path(iid, spec["file"])
    if not p.is_file():
        raise HTTPException(409, detail={"error": "config_not_found", "file": spec["file"]})
    text = p.read_text(encoding="utf-8")
    for key, raw in values.items():
        f = fields.get(key)
        if not f:
            raise HTTPException(400, detail={"error": "unknown_key", "key": key})
        v = str(raw).strip()
        if f["type"] == "password" and v == SECRET_MASK:
            continue  # untouched
        if "\n" in v or "\r" in v:
            raise HTTPException(400, detail={"error": "bad_value", "key": key})
        if f["type"] == "number":
            try:
                n = float(v)
            except ValueError:
                raise HTTPException(400, detail={"error": "bad_value", "key": key})
            if (f.get("min") is not None and n < f["min"]) or (f.get("max") is not None and n > f["max"]):
                raise HTTPException(400, detail={"error": "out_of_range", "key": key})
        elif f["type"] == "bool":
            if v not in ("true", "false"):
                raise HTTPException(400, detail={"error": "bad_value", "key": key})
        elif f["type"] == "select" and v not in [str(o) for o in f["options"]]:
            raise HTTPException(400, detail={"error": "bad_value", "key": key})
        line = f"{key}={v}"
        rx = re.compile(rf"^{re.escape(key)}[ \t]*=.*$", re.M)
        text = rx.sub(lambda _: line, text, count=1) if rx.search(text) else text.rstrip("\n") + "\n" + line + "\n"
    return write_text(iid, spec["file"], text)


# ---------- world ----------
def _size(p: Path) -> int:
    if p.is_file():
        return p.stat().st_size
    return sum(f.stat().st_size for f in p.rglob("*") if f.is_file() and not f.is_symlink())


def world_info(iid: str, paths: list[str]) -> list[dict]:
    out = []
    for rel in paths:
        p = safe_path(iid, rel)
        out.append({"path": rel, "exists": p.exists(), "size": _size(p) if p.exists() else 0,
                    "mtime": p.stat().st_mtime if p.exists() else None})
    return out


def reset_world(iid: str, paths: list[str]) -> dict:
    """Destructive: full '-pre-reset' backup first, then the world paths are removed."""
    safety = create_backup(iid, "-pre-reset")
    for rel in paths:
        p = safe_path(iid, rel)
        if p == root_of(iid):
            raise HTTPException(400, detail={"error": "bad_world_path"})
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()
    return {"ok": True, "safety_backup": safety.name}
