# Problems to discuss

Open problems found while working. Each entry: date, who found it, what happened, evidence, temporary workaround, decision needed.

## P1 — Product API build from a Git URL fails on Windows (DD16)

**Date:** 2026-12-03 — **Found by:** Abdullah (with Claude)
**Status:** Resolved 2026-12-07 (Mohammed, with Claude); confirmed on Abdullah's machine 2026-12-08 after updating Docker Desktop (Docker Compose 5.8.1).

**Cause:** an old Docker Compose version. Same project, same command:
- v5.1.4: fails with the error below.
- v5.6.0 and v5.8.1: build the Product API from the Git URL successfully.

**Fix:** update Docker Desktop. No change to `docker-compose.yml` or DD16.
**README (Task 7.3):** state "Docker Compose v5.6.0 or newer".

**What happened:** On Abdullah's Windows machine, `docker compose up -d --build` fails before starting any container:
```
#1 [internal] load local bake definitions
failed to evaluate path "https://github.com/hbtn-edu/hbntory-products-api.git#08497b1263a39aaddaf43a405722cbe93fc25b78": CreateFile C:\Users\Talon\Projects\HBntory\https:: The filename, directory name, or volume label syntax is incorrect.
```
Docker Compose (using Bake) treats the Git URL in `build:` as a local path. Setting `$env:COMPOSE_BAKE = "false"` did not change anything (Bake is still used).

**Effect:** Because one build fails, no service starts, so `init_db.py` also fails with a connection timeout (the database is not running).

**Temporary workaround (works):**
1. Start the database alone: `docker compose up -d db`, then `python init_db.py` (worked: 2 branches, `admin`, `sara`, 3 stock rows).
2. Build the Product API image directly, then start Compose without building (**confirmed on Abdullah's machine, 2026-12-03:** `curl.exe http://localhost:5001/health` returned `{"status": "ok", "products": 40, "suppliers": 5}`):
   ```powershell
   docker build -t hbntory-external-products-api "https://github.com/hbtn-edu/hbntory-products-api.git#08497b1263a39aaddaf43a405722cbe93fc25b78"
   docker compose up -d --no-build
   ```

**To find out:** Does `docker compose up --build` work for Mohammed and Sultan? Compare `docker compose version` on the three machines.

**Decision needed:** If it fails on Windows in general, the mentor may hit it too. Options: document the workaround in the README, or change how DD16 brings in the Product API.

## P2 — Database port open on all network interfaces

**Date:** 2026-12-03 — **Found by:** Abdullah (with Claude)
**Status:** Open — to discuss with the team.

**What happened:** `docker compose ps` shows the database published as `0.0.0.0:5433->5432/tcp`, so any device on the same network (for example campus Wi-Fi) can try to connect. The Product API is also published as `5001:5000` on all interfaces.

**Decision needed:** Publish only on the local machine (`"127.0.0.1:5433:5432"` and `"127.0.0.1:5001:5000"`), and record that publishing the database at all is an exception to DD6 (needed so `init_db.py` can run from the host).

## P3 — Windows blocks `flask.exe` from the virtual environment

**Date:** 2026-12-04 — **Found by:** Abdullah (with Claude)
**Status:** Workaround found.

**What happened:** `flask --app app run` fails with "An Application Control policy has blocked this file" (Windows Smart App Control / Application Control blocks the unsigned `flask.exe` launcher in `.venv\Scripts`).

**Workaround:** run Flask through Python, which is allowed: `python -m flask --app app run --port 8000 --debug`. Same for pip: `python -m pip install -r requirements.txt`.

**Decision needed:** Use the `python -m ...` form in the README (Task 7.3) so it works on any Windows machine, including the mentor's.

## P4 — Windows Smart App Control blocks psycopg

**Date:** 2026-12-05 — **Found by:** Abdullah (with Claude)
**Status:** Worked around on Abdullah's machine; Docker avoids it.

**What happened:** running the Backoffice locally on Windows failed when it connected to PostgreSQL: `ImportError: no pq wrapper available` … `DLL load failed while importing pq: An Application Control policy has blocked this file`. Same cause as P3: Windows Smart App Control blocks unsigned files in `.venv`.

**What Abdullah did:** turned Smart App Control off (Windows Security → App & browser control). Note: Microsoft says it cannot be turned back on without reinstalling Windows, so this is each member's own choice.

**Better option:** run the Backoffice in Docker (`docker compose up -d --build`, service `backoffice`). The container is Linux, so Windows Application Control does not apply. This is also how the mentor will run it.
