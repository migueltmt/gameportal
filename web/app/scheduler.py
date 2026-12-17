"""Per-instance scheduled restarts and backups (game-agnostic). Times use the container TZ."""
import asyncio
import os
from datetime import datetime
from zoneinfo import ZoneInfo

from . import db

try:
    TZ = ZoneInfo(os.getenv("TZ") or "UTC")
except Exception:  # unknown zone name: fall back to UTC
    TZ = ZoneInfo("UTC")
TZ_NAME = getattr(TZ, "key", "UTC")
DEFAULTS = {"restart_on": 0, "restart_time": "04:00", "restart_days": "0,1,2,3,4,5,6",
            "backup_on": 0, "backup_time": "03:00", "backup_days": "0,1,2,3,4,5,6", "backup_keep": 7}


def get(iid: str) -> dict:
    with db.cur() as c:
        r = c.execute("SELECT * FROM schedules WHERE instance_id=?", (iid,)).fetchone()
    d = dict(r) if r else {"instance_id": iid, **DEFAULTS, "last_restart": "", "last_backup": ""}
    return {**d, "restart_on": bool(d["restart_on"]), "backup_on": bool(d["backup_on"]),
            "restart_days": [int(x) for x in d["restart_days"].split(",") if x != ""],
            "backup_days": [int(x) for x in d["backup_days"].split(",") if x != ""], "tz": TZ_NAME}


def save(iid: str, v: dict) -> None:
    with db.cur() as c:
        c.execute("""INSERT INTO schedules(instance_id,restart_on,restart_time,restart_days,backup_on,backup_time,backup_days,backup_keep)
            VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(instance_id) DO UPDATE SET restart_on=excluded.restart_on, restart_time=excluded.restart_time,
            restart_days=excluded.restart_days, backup_on=excluded.backup_on, backup_time=excluded.backup_time,
            backup_days=excluded.backup_days, backup_keep=excluded.backup_keep""",
                  (iid, int(v["restart_on"]), v["restart_time"], ",".join(map(str, sorted(set(v["restart_days"])))),
                   int(v["backup_on"]), v["backup_time"], ",".join(map(str, sorted(set(v["backup_days"])))), v["backup_keep"]))


def _mark(iid: str, col: str, key: str) -> None:
    with db.cur() as c:
        c.execute(f"UPDATE schedules SET {col}=? WHERE instance_id=?", (key, iid))


async def loop(do_restart, do_backup) -> None:
    """Every 20 s: run what is due this minute (once per minute key)."""
    while True:
        try:
            now = datetime.now(TZ)
            hhmm, key, wd = now.strftime("%H:%M"), now.strftime("%Y-%m-%d %H:%M"), now.weekday()
            with db.cur() as c:
                ids = [r["instance_id"] for r in c.execute("SELECT instance_id FROM schedules WHERE restart_on=1 OR backup_on=1")]
            for iid in ids:
                s = get(iid)
                if s["backup_on"] and s["backup_time"] == hhmm and wd in s["backup_days"] and s["last_backup"] != key:
                    _mark(iid, "last_backup", key)
                    await do_backup(iid, s["backup_keep"])
                if s["restart_on"] and s["restart_time"] == hhmm and wd in s["restart_days"] and s["last_restart"] != key:
                    _mark(iid, "last_restart", key)
                    await do_restart(iid)
        except Exception as e:  # never let the scheduler die
            print("scheduler error:", e, flush=True)
        await asyncio.sleep(20)
