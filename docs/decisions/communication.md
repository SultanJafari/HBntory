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
**Status:** Not started.

## D3 — How the AI Query Service communicates with MCP tools
**Status:** Not started.

## D4 — Stock access for the AI: extend our MCP server or a third-party database MCP
**Status:** Not started.
