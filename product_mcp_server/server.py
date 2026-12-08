import os
import requests
from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
import psycopg
from dotenv import load_dotenv
from itertools import combinations
from pydantic import BaseModel, Field


load_dotenv()

API_URL = os.environ.get("PRODUCT_API_URL", "http://localhost:5001")
TIMEOUT_SECONDS = 5

mcp = FastMCP("hbntory")

PRODUCT_FIELDS = ["sku", "name", "description", "category", "brand", "unit_price", "currency", "discontinued", "supplier_name", "weight_kg", "tags"]


class ShoppingItem(BaseModel):
    sku: str
    quantity: int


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

def product_exists(sku):
    try:
        res = requests.get(f"{API_URL}/api/v1/products/{sku}", timeout=TIMEOUT_SECONDS)
    except (requests.ConnectionError, requests.Timeout):
        raise ToolError("The product catalog is unavailable right now. Try again later.")
    if res.status_code == 404:
        return False
    if res.status_code != 200:
        raise ToolError("The product catalog is unavailable right now. Try again later.")
    return True

def is_enough(group, products, wanted):
    for sku, quantity in wanted.items():
        total = 0
        for branch in group:
            total += products[branch].get(sku, 0)
        if total < quantity:
            return False
    return True

def find_best_group(branches, products, wanted):
    for size in range(1, len(branches) + 1):
        for group in combinations(branches, size):
            if is_enough(group, products, wanted):
                return list(group)
    return None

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

@mcp.tool
def check_shopping_list(items: list[ShoppingItem]) -> dict:
    """Check which branch or branches can supply a whole shopping list of products and quantities.
    Returns, for each branch, whether it covers the whole list and what is missing;
    best_combination: the smallest group of branches that together covers everything (null if even all branches together are not enough);
    and not_in_catalog: SKUs that do not exist.

    Args:
        items: Products and quantities, for example [{"sku": "HB-MON-2102", "quantity": 3}].
    """
    wanted = {}
    for item in items:
        if item.quantity <= 0:
            raise ToolError(f"Quantity for {item.sku} must be greater than zero.")
        sku = item.sku.strip().upper()
        wanted[sku] = wanted.get(sku, 0) + item.quantity

    not_in_catalog = [sku for sku in wanted if not product_exists(sku)]
    for sku in not_in_catalog:
        wanted.pop(sku)

    if not wanted:
        return {"branches": [], "best_combination": None, "not_in_catalog": not_in_catalog}

    branches = []
    products = {}
    for sku in wanted:
        for product in get_stock_by_product(sku):
            if product["branch"] not in products:
                branches.append(product["branch"])
                products[product["branch"]] = {}
            products[product["branch"]][sku] = product["quantity"]

    result = []
    for branch in branches:
        missing = []
        for sku, quantity in wanted.items():
            have = products[branch].get(sku, 0)
            if have < quantity:
                missing.append({"sku": sku, "missing": quantity - have})
        result.append({"branch": branch, "covers_all": not missing, "missing": missing})

    return {
        "branches": result,
        "best_combination": find_best_group(branches, products, wanted),
        "not_in_catalog": not_in_catalog
    }
                        
if __name__ == "__main__":
    mcp.run(transport="http", host=os.environ.get("MCP_HOST", "127.0.0.1"), port=8001)