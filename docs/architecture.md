# HBNTORY — Architecture

**Status:** Draft v1 (2026-12-02), written before implementation as required by Task 0. It will be updated with implementation details in Task 7.
**Decisions referenced:** [communication.md](decisions/communication.md) (D1–D4) and [design-decisions.md](decisions/design-decisions.md) (DD1–DD15).

## 1. Overview
HBNTORY is an inventory system for a retail company with several branches. It has two areas:
- **Backoffice** — internal staff log in; the admin manages users, branch employees manage their branch's stock.
- **Client Web Interface** — anonymous visitors ask natural-language questions about products and stock; an AI agent answers using real data.

Product information (names, prices, descriptions…) is owned by an external, read-only **Product API**. Our database stores only users, branches and stock quantities linked to product SKUs.

## 2. Service diagram

```mermaid
flowchart LR
    staff([Admin / branch employee<br/>browser])
    visitor([Anonymous visitor<br/>browser])

    subgraph compose["Docker Compose — internal network"]
        bo["Backoffice<br/>Flask · SSR"]
        ai["AI Query Service<br/>FastAPI · 1 agent<br/>+ serves client page"]
        mcp["Product MCP Server<br/>product + read-only stock tools"]
        db[("PostgreSQL<br/>users · branches · stock")]
        papi["External Product API<br/>(provided, read-only)"]
    end

    gemini[["Gemini API<br/>(cloud LLM)"]]

    staff -- "HTTP: HTML pages, forms<br/>session cookie" --> bo
    visitor -- "HTTP: page + REST POST question" --> ai
    bo -- "SQLAlchemy (read/write)" --> db
    bo -- "HTTP REST (product details)" --> papi
    ai -- "MCP over Streamable HTTP" --> mcp
    ai -- "HTTPS (model + tool calling)" --> gemini
    mcp -- "HTTP REST (products)" --> papi
    mcp -- "SQL, read-only account" --> db
```

Published to the host: Backoffice, AI Query Service (with the client page), Product API (development only).
Internal only: Product MCP Server, PostgreSQL.

## 3. Services and responsibilities

| # | Service | Technology | Responsibility | Does NOT |
|---|---|---|---|---|
| 1 | External Product API | Provided Docker container | Read-only product catalog: list, search, details by id or SKU | Store or return stock |
| 2 | PostgreSQL | Docker container | Stores `users`, `branches`, `stock` (branch, SKU, quantity) | Store product names, descriptions, prices, images or metadata |
| 3 | Backoffice | Python, Flask, Jinja2 (SSR), SQLAlchemy | Login (sessions); admin: list/create/modify/soft-delete users, change password and branch; employee: add/remove/consult/list stock of own branch; shows product details from the Product API | Let the admin manage stock; let an employee touch another branch |
| 4 | Product MCP Server | Python, official MCP SDK | Exposes tools to the agent: list products, product details (via Product API); stock by product, stock by branch, shopping-list check (read-only DB) | Modify data; expose users or credentials; accept free-form SQL |
| 5 | AI Query Service | Python, FastAPI | Receives a question (REST), runs one agent with Gemini and the MCP tools, returns a grounded answer, logs every tool call; serves the client page | Access the database directly; remember previous questions |
| 6 | Client Web Interface | HTML/CSS/JS (`client_web/`) | Text input, submit button, answer area, loading message, clear error message | Require login |

## 4. Communication

| From → To | Protocol | Purpose | Decision |
|---|---|---|---|
| Staff browser → Backoffice | HTTP, server-rendered HTML forms, session cookie | All Backoffice work | D1, DD13 |
| Visitor browser → AI Query Service | HTTP REST: `POST` question → JSON answer | One independent question per request | D2, DD15 |
| AI Query Service → Product MCP Server | MCP over Streamable HTTP (internal network) | Tool discovery and tool calls | D3 |
| AI Query Service → Gemini API | HTTPS | Language model with tool calling | DD4 |
| Product MCP Server → Product API | HTTP REST (`/api/v1/products…`) | Product data | — |
| Product MCP Server → PostgreSQL | SQL with a read-only account | Stock queries | D4, DD3 |
| Backoffice → Product API | HTTP REST | Product selection/search and details | DD12 |
| Backoffice → PostgreSQL | SQLAlchemy, read/write account | Users, branches, stock | DD3 |

