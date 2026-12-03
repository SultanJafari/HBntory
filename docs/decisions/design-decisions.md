# Design decision record

Decisions that the architecture depends on but that are not one of the Task 0 communication decisions (those are in [communication.md](communication.md)).
Format per decision: selected option, main benefit, main limitation, reason.

## DD1 — Shopping-list availability is computed by code

**Status:** Decided by the team on 2026-12-01.
**Selected option:** A deterministic stock tool in the Product MCP Server checks a list of (product, quantity) against stock in every branch and returns which branches can satisfy it fully or partially, with shortages. The AI only phrases the result.
**Main benefit:** Exact, testable results; the AI never does the arithmetic.
**Main limitation:** One more tool to write and test.
**Reason:** Task 5.3 requires knowing "whether a shopping list can be satisfied by one or more branches", and Task 5.4 forbids inventing stock quantities or branch availability. Language models can make arithmetic and comparison mistakes, so the calculation belongs in code.

## DD2 — One AI agent

**Status:** Decided by the team on 2026-12-01.
**Selected option:** A single agent in the AI Query Service with access to all Product MCP Server tools (product and read-only stock tools).
**Main benefit:** Simple to build, debug and explain; one place to observe tool calls (Task 5.2).
**Main limitation:** If the system grew to many more tools or question types, one agent's instructions could become crowded and a split might be needed.
**Reason:** The assignment allows "one or more AI agents". Questions are independent and the four required question types (Task 5.1) need only a small set of tools, so one agent meets the requirement without extra coordination logic.

## DD3 — PostgreSQL as the relational database

**Status:** Decided by the team on 2026-12-01.
**Selected option:** PostgreSQL, running in its own Docker container, accessed through SQLAlchemy.
**Main benefit:** Several services connect over the network (Backoffice with read-write access, Product MCP Server with a read-only account), and it handles concurrent stock updates safely.
**Main limitation:** One more container to run and configure (connection settings, credentials in environment variables).
**Reason:** DD-level consequences of earlier decisions: the MCP server is a separate service (D3) and must read stock with least privilege (D4). SQLite is a single file without user accounts or per-account permissions, so it cannot enforce a read-only account for the MCP server and is awkward to share between containers.

## DD4 — Cloud LLM: Google Gemini API (trial)

**Status:** Decided by the team on 2026-12-01 — **trial**: confirm it works with our MCP tools before relying on it.
**Selected option:** Google Gemini API as the language model of the AI Query Service's agent.
**Main benefit:** Cloud model with function (tool) calling, which the agent needs to call MCP tools; a free tier exists for experimentation.
**Main limitation:** Requires an API key and internet access; free-tier quotas are limited and Google changes them over time (see the official rate-limits page). One visitor question can need several model calls (one per tool-call round), so quotas are consumed faster than the number of questions suggests.
**Reason:** The team prefers a reliable cloud model for grounded, tool-based answers over a weaker local model.
**Update 2026-12-02:** Gemini confirmed as the provider; no other provider is planned.
**Rules:** The key lives only in `.env` (ignored by Git) and is read from an environment variable; never in code, docs or commits. Check the current quota for the chosen model in Google AI Studio before testing.
**Key owner:** Mohammed creates and manages the key; each member gets their own copy in a local `.env` through a private channel, never committed.
**Reference:** https://ai.google.dev/gemini-api/docs/rate-limits

## DD5 — Python web frameworks: Flask for the Backoffice, FastAPI for the AI Query Service

**Status:** Decided by the team on 2026-12-01.
**Selected option:** Python for all services (SQLAlchemy is mandatory). **Flask** for the Backoffice; **FastAPI** for the AI Query Service.
**Main benefit:** Each service uses the tool that fits its job: Flask has built-in templating (Jinja2) and mature extensions for session login and CSRF protection, matching the SSR Backoffice (D1); FastAPI is built for JSON APIs and asynchronous I/O, matching a REST endpoint (D2) that waits on the MCP server over HTTP (D3) and on the Gemini API (DD4).
**Main limitation:** The team learns two frameworks instead of one.
**Reason:** The two services are independent by requirement, so using different frameworks adds no integration cost; the frameworks share the same basic ideas (routes, requests, responses), so learning the second is incremental.
**Not chosen:** Django — it has its own ORM, while the assignment requires SQLAlchemy.

