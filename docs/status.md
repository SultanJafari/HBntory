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
- Q10: confirm Docker Desktop and Python are installed for all three members (Mohammed: done — Git, Docker, Python 3.14).
- Q18 password hashing: Argon2id proposed, team confirmation pending (DD14).
- None other. Product API reviewed: see [external-product-api.md](external-product-api.md).

## Open decisions
1. Backoffice: REST + HTML/CSS/JS **or** Server-Side Rendering — recommendation: SSR. Abdullah understands both options; team discussion postponed to the next meeting. See [decisions/communication.md](decisions/communication.md).
2. Client Web Interface: REST **or** WebSockets.
3. How the AI Query Service invokes MCP tools.
4. Stock access for the AI: extend our MCP server **or** third-party database MCP (e.g. MCP Toolbox for Databases).
5. All remaining decisions from Tasks 1–8 are listed in [decisions/team-questionnaire-ar.md](decisions/team-questionnaire-ar.md) (26 questions).

## Notes
- Full official text (intro + tasks 0–8) saved in [requirements/assignment.md](requirements/assignment.md).
- Task 5.3 adds a third stock-access option (controlled internal API); D4 now has three options.
- Requirements checklist still covers intro + Task 0 only; extend it with Tasks 1–8 self-validation items.

## Next step — foundation session (team together, mob programming)
Follow [mvp.md](mvp.md) steps 1–2 and [plan.md](plan.md) Step 1.
1. **Walking skeleton:** `docker-compose.yml` with Product API + PostgreSQL + minimal Backoffice (Flask), AI Query Service (FastAPI) and Product MCP Server, each with a health check; `.env.example` with placeholders.
2. **Decide DD14 (password hashing) first** — the seed script must hash the admin password.
3. **Data foundation (Task 1):** schema doc, SQLAlchemy models (`users`, `branches`, `stock`), idempotent seed script, stock validation with row lock (DD7–DD12).
4. **Write the contracts** (`current_user`, role decorators, Product API client, MCP tool names, AI endpoint shape) so the three tracks can start in parallel.
5. Team read-through of architecture.md and mvp.md (T0-7) → mark Task 0 Verified.
