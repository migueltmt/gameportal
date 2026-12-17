#!/usr/bin/env python3
"""Generate catalog/linuxgsm/*.yaml from the LinuxGSM server list.

Usage: python sync_linuxgsm.py [--out ../linuxgsm] [--workers 8]

Image: ghcr.io/gameservermanagers/gameserver:<shortname>
Ports are read from each game's lgsm default config (variables named *port).
LinuxGSM does not record protocol, so each port is published as tcp AND udp
(conservative for collision checks). Games with no port variables get
`ports: []` and `ports_unknown: true`; set them by hand in a Gold template.
"""
import argparse
import csv
import io
import re
import sys
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

RAW = "https://raw.githubusercontent.com/GameServerManagers/LinuxGSM/master/lgsm"
IMAGE = "ghcr.io/gameservermanagers/gameserver"
PORT_RE = re.compile(r'^\s*([a-z0-9_]*port)\s*=\s*"?(\d{2,5})"?\s*(?:#.*)?$', re.M)
SKIP_VARS = {"sshport", "ftpport", "httpport_proxy"}


def fetch(url: str) -> str | None:
    try:
        with urllib.request.urlopen(url, timeout=30) as r:
            return r.read().decode("utf-8", "replace")
    except Exception:
        return None


def ports_for(server: str) -> list[dict]:
    text = fetch(f"{RAW}/config-default/config-lgsm/{server}/_default.cfg") or ""
    out, seen = [], set()
    for var, num in PORT_RE.findall(text):
        n = int(num)
        if var in SKIP_VARS or not 1 <= n <= 65535:
            continue
        for proto in ("udp", "tcp"):
            if (n, proto) in seen:
                continue
            seen.add((n, proto))
            out.append({"name": f"{var}-{proto}", "container": n, "proto": proto, "default": n})
    return out


def build(row: dict) -> dict:
    short, server, game = row["shortname"], row["gameservername"], row["gamename"]
    ports = ports_for(server)
    t = {
        "id": f"lgsm-{short}",
        "name": game,
        "image": f"{IMAGE}:{short}",
        "memory_mb": 4096,
        "cpus": 2,
        "capabilities": ["logs_only", "config_editor"],
        "ports": ports,
        "volumes": [{"container": "/data", "subdir": "data"}],
        "env": {},
        "cap_add": ["CHOWN", "SETUID", "SETGID", "DAC_OVERRIDE", "FOWNER"],
        "source": "linuxgsm",
    }
    if not ports:
        t["ports_unknown"] = True
    return t


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(Path(__file__).resolve().parent.parent / "linuxgsm"))
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    text = fetch(f"{RAW}/data/serverlist.csv")
    if not text:
        print("could not download serverlist.csv", file=sys.stderr)
        return 1
    rows = [r for r in csv.DictReader(io.StringIO(text)) if r.get("shortname") and r["shortname"] != "core"]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(a.workers) as ex:
        templates = list(ex.map(build, rows))
    for t in templates:
        (out / f"{t['id']}.yaml").write_text(yaml.safe_dump(t, sort_keys=False, allow_unicode=True), encoding="utf-8")
    unknown = sum(1 for t in templates if t.get("ports_unknown"))
    print(f"wrote {len(templates)} templates to {out} ({unknown} without detected ports)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
