# Requirements checklist

Source: official project introduction and Task 0 text. Only explicit requirements are listed here.
Status values: Not started / In progress / Blocked / Implemented, unverified / Verified.

## Task 0 — Architecture and Planning
| ID | Requirement | Addressed in | Evidence | Status |
|---|---|---|---|---|
| T0-1 | Architecture doc: which services the system includes | architecture.md | — | Implemented, unverified |
| T0-2 | Responsibility of each service | architecture.md | — | Implemented, unverified |
| T0-3 | How services communicate | architecture.md + diagram | — | Implemented, unverified |
| T0-4 | Which data is stored locally | architecture.md | — | Implemented, unverified |
| T0-5 | Which data comes from the external Product API | architecture.md, external-product-api.md | — | Implemented, unverified |
| T0-6 | How the AI agent accesses product and stock information | architecture.md | — | Implemented, unverified |
| T0-7 | Clear enough for another team to understand | architecture.md | Peer read-through | Not started |
| T0-8 | Decision: Backoffice REST + HTML/CSS/JS or SSR | decisions/communication.md | — | Implemented, unverified |
| T0-9 | Decision: Client Web Interface REST or WebSockets | decisions/communication.md | — | Implemented, unverified |
| T0-10 | Decision: how the AI Query Service communicates with MCP tools | decisions/communication.md | — | Implemented, unverified |
| T0-11 | Each decision states option, main benefit, main trade-off | decisions/communication.md | — | Implemented, unverified |
| T0-12 | Initial service diagram | architecture.md | — | Implemented, unverified |
| T0-13 | MVP includes all mandatory requirements; lists first / later / optional | mvp.md | — | Implemented, unverified |
| T0-14 | No implementation code in this task | — | — | Respected |

## Project-wide mandatory requirements (from the introduction)
### Components
| ID | Requirement | Status |
|---|---|---|
| C-1 | Backoffice Service: authenticated web app, manages users and branch stock, uses SQLAlchemy | Not started |
| C-2 | Relational database: users, branches, stock quantities; no product details | Not started |
| C-3 | External Product API (Docker container, read-only) used whenever product info is needed | Not started |
| C-4 | Product MCP Server implemented by the team, bridge between AI and Product API | Not started |
| C-5 | AI Query Service: independent from the Backoffice, one or more AI agents | Not started |
| C-6 | Client Web Interface: simple chat or search box, anonymous users | Not started |

### Common users
| ID | Requirement | Status |
|---|---|---|
| U-1 | Assigned to exactly one branch | Not started |
| U-2 | Add stock (own branch only) | Not started |
| U-3 | Remove stock (own branch only) | Not started |
| U-4 | Consult stock (own branch only) | Not started |
| U-5 | List products currently in stock for their branch | Not started |
| U-6 | Cannot manage users or operate on another branch | Not started |

### Admin
| ID | Requirement | Status |
|---|---|---|
| A-1 | Exactly one admin user named `admin` (no admin creation feature needed) | Not started |
| A-2 | List users | Not started |
| A-3 | Create common users | Not started |
| A-4 | Assign common users to a branch | Not started |
| A-5 | Soft-delete users | Not started |
| A-6 | Modify users | Not started |
| A-7 | Change a user's password | Not started |
| A-8 | Change a user's assigned branch | Not started |
| A-9 | Admin must not manage stock | Not started |

### Product and stock data
| ID | Requirement | Status |
|---|---|---|
| D-1 | DB must not store product names, descriptions, prices, images, metadata | Not started |
| D-2 | DB may store only the product identifier to link stock to a product | Not started |
| D-3 | Stock stored per branch and product (branch id, product id, quantity) | Not started |
| D-4 | Stock quantity never negative | Not started |
| D-5 | Add/remove validates the requested quantity | Not started |

### Authentication and authorization
| ID | Requirement | Status |
|---|---|---|
| S-1 | Backoffice requires authentication | Not started |
| S-2 | Authorization enforced on the backend, not only the UI | Not started |
| S-3 | Passwords stored securely, never plain text | Not started |
| S-4 | Team can explain: hashing mechanism, why appropriate, how authentication works, how role access is enforced | Not started |
| S-5 | SSL/TLS not required | N/A |

### Client Web Interface and AI
| ID | Requirement | Status |
|---|---|---|
| Q-1 | Public page, no login | Not started |
| Q-2 | Each question independent; no conversation history required | Not started |
| Q-3 | Chat-style or search-box style; simple and functional | Not started |
| Q-4 | Client ↔ AI Query Service via REST or WebSockets, justified | Not started |
| Q-5 | AI answers using product data via our MCP server | Not started |
| Q-6 | AI answers using stock data from the DB or a database MCP integration | Not started |
| Q-7 | AI avoids inventing information; states clearly when information is unavailable | Not started |
| Q-8 | Handles example questions (which branch has X; products in branch Y; 3 of X + 2 of Y + 4 of Z; details of product XX) | Not started |

### MCP
| ID | Requirement | Status |
|---|---|---|
| M-1 | MCP server bridges to the Product API | Not started |
| M-2 | Tool: list products | Not started |
| M-3 | Tool: retrieve product details | Not started |
| M-4 | Decide and justify stock access: extend own MCP server or third-party DB MCP (e.g. MCP Toolbox for Databases) | Not started |

### Repository
| ID | Requirement | Status |
|---|---|---|
| R-1 | Structure makes separation between components clear (suggested: backoffice/, ai_service/, product_mcp_server/, client_web/, docs/, docker-compose.yml, README.md) | In progress |
| R-2 | Collaborative Git-based workflow (learning objective) | In progress |
