from fastmcp import FastMCP
from fastmcp.exceptions import ToolError
from product_client import ProductApiUnavailable, ProductNotFound, get_product

mcp = FastMCP("hbntory")

PRODUCT_FIELDS = ["sku", "name", "description", "category", "brand", "unit_price", "currency", "discontinued", "supplier_name", "weight_kg", "tags"]

@mcp.tool
def get_product_details(sku: str) -> dict:
    """Get the details of one product from the catalog.
    
    Args:
        sku: The product SKU, for example HB-MON-2102.
    """
    try:
        product = get_product(sku)
    except ProductNotFound:
        raise ToolError(f"Product {sku} was not found in the catalog")
    except ProductApiUnavailable:
        raise ToolError("The product catalog is unavailable right now. Try again later.")
    return {field: product.get(field) for field in PRODUCT_FIELDS}

if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8001)