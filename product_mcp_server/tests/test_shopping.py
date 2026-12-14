import pytest
from fastmcp.exceptions import ToolError

import shopping
from shopping import ShoppingItem, check_shopping_list, find_best_group, is_enough

BRANCHES = ["Jezan", "Riyadh"]
STOCK = {
    "Jezan": {"HB-MON-2102": 7},
    "Riyadh": {"HB-MON-2102": 3, "HB-MON-2101": 5},
}


def test_is_enough_adds_branches_together():
    assert is_enough(["Jezan", "Riyadh"], STOCK, {"HB-MON-2102": 10})
    assert not is_enough(["Jezan", "Riyadh"], STOCK, {"HB-MON-2102": 11})


def test_one_branch_is_enough():
    assert find_best_group(BRANCHES, STOCK, {"HB-MON-2102": 2}) == ["Jezan"]


def test_needs_two_branches():
    wanted = {"HB-MON-2102": 5, "HB-MON-2101": 2}
    assert find_best_group(BRANCHES, STOCK, wanted) == ["Jezan", "Riyadh"]


def test_not_enough_even_with_all_branches():
    assert find_best_group(BRANCHES, STOCK, {"HB-MON-2102": 20}) is None


@pytest.fixture
def fake_services(monkeypatch):
    stock_rows = {
        "HB-MON-2102": [{"branch": "Jezan", "quantity": 7}, {"branch": "Riyadh", "quantity": 3}],
        "HB-MON-2101": [{"branch": "Riyadh", "quantity": 5}],
    }
    monkeypatch.setattr(shopping, "product_exists", lambda sku: sku in stock_rows)
    monkeypatch.setattr(shopping, "get_stock_by_product", lambda sku: stock_rows.get(sku, []))


def test_duplicates_and_lowercase_are_merged(fake_services):
    items = [ShoppingItem(sku="HB-MON-2102", quantity=4), ShoppingItem(sku="hb-mon-2102", quantity=4)]
    result = check_shopping_list(items)
    assert result["best_combination"] == ["Jezan", "Riyadh"]


def test_unknown_sku_is_reported(fake_services):
    result = check_shopping_list([ShoppingItem(sku="HB-XXX-0000", quantity=1)])
    assert result["not_in_catalog"] == ["HB-XXX-0000"]
    assert result["best_combination"] is None


def test_zero_quantity_is_rejected(fake_services):
    with pytest.raises(ToolError):
        check_shopping_list([ShoppingItem(sku="HB-MON-2102", quantity=0)])


def test_branch_without_the_product(fake_services):
    result = check_shopping_list([ShoppingItem(sku="HB-MON-2101", quantity=1)])
    assert result["best_combination"] == ["Riyadh"]