import socket

from fastapi import HTTPException

from . import config, db


def meminfo_mb(path: str = "/proc/meminfo") -> dict:
    vals = {}
    with open(path) as f:
        for line in f:
            k, _, v = line.partition(":")
            vals[k] = int(v.split()[0]) // 1024
    return {"total_mb": vals["MemTotal"], "available_mb": vals.get("MemAvailable", vals["MemFree"])}


def ram_check(new_mb: int, exclude_instance: str | None = None, meminfo: dict | None = None) -> dict:
    m = meminfo or meminfo_mb()
    safe = m["total_mb"] - config.RESERVED_RAM_MB
    with db.cur() as c:
        rows = c.execute("SELECT id, memory_mb FROM instances WHERE status != 'removed'").fetchall()
    committed = sum(r["memory_mb"] for r in rows if r["id"] != exclude_instance)
    return {"safe_budget_mb": safe, "committed_mb": committed, "requested_mb": new_mb,
            "free_budget_mb": safe - committed, "ok": committed + new_mb <= safe}


def used_ports_by_instances(exclude_instance: str | None = None) -> set[tuple[int, str]]:
    import json
    used = set()
    with db.cur() as c:
        for r in c.execute("SELECT id, ports FROM instances WHERE status != 'removed'"):
            if r["id"] == exclude_instance:
                continue
            for p in json.loads(r["ports"]):
                used.add((p["host"], p["proto"]))
    return used


def candidate_ports(wanted: list[dict], span: int = 40) -> list[dict]:
    """Ports to probe up-front: the requested ones plus nearby suggestion candidates."""
    out, seen = [], set()
    for w in wanted:
        for p in range(w["host"], min(w["host"] + span + 1, 65536)):
            if (p, w["proto"]) not in seen:
                seen.add((p, w["proto"]))
                out.append({"port": p, "proto": w["proto"]})
    return out


def host_port_busy(port: int, proto: str, busy: set[tuple[int, str]] | None = None) -> bool:
    """busy: result of the portero's host-namespace probe (accurate). Without it
    we fall back to binding inside this container (PORT_PROBE=local), which only
    sees this container's own network namespace."""
    if busy is not None:
        return (port, proto) in busy
    if config.PORT_PROBE != "local":
        return False
    kind = socket.SOCK_STREAM if proto == "tcp" else socket.SOCK_DGRAM
    s = socket.socket(socket.AF_INET, kind)
    try:
        if proto == "tcp":
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 0)
        s.bind(("0.0.0.0", port))
        return False
    except OSError:
        return True
    finally:
        s.close()


def suggest_port(start: int, proto: str, taken: set[tuple[int, str]], busy=None) -> int | None:
    for p in range(start + 1, min(start + 500, 65535)):
        if (p, proto) not in taken and not host_port_busy(p, proto, busy):
            return p
    return None


def port_check(wanted: list[dict], exclude_instance: str | None = None, busy=None) -> list[dict]:
    """wanted: [{name, host, proto}] -> list of conflicts with suggestions."""
    taken = used_ports_by_instances(exclude_instance)
    seen: set[tuple[int, str]] = set()
    reserved = {(w["host"], w["proto"]) for w in wanted}  # never suggest a port another entry asks for
    conflicts = []
    for w in wanted:
        key = (w["host"], w["proto"])
        reason = None
        if key in taken:
            reason = "used_by_instance"
        elif key in seen:
            reason = "duplicate_in_request"
        elif host_port_busy(w["host"], w["proto"], busy):
            reason = "busy_on_host"
        seen.add(key)
        if reason:
            sug = suggest_port(w["host"], w["proto"], taken | seen | reserved, busy)
            if sug:
                reserved.add((sug, w["proto"]))
            conflicts.append({"name": w["name"], "host": w["host"], "proto": w["proto"], "reason": reason,
                              "suggestion": sug})
    return conflicts


def raise_conflict(ports: list[dict], ram: dict) -> None:
    if ports or not ram["ok"]:
        raise HTTPException(409, detail={"error": "conflict", "port_conflicts": ports, "ram": ram})
