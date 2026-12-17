# GamePortal

Three isolated layers: `web` (FastAPI, no Docker access) → `portero` (Go, the only owner of docker.sock, label whitelist) → game containers `gp-<id>`.

## Install (compose only, no source needed)

Images are published to GHCR by GitHub Actions (`ghcr.io/migueltmt/gameportal-web` and `gameportal-portero`, game catalog baked in).
Just use `docker-compose.yml` (on ZimaOS: Custom Install, paste it), change `PORTERO_TOKEN` (>=16 chars), and open `http://<host>:8095`.

    docker compose up -d

## Build from source (development)

    docker build -t ghcr.io/migueltmt/gameportal-portero:latest ./portero
    docker build -t ghcr.io/migueltmt/gameportal-web:latest -f web/Dockerfile .
    docker compose up -d

Dev checks: `cd portero && go vet ./... && go test ./... && go build`, `cd web && python -m compileall app && pytest tests`,
`python catalog/scripts/sync_linuxgsm.py` to regenerate the LinuxGSM catalog.

## Known limitations
- **Host port probe:** web asks the portero, which runs a throw-away helper container (its own image, `--network host`, all caps dropped) to try binding each port on 0.0.0.0. Verified only against a fake Docker API; first real run on ZimaOS should confirm it. If it fails, web falls back to a local probe, which cannot see host ports.
- Images were not pulled/started in testing; capability needs (`cap_add`) per image are best guesses.
- LinuxGSM templates publish every detected port as tcp+udp; 44 games had no detectable ports.
- Per-game features are declared in the template YAML and the UI shows a tab only when present: `rcon:` (Players, RCON console), `mods:` (lists like `Mods=a;b` in a config file, `{ENV}` allowed in the path; only Project Zomboid so far), `world:` (world paths for backup/restore/reset; 9 Gold games). RCON/world paths were not tested against real servers. Backups and Files are implemented (restore rejects archives containing symlinks; world backups restore only the world paths).