The Backoffice and the AI Query Service never call each other.

## 5. Data: local vs external

| Data | Where it lives | Owner |
|---|---|---|
| Users (username, password hash, role, branch, active/deleted, timestamps) | PostgreSQL `users` | Backoffice |
| Branches | PostgreSQL `branches` | Seed script / Backoffice |
| Stock quantity per branch and product | PostgreSQL `stock` (`branch_id`, `sku`, `quantity ≥ 0`) | Backoffice (write), MCP server (read) |
| Product name, description, category, brand, supplier, price, tags… | External Product API only | Supplier (read-only) |
| Gemini API key, DB passwords, admin password, session secret | `.env` on each machine (never committed) | Team |

The only product data stored locally is the **SKU** (DD7).

## 6. How the AI obtains product and stock information

1. The visitor's page sends the question to the AI Query Service (`POST`, REST).
2. The agent sends the question and the list of available MCP tools to Gemini.
3. Gemini asks for tool calls; the AI Query Service executes them on the Product MCP Server and logs each call (tool, input, success/failure, duration).
   - Product tools → the MCP server calls the Product API.
   - Stock tools → the MCP server runs predefined read-only queries on PostgreSQL.
   - Shopping-list tool → the MCP server computes availability per branch in code (DD1).
4. Gemini writes the answer **only from tool results**. If a tool returns "not found", "unavailable" or zero stock, the answer says so explicitly.
5. The AI Query Service returns the answer as JSON; the page displays it.

Example — *"I want 3 units of X and 2 of Y; which branch should I visit?"*: the agent resolves X and Y to SKUs (product tools), calls the shopping-list tool, and phrases its result, including shortages per branch.

## 7. Key rules and their enforcement

| Rule | Where enforced |
|---|---|
| Authentication required for the Backoffice | Backoffice: every route except login requires a valid session |
| Soft-deleted users have no access | Login rejects them; every request re-checks the user is active (DD13) |
| Employee works only on own branch; admin never manages stock | Backoffice backend role checks; DB constraint on users (DD8) |
| Stock never negative; positive integer quantities; valid branch and SKU | Backoffice validation + `CHECK (quantity >= 0)` + row lock (DD11) |
| Product data only from the Product API | No product columns in the schema (DD9) |
| Public AI cannot change data or see users | MCP exposes read-only stock tools only; read-only DB account; MCP and DB not published (D4, DD6) |
| AI does not invent data | Answers built from tool results; calculations in code (DD1) |

## 8. Failure handling (summary)

| Failure | Behaviour |
|---|---|
| Product API down or slow | Backoffice: refuse adding stock, allow removal and viewing with "details unavailable" (DD12). MCP tools return a clear error the agent reports to the visitor |
| Product not found (404) | Clear "unknown product" message in the Backoffice and in AI answers |
| MCP server unreachable | AI Query Service answers that product/stock information is temporarily unavailable |
| Gemini error or quota exceeded | AI Query Service returns an error; the page shows a clear error message |
| Concurrent removals on the same stock | Row lock serialises them; the second one is rejected if stock is insufficient |

## 9. Repository structure

```text
HBntory/
  backoffice/           Flask app (SSR)
  ai_service/           FastAPI app (agent, REST endpoint, serves client page)
  product_mcp_server/   MCP server (product + stock tools)
  client_web/           Static page (HTML/CSS/JS)
  docs/                 Documentation (this file, decisions, plan)
  docker-compose.yml    Runs all services, including the Product API and PostgreSQL
  .env.example          Placeholder settings (real .env is never committed)
  README.md
```

## 10. Open points
- DD14 password hashing: Argon2id proposed, team confirmation pending (needed before Task 2).
- Exact MCP tool names, inputs and outputs: defined in Task 4 (proposal in [mohammed-proposals.md](decisions/mohammed-proposals.md), Q20).
- Supported question types and out-of-scope reply: defined in Task 5.
