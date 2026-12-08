import os
import requests
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
import psycopg
from dotenv import load_dotenv

load_dotenv()

API_URL = os.environ.get("PRODUCT_API_URL", "http://localhost:5001")
TIMEOUT_SECONDS = 5

mcp = FastMCP("hbntory")

PRODUCT_FIELDS = ["sku", "name", "description", "category", "brand", "unit_price", "currency", "discontinued", "supplier_name", "weight_kg", "tags"]

def fields(product):
    result = {}
    for field in PRODUCT_FIELDS:
        result[field] = product.get(field)
    return result

def run_query(sql, params=()):
    try:
        with psycopg.connect(host=os.environ.get("DB_HOST", "localhost"), port=int(os.environ.get("DB_PORT", "5433")),
            dbname=os.environ["POSTGRES_DB"], user="mcp_reader", password=os.environ["MCP_DB_PASSWORD"], connect_timeout=TIMEOUT_SECONDS
            ) as conn: # connecting to DB
                cursor = conn.execute(sql, params)
                columns = [column.name for column in cursor.description] # -> ["branch", "quantity"]
                rows = cursor.fetchall() # -> [("Jezan", 7), ("Riyadh", 3)]
    except psycopg.OperationalError:
        raise ToolError("The stock database is unavailable right now. Try again later.")
    result = []
    for row in rows:
        result.append(dict(zip(columns, row))) # -> zip(["branch", "quantity"], ("Jezan", 7)) -> ("branch", "Jezan") and ("quantity", 7) with dict -> {"branch": "Jezan", "quantity": 7}
    return result # -> [{"branch": "Jezan", "quantity": 7}, {"branch": "Riyadh", "quantity": 3}]


@mcp.tool
def get_product_details(sku: str) -> dict:
    """Get the full details of one product when you already know its SKU.
    This tool has no stock quantities.

    Args:
        sku: The product SKU, for example HB-MON-2102.
    """
    try:
        res = requests.get(f"{API_URL}/api/v1/products/{sku}", timeout=TIMEOUT_SECONDS)
    except (requests.ConnectionError, requests.Timeout):
        raise ToolError("The product catalog is unavailable right now. Try again later.")
    if res.status_code == 404:
        raise ToolError(f"Product {sku} was not found in the catalog.")
    if res.status_code != 200:
        raise ToolError("The product catalog is unavailable right now. Try again later.")
    product = res.json()
    return fields(product)

@mcp.tool
def list_products(query: str | None = None, category: str | None = None, min_price: float | None = None, max_price: float | None = None) -> list[dict]:
    """List or search products from the catalog. Discontinued products are not included.
    Returns an empty list when nothing matches. This tool has no stock quantities.
    
    Args:
        query: Optional word to search in product name, SKU, description and tags, for example monitor.
        category: Optional exact category name, for example Displays. If unsure, call without filters first.
        min_price: Optional lowest unit price, in the product currency.
        max_price: Optional highest unit price, in the product currency.
    """
    params = {"limit": 100}
    if query:
        params["q"] = query
    if category:
        params["category"] = category
    if min_price is not None:
        params["min_price"] = min_price
    if max_price is not None:
        params["max_price"] = max_price
    try:
        res = requests.get(f"{API_URL}/api/v1/products", params=params, timeout=TIMEOUT_SECONDS)
    except (requests.ConnectionError, requests.Timeout):
        raise ToolError("The product catalog is unavailable right now. Try again later.")
    if res.status_code != 200:
        raise ToolError("The product catalog is unavailable right now. Try again later.")
    
    products = res.json()["results"]
    result = []
    for product in products:
        result.append(fields(product))
    return result

@mcp.tool
def list_branches() -> list[dict]:
    """List all store branches by name."""
    return run_query("SELECT name FROM branches ORDER BY name")

@mcp.tool
def get_stock_by_product(sku: str) -> list[dict]:
    """Get the stock quantity of one product in every branch that hold it.
    Return an empty list when no branch holds this product. Quantity 0 means out of stock.
    
    Args:
        sku: The product SKU, for example HB-MON-2102
    """
    return run_query("""SELECT branches.name AS branch, stock.quantity FROM stock JOIN branches ON branches.id = stock.branch_id
                        WHERE stock.product_sku = %s
                        ORDER BY branches.name""", (sku.strip().upper(),))

@mcp.tool
def get_stock_by_branch(branch: str) -> list[dict]:
    """Get the stock of every product in one branch, as SKUs and quantities.
    Quantity 0 means out of stock. Use get_product_details or list_products for product names.
    
    Args:
        branch: The branch name, for example Riyadh. use list_branches if unsure.
    """
    found = run_query("""SELECT id FROM branches
                        WHERE lower(name) = lower(%s)""", (branch,))
    if not found:
        raise ToolError(f"Branch {branch} was not found. use list_branches to see all branches.")
    return run_query("""SELECT product_sku AS sku, quantity FROM stock
                        WHERE branch_id = %s
                        ORDER BY product_sku""", (found[0]["id"],))

                        
if __name__ == "__main__":
    mcp.run(transport="http", host=os.environ.get("MCP_HOST", "127.0.0.1"), port=8001)