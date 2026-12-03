import pytest

from services import stock
from services.product_client import ProductNotFound, ProductServiceUnavailable
from tests.conftest import fake_lookup, unavailable_lookup

SKU = "HB-MON-2101"


def test_add_valid_stock(session, branches):
    riyadh, _ = branches
    stock.add_stock(session, riyadh.id, SKU, 5, lookup=fake_lookup)
    assert stock.get_quantity(session, riyadh.id, SKU) == 5


def test_add_twice_keeps_one_row(session, branches):
    riyadh, _ = branches
    stock.add_stock(session, riyadh.id, SKU, 5, lookup=fake_lookup)
    stock.add_stock(session, riyadh.id, SKU, 3, lookup=fake_lookup)
    assert stock.get_quantity(session, riyadh.id, SKU) == 8
    assert len(stock.list_branch_stock(session, riyadh.id)) == 1


def test_add_by_numeric_id_stores_official_sku(session, branches):
    riyadh, _ = branches
    stock.add_stock(session, riyadh.id, "5", 2, lookup=fake_lookup)
    assert stock.get_quantity(session, riyadh.id, SKU) == 2


def test_remove_valid_stock(session, branches):
    riyadh, _ = branches
    stock.add_stock(session, riyadh.id, SKU, 5, lookup=fake_lookup)
    stock.remove_stock(session, riyadh.id, SKU, 2)
    assert stock.get_quantity(session, riyadh.id, SKU) == 3


def test_cannot_remove_more_than_available(session, branches):
    riyadh, _ = branches
    stock.add_stock(session, riyadh.id, SKU, 5, lookup=fake_lookup)
    with pytest.raises(stock.InsufficientStock):
        stock.remove_stock(session, riyadh.id, SKU, 6)
    assert stock.get_quantity(session, riyadh.id, SKU) == 5


def test_cannot_remove_product_never_stocked(session, branches):
    riyadh, _ = branches
    with pytest.raises(stock.InsufficientStock):
        stock.remove_stock(session, riyadh.id, SKU, 1)


@pytest.mark.parametrize("bad", [0, -1, 1.5, "3", None, True])
def test_invalid_quantities_rejected(session, branches, bad):
    riyadh, _ = branches
    with pytest.raises(stock.InvalidQuantity):
        stock.add_stock(session, riyadh.id, SKU, bad, lookup=fake_lookup)
    with pytest.raises(stock.InvalidQuantity):
        stock.remove_stock(session, riyadh.id, SKU, bad)


def test_unknown_branch_rejected(session, branches):
    with pytest.raises(stock.BranchNotFound):
        stock.add_stock(session, 9999, SKU, 1, lookup=fake_lookup)


def test_branches_are_independent(session, branches):
    riyadh, jezan = branches
    stock.add_stock(session, riyadh.id, SKU, 5, lookup=fake_lookup)
    assert stock.get_quantity(session, jezan.id, SKU) == 0
    with pytest.raises(stock.InsufficientStock):
        stock.remove_stock(session, jezan.id, SKU, 1)


def test_add_unknown_sku_rejected(session, branches):
    riyadh, _ = branches
    with pytest.raises(ProductNotFound):
        stock.add_stock(session, riyadh.id, "NOPE", 1, lookup=fake_lookup)


def test_add_refused_when_product_api_down(session, branches):
    riyadh, _ = branches
    with pytest.raises(ProductServiceUnavailable):
        stock.add_stock(session, riyadh.id, SKU, 1, lookup=unavailable_lookup)
    assert stock.get_quantity(session, riyadh.id, SKU) == 0


def test_remove_and_view_work_when_product_api_down(session, branches):
    riyadh, _ = branches
    stock.add_stock(session, riyadh.id, SKU, 5, lookup=fake_lookup)
    # remove_stock and the read functions never call the Product API
    stock.remove_stock(session, riyadh.id, SKU, 1)
    assert stock.get_quantity(session, riyadh.id, SKU) == 4
    assert [r.product_sku for r in stock.list_branch_stock(session, riyadh.id)] == [SKU]


def test_zero_quantity_rows_are_not_listed(session, branches):
    riyadh, _ = branches
    stock.add_stock(session, riyadh.id, SKU, 2, lookup=fake_lookup)
    stock.remove_stock(session, riyadh.id, SKU, 2)
    assert stock.list_branch_stock(session, riyadh.id) == []
