# Project status

**Current task:** 1. Database Design and Backoffice Foundation — Starting (MVP steps 1–2)
**Previous task:** 0. Architecture and Planning — all four deliverables drafted (Implemented, unverified; team read-through pending)
**Last updated:** 2026-12-02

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
2. Track split (Q25, [plan.md](plan.md)): postponed until the foundation is done.
3. Git workflow (Q26): decided 2026-12-02 that nobody pushes or merges into `main` without a team discussion; tracks branch from `feature/task1-foundation`. Other details (approvals, merge method) postponed until the first merge.
4. Q19–Q24 are decided when their task starts; see [decisions/team-questionnaire-ar.md](decisions/team-questionnaire-ar.md).

## Notes
- Full official text (intro + tasks 0–8) saved in [requirements/assignment.md](requirements/assignment.md).
- Task 5.3 adds a third stock-access option (controlled internal API); D4 now has three options.
- Requirements checklist still covers intro + Task 0 only; extend it with Tasks 1–8 self-validation items.
- Reminder (2026-12-03): `.env` values are shared privately (no `.env.example` in the repo). When writing the README (Task 7.3), list every required environment variable name without values (currently `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB`).

## Next step — foundation session (team together, mob programming)
Follow [mvp.md](mvp.md) steps 1–2 and [plan.md](plan.md) Step 1.
1. **Docker base (Mohammed):** `docker-compose.yml` with Product API + PostgreSQL (health checks, read-only MCP database account), `.env.example` with placeholders for all services, `.gitattributes` (LF). Each track adds its own service later, with a `/health` check, as soon as it runs (see open decision 1 for the Backoffice).
2. ~~Decide DD14 (password hashing)~~ — done 2026-12-02: Argon2id; the seed script hashes the admin password with it.
3. **Data foundation (Task 1):** schema doc, SQLAlchemy models (`users`, `branches`, `stock`), idempotent seed script, stock validation with row lock (DD7–DD12).
4. **Write the contracts** (`current_user`, role decorators, Product API client, MCP tool names, AI endpoint shape) so the three tracks can start in parallel.
5. Team read-through of architecture.md and mvp.md (T0-7) → mark Task 0 Verified.
