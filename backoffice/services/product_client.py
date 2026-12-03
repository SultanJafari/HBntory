import os
import requests

API_URL = os.environ.get("PRODUCT_API_URL", "http://localhost:5001")


class ProductNotFound(Exception):
    pass


class ProductServiceUnavailable(Exception):
    pass


def get_product(sku):
    try:
        response = requests.get(f"{API_URL}/api/v1/products/{sku}", timeout=3)
    except (requests.ConnectionError, requests.Timeout):
        raise ProductServiceUnavailable("Product API is not reachable")

    if response.status_code == 404:
        raise ProductNotFound(f"Product {sku} does not exist")
    if response.status_code >= 500:
        raise ProductServiceUnavailable("Product API error")
    return response.json()
