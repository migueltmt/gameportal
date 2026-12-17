"""Async install queue. One worker runs jobs sequentially; each job records
events that /api/jobs/{id}/events streams as Server-Sent Events."""
import asyncio
import json
import os
import time
import uuid

from . import config, db, portero


class Job:
    def __init__(self, instance_id: str):
        self.id = uuid.uuid4().hex[:12]
        self.instance_id = instance_id
        self.events: list[dict] = []
        self.done = False
        self.cond = asyncio.Condition()

    async def emit(self, **ev):
        ev["ts"] = time.time()
        async with self.cond:
            self.events.append(ev)
            if ev.get("stage") in ("done", "error"):
                self.done = True
            self.cond.notify_all()


JOBS: dict[str, Job] = {}
_queue: asyncio.Queue | None = None
_worker: asyncio.Task | None = None


def start_worker() -> None:
    global _queue, _worker
    _queue = asyncio.Queue()
    _worker = asyncio.create_task(_run())


async def stop_worker() -> None:
    if _worker:
        _worker.cancel()


async def enqueue(job: Job, spec: dict) -> None:
    JOBS[job.id] = job
    await job.emit(stage="queued", message="queued")
    assert _queue is not None
    await _queue.put((job, spec))


async def _run() -> None:
    assert _queue is not None
    while True:
        job, spec = await _queue.get()
        try:
            await _install(job, spec)
        except portero.PorteroError as e:
            _set_status(job.instance_id, "error")
            db.log_event(job.instance_id, "install_failed", e.message)
            await job.emit(stage="error", message=e.message)
        except Exception as e:  # noqa: BLE001
            _set_status(job.instance_id, "error")
            db.log_event(job.instance_id, "install_failed", repr(e))
            await job.emit(stage="error", message=str(e))


def _set_status(iid: str, status: str, container_id: str | None = None) -> None:
    with db.cur() as c:
        if container_id:
            c.execute("UPDATE instances SET status=?, container_id=? WHERE id=?", (status, container_id, iid))
        else:
            c.execute("UPDATE instances SET status=? WHERE id=?", (status, iid))


async def _install(job: Job, spec: dict) -> None:
    iid = spec["instance_id"]
    _set_status(iid, "installing")
    layers: dict[str, tuple[int, int]] = {}
    last_pct = -1
    await job.emit(stage="pull", message=f"pulling {spec['image']}", percent=0)
    async for ev in portero.pull(spec["image"]):
        if ev.get("error"):
            raise portero.PorteroError(502, ev["error"])
        d = ev.get("progressDetail") or {}
        if ev.get("id") and d.get("total"):
            layers[ev["id"]] = (d.get("current", 0), d["total"])
        if layers:
            cur = sum(a for a, _ in layers.values())
            tot = sum(b for _, b in layers.values())
            pct = int(cur * 100 / tot) if tot else 0
            if pct != last_pct:
                last_pct = pct
                await job.emit(stage="pull", message=ev.get("status", ""), percent=pct)
    await job.emit(stage="prepare", message="preparing volumes", percent=100)
    for v in spec["volumes"]:
        p = v["host"]
        os.makedirs(p, mode=0o777, exist_ok=True)
        try:
            os.chmod(p, 0o777)
        except OSError:
            pass
    await job.emit(stage="create", message="creating container")
    body = {k: spec[k] for k in ("instance_id", "image", "env", "ports", "volumes", "cmd", "memory_mb",
                                  "cpus", "stdin_open", "working_dir", "user", "cap_add")}
    body["start"] = True
    res = await portero.call("POST", "/v1/containers", body)
    _set_status(iid, "running", res["id"])
    db.log_event(iid, "installed", {"container": res["name"]})
    await job.emit(stage="done", message="server started", container_id=res["id"])


async def stream(job: Job):
    """SSE generator."""
    i = 0
    while True:
        async with job.cond:
            while i >= len(job.events) and not job.done:
                try:
                    await asyncio.wait_for(job.cond.wait(), timeout=15)
                except asyncio.TimeoutError:
                    yield ": keepalive\n\n"
            batch = job.events[i:]
            i += len(batch)
            finished = job.done and i >= len(job.events)
        for ev in batch:
            yield f"data: {json.dumps(ev)}\n\n"
        if finished:
            return
