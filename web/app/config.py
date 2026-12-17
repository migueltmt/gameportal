import os
from pathlib import Path

PORTAL_DIR = Path(os.getenv("PORTAL_DIR", "/DATA/AppData/gameportal/portal"))
INSTANCES_DIR = Path(os.getenv("INSTANCES_DIR", "/DATA/AppData/gameportal/instances"))
CATALOG_DIR = Path(os.getenv("CATALOG_DIR", "/app/catalog"))
STATIC_DIR = Path(os.getenv("STATIC_DIR", str(Path(__file__).resolve().parent.parent / "static")))
PORTERO_URL = os.getenv("PORTERO_URL", "http://gameportal-portero:8085")
PORTERO_TOKEN = os.getenv("PORTERO_TOKEN", "")
RESERVED_RAM_MB = int(os.getenv("RESERVED_RAM_MB", "2048"))
# portero: ask the portero to probe in the host network namespace (accurate)
# local: bind inside this container (only sees its own namespace); off: skip
PORT_PROBE = {"1": "local", "0": "off"}.get(os.getenv("PORT_PROBE", "portero"), os.getenv("PORT_PROBE", "portero"))
SESSION_TTL = 12 * 3600
LOCK_MAX_FAILS = 5
LOCK_SECONDS = 15 * 60
PBKDF2_ITERATIONS = 600_000
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "0") == "1"
RCON_HOST = os.getenv("RCON_HOST", "host.docker.internal")   # host where published game ports are reachable
PUBLIC_HOST = os.getenv("PUBLIC_HOST", "")  # shown in the Server screen, e.g. 192.168.10.64
