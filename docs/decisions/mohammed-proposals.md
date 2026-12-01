# Mohammed's proposals for the team decision questionnaire

**Author:** Mohammed Alzouman (with Claude) — **Date:** 2026-12-01
**Status:** Personal proposals for discussion. These are NOT team decisions yet.
Final decisions are recorded in [team-questionnaire-ar.md](team-questionnaire-ar.md) and [communication.md](communication.md) at the team meeting.
Question numbers (Q1–Q26) match the questionnaire.

Legend: ✅ proposed choice — 🟡 tentative, waiting for input — ⏸️ left for team discussion (Claude's recommendation shown)

## Part A — Needed for the Task 0 architecture document
| # | Question | Proposal | Main reason |
|---|---|---|---|
| Q1 | Backoffice: SSR or REST + HTML/CSS/JS | ✅ SSR (Flask + Jinja) | Internal tool with forms and tables; one application, less JavaScript, authorization in one request path; fits a 3-person team building 6 components. Still valid if React is not allowed. |
| Q2 | Client ↔ AI Query Service: REST or WebSockets | ⏸️ Team (recommendation: REST) | Each question is independent; most waiting time is tool calls, not text generation; streaming can be an optional feature later. |
| Q3 | AI Query Service ↔ MCP: stdio or Streamable HTTP | ⏸️ Team (recommendation: Streamable HTTP) | MCP server stays an independent component, can be tested manually on its own (Task 4.3) and built in parallel. |
| Q4 | Stock access for the AI | ✅ Option A: extend our own MCP server | All AI tools in one place with the same error handling; read-only DB account and predefined queries only. |
| Q5 | Who computes "can a shopping list be satisfied" | ✅ A tool computes it in code | Exact and testable; the model only phrases the answer, so it cannot invent quantities (Task 5.4). |
| Q6 | Number of agents | ✅ One agent with all tools | About 5–6 tools and independent questions; multiple agents add cost and complexity without a clear need. |
| Q7 | Database | ✅ PostgreSQL in Docker | Several services (Backoffice, MCP server) access it; supports a real read-only user for the AI side. |
| Q8 | AI provider | 🟡 Gemini free tier, pending mentors | Free for development. First ask the mentors whether Holberton provides a key/provider. Key goes in `.env`, never committed. |
| Q9 | Framework | ✅ Flask for both Backoffice and AI Query Service | One framework for the whole team to learn. MCP server uses the official MCP Python SDK. |
| Q10 | How to run the system | ✅ Docker Compose for all services | Product API already requires Docker; one command for the mentor (Task 7.3). Services may run locally during development. |

## Part B — Before Task 1 (database)
| # | Question | Proposal | Main reason |
|---|---|---|---|
| Q11 | Store product `id` or `sku` | ⏸️ Team (recommendation: `sku`) | Readable in logs and AI answers. Stock tools should accept either and resolve to the stored identifier in code. Verify uniqueness in the sample data: the official contract does not state it. |
| Q12 | Representing the admin | ✅ One `users` table with `role` + DB CHECK constraint | Admin has no branch; a common user must have exactly one; enforced by the database itself. |
| Q13 | Extra tables beyond users/branches/stock | ✅ No, three tables only | Task 1.1: "Do not add tables only because they seem realistic." A stock-movement log can be an optional feature. |
| Q14 | Initial data | ✅ Idempotent seed script | Simple; safe to run repeatedly; admin password read from an environment variable and hashed. Alembic mentioned as a future improvement. |
| Q15 | Where to validate stock rules | ✅ Two layers + row lock (`SELECT ... FOR UPDATE`) | Code gives clear messages; DB `CHECK (quantity >= 0)` and row locking protect against concurrent removals. An in-process Python lock is not enough with several workers. |
| Q16 | Product API unavailable | ✅ Differentiate by operation | Reject adding stock (cannot verify the product); allow removal and viewing (show SKU and quantity, details marked unavailable). |

## Part C — Before Task 2 (authentication)
| # | Question | Proposal | Main reason |
|---|---|---|---|
| Q17 | Session or token | ✅ Session (cookie) | Natural fit with SSR; user status checked on every request so soft-deleted users are rejected immediately; CSRF protection required. |
| Q18 | Password hashing | ✅ Argon2id | OWASP's first recommendation; slow and memory-hard with a per-user salt. Re-check current OWASP parameters at Task 2. |

## Part D — Can wait until the related task
| # | Question | Proposal | Main reason |
|---|---|---|---|
| Q19 | How the employee identifies a product | ✅ Search box (Product API search), results show name + SKU | Scales beyond 40 products; satisfies Task 3.3. Open point: no adding stock for discontinued products. |
| Q20 | MCP tools and filters | ⏸️ Team (recommendation: `list_products` with text query only, `get_product_details`, `list_branches`, `get_stock_by_product`, `get_stock_by_branch`, `check_shopping_list`) | Covers all required question types; avoids exposing unnecessary Product API behavior (Task 4.1). |
| Q21 | Supported question types | ⏸️ Team (recommendation: the four mandatory types only) | Out-of-scope questions get a clear reply that lists what can be asked. Depends on Q20. |
| Q22 | Observing tool calls | ⏸️ Team (recommendation: structured logs) | Log tool name, input, success/failure, duration. Optional debug field only when `DEBUG=true`. |
| Q23 | Client UI: chat or search box | ⏸️ Team (recommendation: search box) | Matches independent questions; decide together with Q2. |
| Q24 | Tests | ⏸️ Team (recommendation: both) | Automated (pytest) for authorization and stock; documented manual tests for AI and UI. |

## Part E — Team workflow
| # | Question | Proposal | Main reason |
|---|---|---|---|
| Q25 | Roles | ⏸️ Team (recommendation: hybrid — an owner per component + mandatory review by another member) | Speed of specialisation while everyone understands the whole system for the presentation (Task 8). |
| Q26 | GitHub workflow | ⏸️ Team (recommendation: branch → Pull Request → mandatory review → merge; no direct pushes to `main`) | Standard practice; supports Q25. |

## Open inputs to collect
- Q8: Does Holberton provide an AI provider or API key? (Mohammed will ask the mentors.)
- Q10: Is Docker Desktop installed for all three members?
- Q11: Confirm `sku` and `id` are unique in the Product API sample data.
