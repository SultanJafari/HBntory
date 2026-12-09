# AI Query Service

FastAPI service that answers visitor questions with one Gemini agent and the tools of the Product MCP Server.

## Communication with the client: REST

The client page talks to this service over REST, not WebSockets:
one request carries one question, one response carries the full answer.

`POST /api/ask`

Request:

    {"question": "Which branch has HB-MON-2102?"}

Response:

    {"answer": "..."}

An empty or blank question returns 422.

`GET /health` returns `{"status": "ok"}`.

## Supported question types

| Type | Example | Tools used |
|---|---|---|
| Product details | "Give me details about HB-MON-2102" | get_product_details, list_products |
| Where a product is in stock | "Which branch has stock of HB-MON-2102?" | get_stock_by_product |
| Products in a branch | "What products can I find in the Riyadh branch?" | get_stock_by_branch, get_product_details |
| Shopping list | "If I want 5 units of HB-MON-2102 and 2 of HB-MON-2101, which branch or branches should I visit?" | check_shopping_list |

Questions can be in English or Arabic; the answer uses the same language.

### Out of scope

Any other question (for example "Write me a poem") gets a short reply listing what the assistant can help with.

## Stock-query strategy

The Product MCP Server was extended with read-only stock tools.
They connect to PostgreSQL with a dedicated role, `mcp_reader`, that can only read `branches` and `stock`
(no access to `users`, and every transaction is read-only). Each tool runs one fixed, parameterized query.
Shopping-list coverage is computed in code by `check_shopping_list`; the agent only phrases the result.

## Grounded answers and unavailable information

The agent answers only from tool results (instructions in `agent.py`).

- Unknown SKU: the answer says the product was not found.
- Product API, database or MCP server down: the answer says the information is temporarily unavailable.
- Gemini overloaded (503): "The assistant is busy right now. Please try again in a minute."
