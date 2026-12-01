# Communication strategy decision record

Required by Task 0, item 2: for each decision state the selected option, its main benefit, and its main trade-off or limitation.
Selection criterion from the assignment: "choose an option that fits the project requirements and your team's capacity."

## D1 — Backoffice: REST + HTML/CSS/JS or Server-Side Rendering

**Status:** Decided by the team on 2026-12-01.

| | Server-Side Rendering (SSR) | REST + HTML/CSS/JS |
|---|---|---|
| How it works | Server builds complete HTML pages and sends them; browser only displays them | Server exposes a JSON API; JavaScript in the browser calls it and builds the page |
| Benefits | One application; little JavaScript; authorization checked in a single request path; simple session-cookie login; no internal API contract to keep in sync | Smoother UX (no full reload); reusable API; clear front/back separation; API testable with curl/Postman |
| Trade-offs | Full page reload after each action; limited interactivity; no reusable API; forms need CSRF protection | Two parts to build and connect; much more JavaScript; token/cookie handling more complex; risk of hiding buttons in the UI while the API stays unprotected |

**Selected option:** Server-Side Rendering.
**Main benefit:** Simpler and easier to secure — one application, so authentication and authorization checks live in one place on the server.
**Main limitation:** Full page reload after each action and limited interactivity.
**Why it fits our requirements and capacity:** Backoffice users are internal staff (admin and branch employees) doing simple forms and tables; correctness and authorization matter more than a dynamic interface, and the assignment states visual polish is not the priority.

## D2 — Client Web Interface: REST or WebSockets

**Status:** Decided by the team on 2026-12-01.

| | REST | WebSockets |
|---|---|---|
| How it works | The page sends one HTTP request with the question and receives one response with the full answer | A connection stays open; messages can flow in both directions at any time |
| Benefits | Simple to build, test and debug; matches independent questions | Real-time behaviour, streaming answers, chat-like feel |
| Trade-offs | The visitor waits until the whole answer is ready | Connection management (open, close, drop, reconnect) and more complex error handling |

**Selected option:** REST.
**Main benefit:** Simple and sufficient — one request carries one question and one response carries the complete answer, with no persistent connection to manage.
**Main limitation:** No streaming: the visitor waits for the full answer (the AI may call several tools), so the page shows a loading message, as Task 6 requires.
**Why it fits our requirements and capacity:** The assignment states each question is independent and conversation history is not required; it also notes REST may be simpler for this reason. We need no real-time push from the server, so WebSockets would add complexity without serving a requirement.
**Note:** Remembering previous questions is a separate concern from the transport (it would need stored history with either option). It is recorded as an optional idea in [extra-plans.md](../extra-plans.md).

## D3 — How the AI Query Service communicates with MCP tools

**Status:** Decided by the team on 2026-12-01.

The AI Query Service acts as an MCP client: it discovers the tools exposed by our Product MCP Server, offers them to the language model, executes the tool calls the model requests, and returns the results to the model.

| | stdio | Streamable HTTP |
|---|---|---|
| How it works | The AI service starts the MCP server as a child process and talks to it through standard input/output | The MCP server runs as its own service with a network address; the AI service sends MCP requests over HTTP |
| Benefits | Minimal setup; no addresses, ports or network failures between them | Independent service: own container, can be started, restarted, health-checked and tested on its own |
| Trade-offs | Both live and fail together in one container | More configuration; the AI service must handle network errors and an unreachable MCP server |

**Selected option:** Streamable HTTP.
**Main benefit:** The MCP server is an independent service in its own container, so failures are isolated: if it stops, the AI service stays up and can tell the visitor clearly that product information is temporarily unavailable, and the MCP server can be restarted or tested without touching the AI service.
**Main limitation:** Extra configuration (service address, port, timeouts) and the AI service must handle MCP network errors explicitly.
**Why it fits our requirements and capacity:** The assignment treats the Product MCP Server as a separate component; one team member is experienced with networking and protocols; Docker Compose (Q10) already gives every service a network name. Manual testing (Task 4.3) is done with MCP Inspector, which works with this transport.
**Security note:** The MCP server is reachable only on the internal Docker network (no port published to the host or the internet), following least privilege: only the AI Query Service needs it.

## D4 — Stock access for the AI

**Status:** Decided by the team on 2026-12-01.
Allowed options come from the Introduction (MCP Requirements) and Task 5.3; the choice must "preserve clear boundaries and avoid unsafe direct access patterns."

| | (A) Extend our Product MCP Server | (B) Third-party database MCP (e.g. MCP Toolbox for Databases) | (C) Controlled internal API in the Backoffice |
|---|---|---|---|
| Who writes the stock tools | Our team, in the MCP server | Configuration of SQL queries in a ready-made tool | Our team, as read-only Backoffice endpoints |
| Who reads the database | The MCP server, with a read-only account | The third-party tool | The Backoffice only |
| Benefits | All AI tools in one place; exact control over what is exposed | Less code to write | Single service touches the database |
| Trade-offs | MCP server depends on the database schema; more code to test | New tool to learn; a configuration mistake can expose more data; two MCP servers | AI depends on the Backoffice being up; extra endpoints to build and protect |

**Selected option:** (A) Extend our own Product MCP Server with read-only stock tools.
**Main benefit:** Full control and least privilege. The AI can only call tools we wrote and tested, the MCP server connects with a database account that has read-only access to stock and branch data only, so the public AI cannot change stock or see users or password hashes — even under prompt injection.
**Main limitation:** The MCP server now depends on the database schema: a schema change requires updating the stock tools, and we must write and test this code ourselves.
**Why it fits our requirements and capacity:** The Client Web Interface is public and anonymous, so controlled, read-only access is the safest boundary. Writing the tools ourselves lets us cover exactly what Task 5.3 requires (stock of a product across branches, stock in one branch, whether a shopping list can be satisfied) and nothing more. Keeping all AI tools in one MCP server means one component to learn, test (MCP Inspector) and explain.
