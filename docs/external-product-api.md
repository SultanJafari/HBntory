# External Product API — integration notes

Authoritative source: https://github.com/hbtn-edu/hbntory-products-api (`README.md`, `docs/api_contract.md`, `docs/openapi.yaml`).
This page only summarises what our design depends on. If anything here disagrees with the official repo, the official repo wins.
Reviewed version: commit `08497b1` ("HBntory Products API v0.1"; service reports version 1.1.0).

## Running
- `docker compose up --build` in the API repo → host URL `http://localhost:5001`.
- From another container on the same Compose network: `http://external-products-api:5000`.
- No authentication.
- In HBNTORY, our `docker-compose.yml` builds it directly from the official repository pinned to commit `08497b1` (DD16, [decisions/design-decisions.md](decisions/design-decisions.md)); service name `external-products-api`, published on `127.0.0.1:5001` for development only.

## Endpoints we expect to use
| Method | Path | Use in HBNTORY |
|---|---|---|
| GET | `/health` | Check availability |
| GET | `/api/v1/products` | List products (filters: `q`, `category`, `supplier_id`, `include_discontinued`, `min_price`, `max_price`; pagination `limit` ≤ 100, default 20, `offset`; `sort`) |
| GET | `/api/v1/products/search?q=` | Search by name, SKU, description, tags |
| GET | `/api/v1/products/{id_or_sku}` | Product details by numeric `id` or `sku` |
| GET | `/api/v1/categories`, `/api/v1/suppliers` | Optional reference data |

List response shape: `{ "count", "limit", "offset", "results": [product, ...] }`.
Product fields: `id` (int), `sku` (e.g. `HB-LAP-1001`), `name`, `description`, `category`, `brand`, `supplier_id`, `supplier_name`, `unit_price`, `currency`, `discontinued`, `weight_kg`, `tags`, `updated_at`.
Error shape: `{ "error": "<code>", "message": "<text>" }` — e.g. `404 not_found`, `503 supplier_unavailable`.

## Behaviours our system must handle (from the official contract)
- Empty product list.
- Product detail `404`.
- Slow responses (`simulate_delay_ms`, up to 3000 ms).
- Temporary unavailability (`force_error=true` → `503`).
- Product metadata may change; never overwrite local stock because of it.

## Data boundary
The API returns catalog data only; it has no stock. All stock quantities live in our database.
Our database stores only the product identifier: the `sku` (decided in DD7, see [decisions/design-decisions.md](decisions/design-decisions.md)).

## Facts from the sample data (for testing, not for design assumptions)
40 products, 1 discontinued (hidden from lists unless `include_discontinued=true`), 13 categories, 5 suppliers.
