import json
from typing import Any, AsyncIterator

import httpx

from . import config


class PorteroError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message


def _client() -> httpx.AsyncClient:
    return httpx.AsyncClient(base_url=config.PORTERO_URL, headers={"X-Portero-Token": config.PORTERO_TOKEN},
                             timeout=httpx.Timeout(30.0, read=600.0))


async def call(method: str, path: str, body: Any = None) -> Any:
    async with _client() as c:
        try:
            r = await c.request(method, path, json=body)
        except httpx.HTTPError as e:
            raise PorteroError(502, f"portero unreachable: {e}") from e
    if r.status_code >= 400:
        try:
            msg = r.json().get("error", r.text)
        except Exception:
            msg = r.text
        raise PorteroError(r.status_code, msg)
    return r.json() if r.content else None


async def pull(image: str) -> AsyncIterator[dict]:
    async with _client() as c:
        try:
            async with c.stream("POST", "/v1/images/pull", json={"image": image}) as r:
                if r.status_code >= 400:
                    raise PorteroError(r.status_code, (await r.aread()).decode(errors="replace"))
                async for line in r.aiter_lines():
                    if line.strip():
                        try:
                            yield json.loads(line)
                        except ValueError:
                            continue
        except httpx.HTTPError as e:
            raise PorteroError(502, f"portero unreachable: {e}") from e


async def logs(cid: str, tail: int = 200) -> str:
    async with _client() as c:
        r = await c.get(f"/v1/containers/{cid}/logs", params={"tail": tail})
    if r.status_code >= 400:
        raise PorteroError(r.status_code, r.text)
    return demux(r.content)


def demux(data: bytes) -> str:
    """Decode Docker's 8-byte-header multiplexed stream."""
    out, i = [], 0
    while i + 8 <= len(data):
        size = int.from_bytes(data[i + 4:i + 8], "big")
        out.append(data[i + 8:i + 8 + size].decode(errors="replace"))
        i += 8 + size
    return "".join(out) if out else data.decode(errors="replace")


async def probe_busy(ports: list[dict]) -> set[tuple[int, str]] | None:
    """Ask the portero which ports are held on the host. None = probe unavailable."""
    if config.PORT_PROBE != "portero":
        return None
    try:
        res = await call("POST", "/v1/ports/probe", {"ports": ports})
    except PorteroError:
        return None
    return {(b["port"], b["proto"]) for b in res.get("busy", [])}
