from itertools import combinations
from fastmcp.exceptions import ToolError
from pydantic import BaseModel

from products import product_exists
from stock import get_stock_by_product

class ShoppingItem(BaseModel):
    sku: str
    quantity: int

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





















