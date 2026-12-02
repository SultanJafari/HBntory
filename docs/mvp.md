# HBNTORY — Minimum Viable Product

**Status:** Draft v1 (2026-12-02), written before implementation (Task 0.3).
**Rule from the assignment:** the MVP includes **all mandatory requirements** and avoids unnecessary extra features.
Requirement IDs refer to [requirements/checklist.md](requirements/checklist.md); architecture in [architecture.md](architecture.md).

## 1. The MVP = every mandatory requirement
The MVP is complete only when all of the following work together and are verified:

| Area | Mandatory scope | IDs |
|---|---|---|
| Components | Backoffice, PostgreSQL, Product API, Product MCP Server, AI Query Service, Client Web Interface — all started by Docker Compose | C-1…C-6 |
| Common user | Exactly one branch; add, remove, consult, list stock of own branch only; cannot manage users or other branches | U-1…U-6 |
| Admin | Single `admin`; list, create, modify, soft-delete users; change password and branch; cannot manage stock | A-1…A-9 |
| Data | No product details stored; stock by branch + SKU; never negative; quantities validated | D-1…D-5 |
| Security | Authentication, backend authorization, hashed passwords, explanations ready | S-1…S-4 |
| Public AI | Anonymous page, independent questions, grounded answers, clear "unavailable" answers, the four question types | Q-1…Q-8 |
| MCP | Product list and detail tools; read-only stock tools; clear error handling | M-1…M-4 |
| Delivery | README, tests of critical scenarios, presentation with live demo | Tasks 7–8 |

## 2. What we implement first (order by dependency)

| Step | Milestone | Content | Done when |
|---|---|---|---|
| 1 | **Docker base** | Docker Compose starts Product API + PostgreSQL with health checks; `.env.example` lists the settings of every service. Each track adds its own service (with a health check) as soon as it runs | `docker compose up` shows Product API and PostgreSQL healthy; each added service is healthy |
| 2 | **Data foundation** (Task 1) | Schema, SQLAlchemy models, seed script (admin, ≥2 branches, sample stock), stock validation + row lock; contracts written | Seed runs twice without duplicates; negative stock impossible |
| 3 | **Access control** (Task 2) | Login, sessions, password hashing, role checks, soft-delete rejection | Anonymous, wrong-role and deleted-user access are rejected |
| 4 | **Backoffice features** (Task 3) | Employee stock pages; admin user pages; product search from the Product API | All U-* and A-* items work through the pages |
| 5 | **Product MCP Server** (Task 4) | Product tools, then read-only stock tools and shopping-list tool | Manual tests in MCP Inspector pass, including errors |
| 6 | **AI Query Service** (Task 5) | One agent, Gemini, MCP client, tool-call logging, REST endpoint | The four question types answered from real data |
| 7 | **Client Web Interface** (Task 6) | Page with input, button, answer area, loading and error messages | Realistic questions work end to end |
| 8 | **Integration, tests, README** (Task 7) | Full flow, critical-scenario tests, README | Every Task 7 scenario passes |
| 9 | **Presentation** (Task 8) | Slides/diagram, live demo, every member presents | Rehearsed demo |

Steps 4–7 run in parallel tracks once steps 1–3 provide the contracts ([plan.md](plan.md)). We integrate as each piece works, not at the end.

## 3. Left for later (still inside the MVP — not optional)
These are mandatory but come after their dependencies; they are **not** postponed beyond the MVP:
- Product API integration in Backoffice pages (after the stock pages exist).
- Shopping-list tool (after the basic stock tools).
- Out-of-scope and "information unavailable" answers polished with real tests.
- Automated tests for authorization and stock rules, documented manual tests for AI and UI.
- README and final architecture update.

## 4. Optional — only if time allows after the MVP is verified
From [extra-plans.md](extra-plans.md):
1. Visitor-selectable themes for the client page (small CSS version first).
2. Conversation memory for follow-up questions.
3. Streaming answers.
4. Stock movement history table.

Not planned: additional admin accounts, SSL/TLS (not required), migration tool (seed script chosen, DD10).

## 5. Risks to watch
| Risk | Mitigation |
|---|---|
| Late integration | Docker base first; every service joins `docker-compose.yml` as soon as its health check works, not when its features are finished |
| Gemini free-tier quota | Check quota early; keep test questions few; key in `.env` |
| Concurrent stock updates | Row lock + DB constraint (DD11), with a test |
| Members understanding only their track | Cross-track reviews and walkthroughs after each task |
