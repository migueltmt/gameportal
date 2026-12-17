"""Minimal Source-RCON client (also used by Minecraft, Palworld, Project Zomboid, CS2)."""
import asyncio
import re
import struct

AUTH, AUTH_RESP, EXEC, RESP = 3, 2, 2, 0


class RconError(Exception):
    pass


def _pack(req_id: int, ptype: int, body: str) -> bytes:
    payload = struct.pack("<ii", req_id, ptype) + body.encode() + b"\x00\x00"
    return struct.pack("<i", len(payload)) + payload


async def _read(reader: asyncio.StreamReader, timeout: float):
    raw = await asyncio.wait_for(reader.readexactly(4), timeout)
    (size,) = struct.unpack("<i", raw)
    if size < 10 or size > 65536:
        raise RconError("bad packet size")
    data = await asyncio.wait_for(reader.readexactly(size), timeout)
    req_id, ptype = struct.unpack("<ii", data[:8])
    return req_id, ptype, data[8:-2].decode(errors="replace")


async def run(host: str, port: int, password: str, command: str, timeout: float = 5.0) -> str:
    try:
        reader, writer = await asyncio.wait_for(asyncio.open_connection(host, port), timeout)
    except (OSError, asyncio.TimeoutError) as e:
        raise RconError(f"cannot connect to {host}:{port}") from e
    try:
        writer.write(_pack(1, AUTH, password))
        await writer.drain()
        while True:  # some servers send an empty RESPONSE before AUTH_RESPONSE
            rid, ptype, _ = await _read(reader, timeout)
            if ptype == AUTH_RESP:
                if rid == -1:
                    raise RconError("authentication failed")
                break
        writer.write(_pack(2, EXEC, command))
        await writer.drain()
        out = []
        _, _, body = await _read(reader, timeout)
        out.append(body)
        while True:  # collect continuation packets until the line goes idle
            try:
                _, _, body = await _read(reader, 0.4)
            except (asyncio.TimeoutError, asyncio.IncompleteReadError):
                break
            out.append(body)
        return "".join(out)
    except asyncio.TimeoutError as e:
        raise RconError("timeout") from e
    except asyncio.IncompleteReadError as e:
        raise RconError("connection closed") from e
    finally:
        writer.close()


def parse_players(spec: dict, output: str) -> list[dict]:
    """spec (from the template): players_regex (per line, named groups name[/id]) or players_list_regex (names group split by ', ')."""
    players = []
    if spec.get("players_list_regex"):
        m = re.search(spec["players_list_regex"], output)
        if m and m.group("names").strip():
            players = [{"name": n.strip()} for n in m.group("names").split(",") if n.strip()]
    elif spec.get("players_regex"):
        rx = re.compile(spec["players_regex"])
        for line in output.splitlines():
            m = rx.match(line.strip())
            if m:
                d = m.groupdict()
                players.append({"name": d["name"].strip(), **({"id": d["id"]} if d.get("id") else {})})
    return players