## DD6 — Run all services with Docker Compose

**Status:** Decided by the team on 2026-12-01.
**Selected option:** One `docker-compose.yml` at the repository root starts the Product API, PostgreSQL, Backoffice, Product MCP Server and AI Query Service (which also serves the Client Web Interface, DD15) on one internal Docker network.
**Main benefit:** One command (`docker compose up`) runs the whole system the same way on every member's machine and on the mentor's machine (Task 7.3: "sufficient for a mentor to run and evaluate your project"); services reach each other by name on the internal network.
**Main limitation:** Every member needs Docker installed and must learn its basics; debugging inside containers is less direct than running a script locally.
**Reason:** The Product API is already delivered as a Docker container, the suggested project structure includes `docker-compose.yml`, and several decisions (D3 MCP as separate service, DD3 PostgreSQL in its own container) assume separate containers on one network.
**Exposure rule:** Only the Backoffice and the AI Query Service (with the client page, DD15) are published to the host, plus the Product API during development; the MCP server and the database stay on the internal network (least privilege). Updated 2026-12-02 to match DD15 and architecture.md.

## DD7 — Stock references products by SKU

**Status:** Decided by the team on 2026-12-01.
**Selected option:** The `stock` table stores the Product API `sku` (e.g. `HB-LAP-1001`) as the external product identifier.
**Main benefit:** Human-readable in the database, logs and tests (the category code is visible), which makes debugging and manual validation easier; the Product API detail endpoint accepts SKUs directly (`/api/v1/products/{id_or_sku}`).
**Main limitation:** A text key is longer than an integer; if the supplier ever changed a SKU, stock rows would need updating (the API contract does not promise SKU stability).
**Reason:** Only the identifier may be stored locally (Introduction, Product Data). In the provided data all 40 SKUs are unique and at most 11 characters.
**Evidence:** 2026-12-02, Mohammed: ran the Product API locally and listed all products with `include_discontinued=true` — 40 products, 40 unique SKUs, 40 unique ids, no duplicate SKUs.

## DD8 — One `users` table with a role and a conditional branch

**Status:** Decided by the team on 2026-12-01.
**Selected option:** A single `users` table with `role` (`admin` or `user`) and a nullable `branch_id`. A database CHECK constraint enforces: `role = 'user'` ⇒ `branch_id IS NOT NULL`; `role = 'admin'` ⇒ `branch_id IS NULL`.
**Main benefit:** One login path for everyone, and the rule "a common user belongs to exactly one branch; the admin has no branch" is enforced by the database itself, not only by application code (defence in depth).
**Main limitation:** `branch_id` is nullable, so every query that relies on a user's branch must also check the role; the constraint adds a rule we must test.
**Reason:** Task 1.1 requires that a common user belongs to exactly one branch and that the admin is not assigned stock-management responsibilities. Two separate tables would complicate authentication (two lookups) without serving a requirement.

## DD9 — Only three tables: `users`, `branches`, `stock`

**Status:** Decided by the team on 2026-12-01.
**Selected option:** No tables beyond `users`, `branches` and `stock`.
**Main benefit:** Smallest schema that satisfies every requirement; less code to write, test and explain.
**Main limitation:** No history of stock operations (who added or removed what and when).
**Reason:** Task 1.1: "Do not add tables only because they seem realistic." No requirement asks for a movement history; it is kept as optional idea #3 in [extra-plans.md](../extra-plans.md).

## DD10 — Database initialization with an idempotent seed script

