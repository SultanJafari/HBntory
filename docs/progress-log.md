# Progress log

Newest first. Format: `YYYY-MM-DD — Member — what was done (evidence/link)`.

- 2026-12-05 — Abdullah — Backoffice skeleton (F3, first part) on `feature/auth-core`: `create_app()` with `/health`; `auth` blueprint with `/login` (GET shows the form, POST reads username/password, no DB check yet); `templates/base.html` + `templates/auth/login.html`; `flask` added to `requirements.txt`. Tested manually (`/health` ok, `/login` form, POST returns the username). Pull Request to `main` for review (merge later, after team approval). Found P3 (Windows blocks `flask.exe`). With Claude.
- 2026-12-03 — Abdullah — Started the accounts track on `feature/auth-core`: added `hash_password` / `verify_password` (Argon2id) in `backoffice/services/security.py` (first part of F5); tested manually (correct password → True, wrong → False). Took F3 (Flask skeleton) after Sultan agreed. With Claude.
- 2026-12-03 — Mohammed — Switched the Product MCP Server to FastMCP 4 (DD17); message to the team: «محمد غير اللغه عشان مصادر fastmcp اكثر ف يقدر يتعلم عليها بالمقاطع». No effect on other tracks. Updated architecture.md, implementation-plan-ar.md (M2) and mohammed-proposals.md. With Claude.
- 2026-12-03 — Mohammed — Foundation merged into `main` (PR #1); old branches deleted; restored Abdullah's `implementation-plan-ar.md` (commit 2ab8e93) into `Communication`; team follows it: track split aligned in plan.md, status.md and the 2026-12-03 note. With Claude.
- 2026-12-03 — Mohammed — Repository restructured (team decision): `Communication` branch holds `CLAUDE.md` + `docs/`; `main` holds code only; work branches start from `main`. `CLAUDE.md` updated with the two-folder setup. With Claude.
- 2026-12-03 — Mohammed — Swapped tracks with Sultan (Mohammed: AI side — MCP server, AI Query Service, client page; Sultan: Stock). Wrote SQLAlchemy models (one file per table, timestamps on users and stock) and the table-creation script; tables created in local PostgreSQL. Team decided to share `.env` values privately (no `.env.example`). With Claude.
- 2026-12-02 — Team (Abdullah, Sultan, Mohammed) — Decided DD15 (AI Query Service serves the client page). Claude drafted `docs/architecture.md` (with Mermaid service diagram) and `docs/mvp.md` from the recorded decisions; team review pending.
- 2026-12-02 — Mohammed — Installed Python 3.14 (Git and Docker already installed); ran the Product API locally (`/health` ok: 40 products, 5 suppliers); verified with `include_discontinued=true` that all 40 SKUs and all 40 ids are unique (evidence for DD7). Gemini confirmed as the AI provider (DD4). With Claude.
- 2026-12-01 — Team — Decided Q17: session-based authentication (DD13). Q18 hashing still pending (Argon2id proposed).
- 2026-12-01 — Team — Decided questionnaire Part B (DD7–DD12: SKU, one users table with role constraint, three tables only, idempotent seed script, two-layer validation with row lock, Product API outage behaviour). Recorded by Abdullah with Claude.
- 2026-12-01 — Abdullah — Merged Mohammed's branch changes (options for D2–D4, `mohammed-proposals.md`) with the team decisions, with Claude.
- 2026-12-01 — Abdullah — Proposed the implementation split with Claude (shared foundation + three tracks: Abdullah accounts/security, Mohammed stock, Sultan AI side). Pending team confirmation. See `docs/plan.md`.
- 2026-12-01 — Team (Abdullah, Sultan, Mohammed) — Meeting: decided Part A (D1 SSR, D2 REST, D3 Streamable HTTP, D4 extend own MCP read-only, DD1–DD6). Abdullah recorded the decisions with Claude. Mohammed owns the Gemini API key.
- 2026-12-01 — Abdullah — Team agreed to focus on Tasks 0 and 1 and aim to finish early. Created `docs/plan.md` (role rotation proposal) and `docs/extra-plans.md` with Claude.
- 2026-12-01 — Abdullah — Reviewed Part A of the questionnaire (Q1–Q10) with Claude and recorded his proposed positions for the team meeting (Q9 framework postponed).
- 2026-12-01 — Mohammed — Reviewed all 26 questionnaire questions with Claude; recorded personal proposals (15 chosen, 1 tentative, 10 left for team discussion) in `docs/decisions/mohammed-proposals.md`.
- 2026-12-01 — Mohammed — Documented options, benefits and trade-offs for D2 (client REST/WebSockets), D3 (MCP transport) and D4 (stock access, now three options per Task 5.3) in `docs/decisions/communication.md`, with Claude. Team decision still pending.
- 2026-11-30 — Abdullah — Shared the full official tasks 1–8; saved verbatim in `docs/requirements/assignment.md`; questionnaire expanded to all decisions in tasks 0–8.
- 2026-11-30 — Abdullah — Prepared the team decision questionnaire (`docs/decisions/team-questionnaire-ar.md`) with Claude.
- 2026-11-30 — Abdullah — Studied D1 (SSR vs REST + JS) and its trade-offs; documented options in `docs/decisions/communication.md`; team decision postponed to next meeting. Started `docs/learning/glossary.md`.
- 2026-11-30 — Abdullah — Found the Product API repo link; Claude reviewed it and wrote `docs/external-product-api.md`.
- 2026-11-30 — Abdullah — Installed Git, cloned the repository, created the documentation skeleton (`CLAUDE.md`, `docs/`) and the requirements checklist with Claude.
