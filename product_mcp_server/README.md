## Manual tests (get_product_details)

Tested with the MCP Inspector (`npx @modelcontextprotocol/inspector`)
Streamable HTTP, URL `http://127.0.0.1:8001/mcp`
| Case | Input | Expected | Result |
|---|---|---|---|
| Existing product | `HB-MON-2102` | 11 fields returned | Pass |
| Unknown product | `HB-MON` | `isError: true`, "Product `HB-MON` was not found in the catalog" | Pass |
| API stopped | `HB-MON-2102` | `isError: true`, "The product catalog is unavailable right now. Try again later." | Pass |