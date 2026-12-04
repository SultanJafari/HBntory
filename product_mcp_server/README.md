## Manual tests (get_product_details)

Tested with the MCP Inspector (`npx @modelcontextprotocol/inspector`)
Streamable HTTP, URL `http://127.0.0.1:8001/mcp`
| Case | Input | Expected | Result |
|---|---|---|---|
| Existing product | `HB-MON-2102` | 11 fields returned | Pass |
| Unknown product | `HB-MON` | `isError: true`, "Product `HB-MON` was not found in the catalog" | Pass |
| list_products | no input | 39 products (discontinued hidden) | Pass |
| list_products | `query=vga` | match in tags | Pass |
| list_products | `category=Displays`, `max_price=200` | only displays, all prices <= 200 | Pass |
| list_products | `query=asdfasvas` | empty list [] | Pass |
| both tools | API stopped | `isError: true`, "The product catalog is unavailable right now. Try again later." | Pass |