**Status:** Decided by the team on 2026-12-01.
**Selected option:** One Python seed script creates the tables (from the SQLAlchemy models) and inserts the admin user, at least two branches and sample stock. Running it twice does not duplicate data (idempotent). The admin password is read from the `ADMIN_PASSWORD` environment variable (`.env`, never committed) and stored only as a hash.
**Main benefit:** Simple, one command, easy for the mentor to run (Task 7.3 "How to initialize the database").
**Main limitation:** No migration history: if the schema changes, the development database is dropped and recreated (acceptable because all data is test data).
**Reason:** Task 1.3 accepts an "initialization script or migration strategy" and forbids hardcoded plain-text passwords. A migration tool (e.g. Alembic) would add a tool to learn without serving a requirement at this project size.

## DD11 — Stock validation in two layers with a database row lock

**Status:** Decided by the team on 2026-12-01 (proposed by Mohammed).
**Selected option:**
1. **Application layer (Backoffice, Flask):** quantity is a positive integer; the branch is the user's own branch and exists; the SKU exists in the Product API (when adding). Clear messages for the user.
2. **Database layer (PostgreSQL):** `CHECK (quantity >= 0)` on `stock`, and every add/remove runs in a transaction that locks the stock row (`SELECT ... FOR UPDATE`), re-checks availability, then updates.
**Main benefit:** Clear user feedback and a guarantee that stock never becomes negative, even when two users remove stock at the same moment (race condition).
**Main limitation:** Rules exist in two places, and concurrent operations on the same stock row wait for each other briefly.
**Reason:** Task 1.4 lets us choose the placement but requires an explanation; the mandatory rule "Stock quantity must never become negative" must hold for concurrent requests, not only sequential ones. An in-process Python lock is not enough because several Backoffice workers may run; the database is the shared point of truth.

## DD12 — Behaviour when the Product API is unavailable

**Status:** Decided by the team on 2026-12-01 (proposed by Mohammed and Claude).
**Selected option:** Differentiate by operation.
- **Add stock:** rejected with a clear message ("the product cannot be verified right now"), because the SKU's existence cannot be checked.
- **Remove stock:** allowed — it only touches our database, and the SKU was verified when it was first added.
- **View / list stock:** allowed — show SKU and quantity from our database, with product details marked "temporarily unavailable".
**Main benefit:** Branch work continues during a Product API outage without ever accepting an unverified product.
**Main limitation:** No new products can be added to a branch until the Product API is back; product names are missing from pages during the outage.
**Reason:** Task 1.4 requires product identifiers to exist in the Product API "when applicable"; the Product API contract asks integrations to handle unavailability (`force_error=true` → 503) and slow responses. SKUs (DD7) stay readable even without names.

## DD13 — Session-based authentication for the Backoffice

**Status:** Decided by the team on 2026-12-01 (proposed by Mohammed and Claude).
**Selected option:** Server-side session identified by a signed session cookie (Flask). On every request the server loads the user and checks that the account is active (not soft-deleted) before serving the page.
**Main benefit:** Fits SSR (D1): the browser sends the cookie automatically; checking the user on every request means a soft-deleted user loses access immediately.
**Main limitation:** Cookie-based sessions require CSRF protection on every form; the session secret key must be kept in `.env`.
**Reason:** Task 2.1 allows session or token authentication and requires a justification. Tokens (e.g. JWT) suit separate API clients but are hard to revoke before expiry, while the assignment requires that soft-deleted users cannot access the system.

## DD15 — The AI Query Service serves the Client Web Interface page

**Status:** Decided by the team on 2026-12-02.
**Selected option:** The static page (HTML/CSS/JS, source in `client_web/`) is served by the AI Query Service (FastAPI) from the same address as the question endpoint.
**Main benefit:** One container fewer and same origin for page and API, so no CORS configuration is needed.
**Main limitation:** The public page and the AI endpoint share one container; a separate static server (e.g. nginx) would separate them further.
**Reason:** The assignment requires the AI Query Service to be independent from the Backoffice and describes it as "the backend that serves the Client Web Interface"; it sets no rule on how the static page is delivered. Keeping the page in its own `client_web/` folder keeps the separation clear in the repository.

