# Project status

**Current task:** 1. Database Design and Backoffice Foundation — Starting (MVP steps 1–2)
**Previous task:** 0. Architecture and Planning — all four deliverables drafted (Implemented, unverified; team read-through pending)
<<<<<<< Updated upstream
**Last updated:** 2026-12-10
=======
**Last updated:** 2026-12-11
>>>>>>> Stashed changes

## Task 0 deliverables
| Deliverable | Status |
|---|---|
| Architecture document | Implemented, unverified — draft v1 [architecture.md](architecture.md) |
| Initial service diagram | Implemented, unverified — Mermaid diagram in architecture.md |
| Communication decision record | Implemented, unverified — D1–D4 decided ([communication.md](decisions/communication.md)) |
| MVP definition | Implemented, unverified — draft v1 [mvp.md](mvp.md) |

## Blockers / missing inputs
- Q10: done for all three members (2026-12-02) — Git, Docker Desktop and Python installed; Docker verified running for Abdullah and Sultan.
- None other. Product API reviewed: see [external-product-api.md](external-product-api.md).

## Open decisions
Communication decisions D1–D4 were decided on 2026-12-01 (SSR, REST, Streamable HTTP, extend our own MCP server read-only); see [decisions/communication.md](decisions/communication.md).
1. Does the foundation include a minimal Backoffice service (Flask, `/health` only) so the SQLAlchemy models and seed script have a place to run? The database is not published to the host (DD6).
2. Track split (Q25): decided 2026-12-03 per [implementation-plan-ar.md](implementation-plan-ar.md) — Abdullah user management + client page, Sultan stock pages, Mohammed MCP server + AI Query Service. Updated 2026-12-05 (agreed by Abdullah and Mohammed): the public client page moves to Mohammed; Abdullah keeps login and user management.
3. Git workflow (Q26): decided 2026-12-03 — `main` holds code only; `Communication` holds `CLAUDE.md`, `docs/` and discussions; old branches deleted; work branches start from `main` and merge only by Pull Request approved by the other two members. Setup: [meetings/2026-12-03-ar.md](meetings/2026-12-03-ar.md).
4. Q19–Q24 are decided when their task starts; see [decisions/team-questionnaire-ar.md](decisions/team-questionnaire-ar.md). Q23 decided 2026-12-09 (Mohammed, client page owner): search box, because each question is answered on its own.

## Notes
- Full official text (intro + tasks 0–8) saved in [requirements/assignment.md](requirements/assignment.md).
- Task 5.3 adds a third stock-access option (controlled internal API); D4 now has three options.
- Requirements checklist still covers intro + Task 0 only; extend it with Tasks 1–8 self-validation items.
- Run everything (2026-12-08): `docker compose up -d --build`; run `backoffice/init_db.py` once on a new machine (Backoffice in Compose on `feature/auth-core`, not merged yet; it needs `SECRET_KEY` in `.env`). Code changes in `product_mcp_server` or `ai_service` need `--build`; `client_web/` changes appear without rebuilding.
- Reminder (2026-12-03): `.env` values are shared privately (no `.env.example` in the repo). When writing the README (Task 7.3), list every required environment variable name without values (currently `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`, `ADMIN_PASSWORD`, `USER_1_PASSWORD`, `GEMINI_API_KEY`, `MCP_DB_PASSWORD`; optional with defaults: `PRODUCT_API_URL`, `MCP_SERVER_URL`, `GEMINI_MODEL` (default `gemini-3.8-flash`), `DB_HOST` (default `localhost`), `DB_PORT` (default `5433`)).

## Next step
**Read first:** [meetings/2026-12-03-ar.md](meetings/2026-12-03-ar.md) — new repository layout (`main` = code, `Communication` = docs), two-folder setup, and the `main` rule (Pull Request approved by the other two members).

Foundation status (MVP steps 1–2):
1. **Docker base:** done — PostgreSQL + Product API (DD16) with health checks. Still open: read-only MCP database account. (`.env.example` dropped: values shared privately.)
2. **Data foundation (Task 1):** SQLAlchemy models (one file per table) and idempotent `init_db.py` done, waiting for review in the first Pull Request to `main`. Still open: schema documentation, stock validation with row lock (Stock track).
2b. **Backoffice skeleton (F3):** done by Abdullah on `feature/auth-core` (not merged yet): `create_app()` + `/health`, `auth` and `admin` blueprints, `base.html`, Dockerfile + `backoffice` service in Compose (`127.0.0.1:8000`, health check), `db.py` reads `DB_HOST`/`DB_PORT`. Merge note: Mohammed's branch also adds services to `docker-compose.yml`, so expect a small conflict there.
3. **Contracts:** Backoffice side written (2026-12-08) in [auth.md](auth.md) section 7 and sent to Sultan: `g.current_user`, `@login_required`, `@role_required("user"|"admin")`, templates extend `base.html`, every POST form carries `csrf_token`.
4. Team read-through of architecture.md and mvp.md (T0-7) → mark Task 0 Verified.

<<<<<<< Updated upstream
Mohammed track (`feature/mcp-server`, not merged yet): M1–M8, M10 and the client page (A6–A8) done and tested; M9 partly (tool-call logging, Gemini 503 message); automated tests for the shopping-list logic. Before merge: remove the MCP port from `docker-compose.yml` or record an exception to DD5; inform the team that `init_db.py` creates `mcp_reader` and needs `MCP_DB_PASSWORD` in `.env`; open the Pull Request. Optional: M9 extras (quota 429 message, tool result in the log, MCP logs the original error), example questions on the client page.
=======
Mohammed track (`feature/mcp-server`, not merged yet): M1, M2, M3, M4, M5, M7 done and tested; M9 partly (tool-call logging). To do: inform the team that `init_db.py` now creates `mcp_reader` and needs `MCP_DB_PASSWORD` in `.env`. Before delivery: remove the MCP port from `docker-compose.yml` (DD5). Next: M8 instructions (answer only from tool data, copy descriptions as-is, out-of-scope reply, plain text or Markdown), M9 clearer errors (Gemini busy vs data unavailable; MCP logs the original error), client page (Q23 chat or search box), M6 and M10 docs.

Abdullah track (`feature/auth-core`, not merged yet): F3, F5 and A1–A5 done (login, session, `current_user`, guards, CSRF, admin user management, Docker service, 18 pytest tests, [auth.md](auth.md)). Extras 5–8 also on this branch (see [extra-plans.md](extra-plans.md)); the team should confirm them before merge. Next: frontend plan (`frontend-plan-ar.md`), then review and merge with the team.
>>>>>>> Stashed changes
