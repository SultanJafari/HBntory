# Product MCP Server

FastMCP 4.2.6 server, Streamable HTTP on `/mcp` (port 8001).
It is the bridge between the AI agent and two sources:
the external Product API (catalog) and PostgreSQL (stock, read-only role `mcp_reader`).

Files: `server.py` (creates the server and registers the tools), `products.py`, `stock.py`, `shopping.py`.

## Tool definitions

| Tool | Input | Output |
|---|---|---|
| get_product_details | `sku` (string) | one product: 11 fields (sku, name, description, category, brand, supplier_name, unit_price, currency, discontinued, weight_kg, tags) |
| list_products | optional `query`, `category`, `min_price`, `max_price` | list of products (same 11 fields); discontinued products hidden; empty list if nothing matches |
| list_branches | none | list of `{name}` |
| get_stock_by_product | `sku` (string) | list of `{branch, quantity}`; empty list if no branch holds it |
| get_stock_by_branch | `branch` (string) | list of `{sku, quantity}` |
| check_shopping_list | `items`: list of `{sku, quantity}` | `branches` (coverage and missing quantities per branch), `best_combination` (smallest group of branches covering the list, or null), `not_in_catalog` |

## Error handling

The server never fails silently: every problem becomes a `ToolError` with a clear message that the agent passes on to the visitor.

| Situation | Message |
|---|---|
| Unknown SKU (Product API returns 404) | "Product <sku> was not found in the catalog." |
| Product API down, slow (5 s timeout) or returning an error | "The product catalog is unavailable right now. Try again later." |
| Database unreachable (5 s connect timeout) | "The stock database is unavailable right now. Try again later." |
| Unknown branch | "Branch <name> was not found. Use list_branches to see all branches." |
| Shopping-list quantity of 0 or less | "Quantity for <sku> must be greater than zero." |

## Manual tests

Tested with the MCP Inspector (`npx @modelcontextprotocol/inspector`), Streamable HTTP, URL `http://127.0.0.1:8001/mcp`,
with the stack running (`docker compose up -d --build`).

| Tool | Input | Expected | Result |
|---|---|---|---|
| get_product_details | `HB-MON-2102` | 11 fields returned | Pass |
| get_product_details | `HB-MON` | "Product HB-MON was not found in the catalog." | Pass |
| list_products | no input | 39 products (discontinued hidden) | Pass |
| list_products | `query=vga` | match in tags | Pass |
| list_products | `category=Displays`, `max_price=200` | only displays, all prices <= 200 | Pass |
| list_products | `query=asdfasvas` | empty list | Pass |
| list_branches | none | Jezan, Riyadh | Pass |
| get_stock_by_product | `HB-MON-2102` | Jezan 7, Riyadh 3 | Pass |
| get_stock_by_product | `HB-LAP-1001` | empty list | Pass |
| get_stock_by_branch | `riyadh` | HB-MON-2101: 5, HB-MON-2102: 3 | Pass |
| get_stock_by_branch | `Dammam` | "Branch Dammam was not found..." | Pass |
| check_shopping_list | 5 x HB-MON-2102, 2 x HB-MON-2101 | best_combination: Jezan, Riyadh | Pass |
| check_shopping_list | 1 x HB-MON-2101 | best_combination: Riyadh | Pass |
| check_shopping_list | 0 x HB-MON-2102 | "Quantity ... must be greater than zero." | Pass |
| check_shopping_list | 1 x HB-XXX-0000 | not_in_catalog: HB-XXX-0000 | Pass |
| product tools | Product API stopped | "The product catalog is unavailable..." | Pass |
| stock tools | database stopped (`docker compose stop db`) | "The stock database is unavailable..." | Pass |

## Automated tests

8 pytest tests for the shopping-list logic (`tests/test_shopping.py`). They need no running services:
the Product API and database calls are replaced with fake data.
