# Work plan (proposal — to be confirmed by the team)

## Team goal
Current focus: **Task 0** then **Task 1**. The team wants to finish early to leave room for problems.
No fixed dates are recorded here; milestones are ordered by dependency.

## Learning rule
Every member works on **database, backend and frontend** at least once, and can explain all three.
Roles rotate per deliverable: **Driver** (implements/drafts) → **Reviewer** (checks reasoning and correctness) → **Validator/Explainer** (verifies against the assignment and explains it to the others).

## Milestone M0 — Task 0: Architecture and Planning (no code)
| Deliverable | Area | Driver | Reviewer | Validator | Status |
|---|---|---|---|---|---|
| Team decisions — Part A | all | Whole team | — | — | Done (2026-12-01) |
| Team decisions — Part E (roles, Git workflow) | all | Whole team | — | — | Decided 2026-12-03 — `main` = code only, `Communication` = documentation; code reaches `main` only by Pull Request approved by the other two members; track split per [implementation-plan-ar.md](implementation-plan-ar.md) |
| Communication decision record | backend/frontend | Abdullah | Sultan | Mohammed | Implemented, unverified (awaiting review) |
| Architecture document + service diagram | all | Sultan | Mohammed | Abdullah | Implemented, unverified — draft v1, team review pending |
| MVP definition | all | Mohammed | Abdullah | Sultan | Implemented, unverified — draft v1, team review pending |

## Milestone M1 — Task 1: Database Design and Backoffice Foundation
Prerequisites decided: Part B (DD7–DD12) and framework (DD5). Remaining before coding: Task 0 deliverables.
| Deliverable | Area | Driver | Reviewer | Validator | Status |
|---|---|---|---|---|---|
| Schema documentation | database | Abdullah | Sultan | Mohammed | Not started |
| SQLAlchemy models | database + backend | Sultan | Mohammed | Abdullah | Not started |
| Initialization script (admin, 2+ branches, sample stock) | database + backend | Mohammed | Abdullah | Sultan | Not started |
| Stock validation rules + explanation | backend | Abdullah | Mohammed | Sultan | Not started |

## Implementation split (Tasks 1–7) — proposal, to be confirmed by the team

### Step 1 — Shared foundation, built together (Task 1)
Mob programming: one screen, one person types, the others guide; switch typist regularly.
- Docker Compose with Product API and PostgreSQL running.
- Schema, SQLAlchemy models, initialization script.
- **Contracts** agreed and written down so nobody waits later: `current_user` (with `role`, `branch_id`), `@login_required`, `@role_required(...)`, Product API client functions, MCP tool names and inputs/outputs, AI endpoint request/response shape.

### Step 2 — Three parallel tracks
| Track | Owner | Database | Backend | Frontend |
|---|---|---|---|---|
| 1. Accounts & security + public page: login, password hashing, sessions, role checks; admin user management; Client Web Interface (Tasks 2, 3.2, 6) | Abdullah | `users` table, password hash, soft delete | Authentication, authorization decorators, admin logic (Flask) | Login page, admin pages, question page |
| 2. Stock: add / remove / consult / list, validation, no negative stock, product selection from Product API (Tasks 1.4, 3.1, 3.3) | Sultan | `stock` table, safe atomic updates | Validation rules, Product API client (Flask) | Stock pages |
| 3. AI side: Product MCP Server (product, stock, shopping-list tools), AI Query Service with Gemini (Tasks 4, 5) | Mohammed | Read-only stock queries | MCP tools, agent, `POST /api/ask` (FastAPI) | — |

Dependency notes:
- Track 1 delivers the role checks early; Track 2 uses the agreed contract until then.
- Track 3 depends only on the Product API (already available) and the schema from Step 1.
- Track split confirmed 2026-12-03, following [implementation-plan-ar.md](implementation-plan-ar.md): Abdullah — user management + client page; Sultan — stock pages; Mohammed — MCP server + AI Query Service.
- Mohammed owns the Gemini API key (local `.env`, never committed); share it privately with anyone who needs to run the AI side.
- Abdullah builds the client page against a stub of `POST /api/ask` until Mohammed's AI Query Service is ready (the page is served by the AI Query Service, DD15).

### Step 3 — Rules that keep shared understanding
1. Every Pull Request is reviewed by a member from another track.
2. After each task, a walkthrough: each owner explains their track to the others (Task 8: every member presents and answers technical questions).
3. Integrate as soon as a piece works; do not wait for the end (Task 7.1).

### Step 4 — Integration and testing together (Task 7)

## Frontend rotation (later tasks)
Covered by the tracks above: every owner builds the pages of their own feature.

See also: [extra-plans.md](extra-plans.md) for optional ideas outside the MVP.
