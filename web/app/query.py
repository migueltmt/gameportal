"""Generic player-count queries (game-agnostic): Steam A2S, Minecraft Java ping, Minecraft Bedrock ping."""
import asyncio
import json
import os
import struct

TIMEOUT = 2.5


class QueryError(Exception):
    pass


async def a2s(host: str, port: int) -> dict:
    """Steam A2S_INFO over UDP (Valve games, Valheim, Rust, ...)."""
    loop = asyncio.get_running_loop()
    fut: asyncio.Future = loop.create_future()

    class P(asyncio.DatagramProtocol):
        def datagram_received(self, data, addr):
            if not fut.done():
                fut.set_result(data)

        def error_received(self, exc):
            if not fut.done():
                fut.set_exception(QueryError(str(exc)))

    tr, _ = await loop.create_datagram_endpoint(P, remote_addr=(host, port))
    try:
        req = b"\xff\xff\xff\xffTSource Engine Query\x00"
        tr.sendto(req)
        data = await asyncio.wait_for(fut, TIMEOUT)
        if data[4:5] == b"A":  # challenge
            fut = loop.create_future()
            tr.sendto(req + data[5:9])
            data = await asyncio.wait_for(fut, TIMEOUT)
        if data[4:5] != b"I":
            raise QueryError("unexpected a2s reply")
        i = 6  # header(4) + 'I' + protocol
        for _ in range(4):  # name, map, folder, game
            i = data.index(b"\x00", i) + 1
        i += 2  # app id
        return {"count": data[i], "max": data[i + 1]}
    except (asyncio.TimeoutError, ValueError, IndexError) as e:
        raise QueryError("a2s failed") from e
    finally:
        tr.close()


def _varint(n: int) -> bytes:
    out = b""
    while True:
        b = n & 0x7F
        n >>= 7
        out += bytes([b | (0x80 if n else 0)])
        if not n:
            return out


async def _read_varint(r: asyncio.StreamReader) -> int:
    n = 0
    for s in range(0, 35, 7):
        b = (await asyncio.wait_for(r.readexactly(1), TIMEOUT))[0]
        n |= (b & 0x7F) << s
        if not b & 0x80:
            return n
    raise QueryError("bad varint")


async def mcping(host: str, port: int) -> dict:
    """Minecraft Java server-list ping (TCP)."""
    try:
        r, w = await asyncio.wait_for(asyncio.open_connection(host, port), TIMEOUT)
    except (OSError, asyncio.TimeoutError) as e:
        raise QueryError("connect failed") from e
    try:
        h = b"\x00" + _varint(765) + _varint(len(host.encode())) + host.encode() + struct.pack(">H", port) + _varint(1)
        w.write(_varint(len(h)) + h + b"\x01\x00")
        await w.drain()
        await _read_varint(r)  # packet length
        await _read_varint(r)  # packet id
        n = await _read_varint(r)
        raw = await asyncio.wait_for(r.readexactly(min(n, 1 << 20)), TIMEOUT)
        pl = json.loads(raw.decode(errors="replace")).get("players", {})
        return {"count": int(pl.get("online", 0)), "max": int(pl.get("max", 0))}
    except (asyncio.TimeoutError, asyncio.IncompleteReadError, ValueError, QueryError) as e:
        raise QueryError("mc ping failed") from e
    finally:
        w.close()


async def bedrock(host: str, port: int) -> dict:
    """Minecraft Bedrock RakNet unconnected ping (UDP)."""
    loop = asyncio.get_running_loop()
    fut: asyncio.Future = loop.create_future()

    class P(asyncio.DatagramProtocol):
        def datagram_received(self, data, addr):
            if not fut.done():
                fut.set_result(data)

    tr, _ = await loop.create_datagram_endpoint(P, remote_addr=(host, port))
    try:
        magic = bytes.fromhex("00ffff00fefefefefdfdfdfd12345678")
        tr.sendto(b"\x01" + struct.pack(">q", 0) + magic + os.urandom(8))
        data = await asyncio.wait_for(fut, TIMEOUT)
        n = struct.unpack(">H", data[33:35])[0]
        parts = data[35:35 + n].decode(errors="replace").split(";")
        return {"count": int(parts[4]), "max": int(parts[5])}
    except (asyncio.TimeoutError, ValueError, IndexError, struct.error) as e:
        raise QueryError("bedrock ping failed") from e
    finally:
        tr.close()


QUERIES = {"a2s": a2s, "mc": mcping, "bedrock": bedrock}
