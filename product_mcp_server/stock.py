import os
import psycopg
from fastmcp.exceptions import ToolError

TIMEOUT_SECONDS = 5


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

def list_branches() -> list[dict]:
    """List all store branches by name."""
    return run_query("SELECT name FROM branches ORDER BY name")

def get_stock_by_product(sku: str) -> list[dict]:
    """Get the stock quantity of one product in every branch that hold it.
    Return an empty list when no branch holds this product. Quantity 0 means out of stock.
    
    Args:
        sku: The product SKU, for example HB-MON-2102
    """
    return run_query("""SELECT branches.name AS branch, stock.quantity FROM stock JOIN branches ON branches.id = stock.branch_id
                        WHERE stock.product_sku = %s
                        ORDER BY branches.name""", (sku.strip().upper(),))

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