## DD14 — Password hashing with Argon2id

**Status:** Decided by the team on 2026-12-02 (proposed by Mohammed and Claude).
**Selected option:** Argon2id through the `argon2-cffi` library, with parameters at or above the current OWASP minimum (19 MiB memory, 2 iterations, parallelism 1).
**Main benefit:** Memory-hard, so guessing passwords with GPUs is expensive; a random salt is generated per password and stored with the hash and parameters in one string, so verification needs only that string.
**Main limitation:** One extra dependency; hashing is deliberately slow and memory-heavy, so it is used only at login, at password changes and in the seed script.
**Reason:** Task 2.2 requires a mechanism designed for password storage and names Argon2 as an example; OWASP lists Argon2id first. A general-purpose hash such as plain SHA256 is fast and unsalted, so leaked hashes could be cracked quickly with GPUs or precomputed tables.
**Reference:** https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html

## DD16 — Product API built from the official repository by Docker Compose

**Status:** Decided by the team on 2026-12-02.
**Selected option:** `docker-compose.yml` builds the `external-products-api` service directly from the official GitHub repository, pinned to the reviewed commit `08497b1` (`https://github.com/hbtn-edu/hbntory-products-api.git#08497b1263a39aaddaf43a405722cbe93fc25b78`). No Product API code is copied into our repository.
**Main benefit:** One command runs everything for members and the mentor; the provided service stays exactly as published, and the pin guarantees everyone builds the same version.
**Main limitation:** The first build needs internet access to GitHub; a new official version is picked up only when we change the pinned commit on purpose.
**Reason:** The assignment provides the Product API "as a Docker container" from its repository. Copying it would duplicate code we must not change, and a manual clone beside our repository would add a setup step for every member and the mentor.

## DD17 — Product MCP Server built with FastMCP 4

**Status:** Decided 2026-12-03 by Mohammed (owner of the MCP server and AI Query Service track).
**Message from Mohammed to the team (verbatim):** «محمد غير اللغه عشان مصادر fastmcp اكثر ف يقدر يتعلم عليها بالمقاطع»
**Selected option:** The Product MCP Server uses the standalone **FastMCP 4** framework (`fastmcp`, pinned to an exact version, `fastmcp==4.2.6`, the latest release on 2026-12-03) instead of the official SDK's `MCPServer` class directly. Transport is unchanged: Streamable HTTP on `/mcp` (D3).
**Main benefit:** Far more tutorials, videos and examples are available for FastMCP, which makes learning faster for the track owner. FastMCP 4 is a stable release built on the official MCP Python SDK v2, so it speaks the current protocol (2026-07-28) and still negotiates with older clients.
**Main limitation:** One more dependency on top of the official SDK; FastMCP follows the newest protocol quickly, so the version must be pinned exactly; many online tutorials target FastMCP 2.x/3.x, so code must be checked against the FastMCP 4 documentation.
**Effect on other tracks:** None. Only the AI Query Service (same owner) talks to the MCP server; the Backoffice (Abdullah, Sultan) and the client page (Abdullah) do not use MCP. The MCP tools and the `POST /api/ask` contract are unchanged.
**Verified (2026-12-03, primary sources):** `pip index versions fastmcp` on a member machine shows 4.2.6 as the latest release (an earlier read of the PyPI page showed an outdated 4.1.6; check versions with `pip index versions <package>` rather than a cached web page). The 4.2.x release notes list no change that affects plain tools over HTTP; FastMCP's release notes state that FastMCP 4 is stable and built on MCP SDK v2; FastMCP's release policy recommends pinning exact versions.
**References:** https://pypi.org/project/fastmcp/ — https://gofastmcp.com/docs/updates — https://gofastmcp.com/development/releases
