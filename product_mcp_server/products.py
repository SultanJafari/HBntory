import os
import requests
from fastmcp.exceptions import ToolError

API_URL = os.environ.get("PRODUCT_API_URL", "http://localhost:5001")
TIMEOUT_SECONDS = 5

PRODUCT_FIELDS = ["sku", "name", "description", "category", "brand", "unit_price", "currency", "discontinued", "supplier_name", "weight_kg", "tags"]


def fields(product):
    result = {}
    for field in PRODUCT_FIELDS:
        result[field] = product.get(field)
    return result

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
