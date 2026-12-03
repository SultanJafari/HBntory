from sqlalchemy import select

from models import Branch, Stock
from services.product_client import get_product


class InvalidQuantity(Exception):
    pass


class BranchNotFound(Exception):
    pass


class InsufficientStock(Exception):
    pass


def check_quantity(quantity):
    # True/False count as ints in Python, so reject bool explicitly
    if isinstance(quantity, bool) or not isinstance(quantity, int) or quantity <= 0:
        raise InvalidQuantity("Quantity must be a positive whole number")


def check_branch(session, branch_id):
    if session.get(Branch, branch_id) is None:
        raise BranchNotFound(f"Branch {branch_id} does not exist")


def find_row(session, branch_id, sku, lock=False):
    query = select(Stock).where(Stock.branch_id == branch_id, Stock.product_sku == sku)
    if lock:
        query = query.with_for_update()  # other transactions wait for this row
    return session.scalar(query)


def add_stock(session, branch_id, sku, quantity, lookup=get_product):
    check_quantity(quantity)
    check_branch(session, branch_id)

    sku = lookup(sku)["sku"]  # use the official SKU even if an id was typed

    row = find_row(session, branch_id, sku, lock=True)
    if row is None:
        row = Stock(branch_id=branch_id, product_sku=sku, quantity=0)
        session.add(row)
    row.quantity += quantity
    session.flush()
    return row


def remove_stock(session, branch_id, sku, quantity):
    check_quantity(quantity)
    check_branch(session, branch_id)

    row = find_row(session, branch_id, sku, lock=True)
    available = row.quantity if row else 0
    if available < quantity:
        raise InsufficientStock(f"Only {available} in stock")

    row.quantity = available - quantity
    session.flush()
    return row


def get_quantity(session, branch_id, sku):
    check_branch(session, branch_id)
    row = find_row(session, branch_id, sku)
    return row.quantity if row else 0


def list_branch_stock(session, branch_id):
    check_branch(session, branch_id)
    query = (
        select(Stock)
        .where(Stock.branch_id == branch_id, Stock.quantity > 0)
        .order_by(Stock.product_sku)
    )
    return list(session.scalars(query))
