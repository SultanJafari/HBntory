# Communication strategy decision record

Required by Task 0, item 2: for each decision state the selected option, its main benefit, and its main trade-off or limitation.
Selection criterion from the assignment: "choose an option that fits the project requirements and your team's capacity."

## D1 — Backoffice: REST + HTML/CSS/JS or Server-Side Rendering

**Status:** Pending team decision (recommendation: SSR).

| | Server-Side Rendering (SSR) | REST + HTML/CSS/JS |
|---|---|---|
| How it works | Server builds complete HTML pages and sends them; browser only displays them | Server exposes a JSON API; JavaScript in the browser calls it and builds the page |
| Benefits | One application; little JavaScript; authorization checked in a single request path; simple session-cookie login; no internal API contract to keep in sync | Smoother UX (no full reload); reusable API; clear front/back separation; API testable with curl/Postman |
| Trade-offs | Full page reload after each action; limited interactivity; no reusable API; forms need CSRF protection | Two parts to build and connect; much more JavaScript; token/cookie handling more complex; risk of hiding buttons in the UI while the API stays unprotected |

**Selected option:** _to be decided by the team_
**Main benefit:** _—_
**Main limitation:** _—_
**Why it fits our requirements and capacity:** _—_

## D2 — Client Web Interface: REST or WebSockets

**Status:** Pending team decision (recommendation: REST).
**Source:** Introduction (Client Communication Strategy), Task 0.2, Task 5.5, Task 6.2.
The assignment states both are valid, only one is required, and "A REST API may be simpler because each question is independent."

| | REST (HTTP request/response) | WebSockets |
|---|---|---|
| How it works | Page sends one HTTP request with the question; service replies with the full answer | Page opens a persistent connection; service can push the answer in pieces (streaming) |
| Benefits | Simplest to build and test (curl/Postman); matches "each question is independent"; no connection state; easy error handling (HTTP status codes) | Answer can appear progressively; chat-like feel; useful if the agent takes several seconds |
| Trade-offs | User waits for the whole answer (agent + tool calls + up to 3 s Product API delay); needs a clear loading indicator (Task 6.2) | Connection lifecycle to manage (open, drop, reconnect); harder to test and debug; extra code on both sides with no feature the requirements need |

**Selected option:** _to be decided by the team_
**Main benefit:** _—_
**Main limitation:** _—_
**Why it fits our requirements and capacity:** _—_

## D3 — How the AI Query Service communicates with MCP tools

**Status:** Pending team decision (recommendation: Streamable HTTP).
**Source:** Task 0.2, Task 4, Task 5.2 ("make it possible to observe or debug which tool calls are being made").
MCP defines standard transports between a client (our AI Query Service) and a server (our Product MCP Server). The two relevant ones:

| | stdio (MCP server runs as a child process of the AI service) | Streamable HTTP (MCP server runs as its own service on the network) |
|---|---|---|
| How it works | AI service starts the MCP server process and talks to it over standard input/output | MCP server listens on a port; AI service connects to it by URL (e.g. `http://product-mcp-server:<port>/mcp`) |
| Benefits | Simplest setup; no port or network configuration; no extra container | Matches the required separation of components; MCP server can be started, tested manually (Task 4.3) and restarted on its own; one container per service in Docker Compose |
| Trade-offs | MCP server is bundled inside the AI service container, so the two are coupled; harder to test the MCP server separately | More configuration (port, URL, startup order); network errors between the two services must be handled |

Related choices (not decided here): which agent library/SDK acts as the MCP client depends on the AI provider (questionnaire Q8) and framework (Q9). Tool calls should be logged in either case to satisfy Task 5.2.

**Selected option:** _to be decided by the team_
**Main benefit:** _—_
**Main limitation:** _—_
**Why it fits our requirements and capacity:** _—_

## D4 — Stock access for the AI

**Status:** Pending team decision (recommendation: option A, with a read-only database account).
**Source:** Introduction (MCP Requirements) lists A and B; Task 5.3 adds C and requires the choice to "preserve clear boundaries and avoid unsafe direct access patterns."
Minimum capabilities (Task 5.3): stock of a product across branches; stock in one branch; whether a shopping list can be satisfied by one or more branches.

| | A. Extend our own MCP server | B. Third-party database MCP (e.g. MCP Toolbox for Databases) | C. Controlled internal API |
|---|---|---|---|
| How it works | Add read-only stock tools (e.g. stock by product, stock by branch, check shopping list) next to the product tools | Configure a ready-made MCP server with predefined SQL queries exposed as tools | Backoffice (or a small service) exposes read-only stock endpoints; the AI service calls them |
| Benefits | All AI tools in one place, same style and error handling; we control exactly which queries exist | Less code to write | Stock logic stays with the Backoffice that owns the data |
| Trade-offs | MCP server needs read access to the database | New tool to learn; a configuration mistake could expose more data than intended | Tools split between MCP and an API; adds a dependency between the AI service and the Backoffice |

Safety rule for any option: read-only access, predefined queries only, no free-form SQL generated by the model.

**Selected option:** _to be decided by the team_
**Main benefit:** _—_
**Main limitation:** _—_
**Why it fits our requirements and capacity:** _—_
