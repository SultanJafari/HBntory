import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from models import Base, Branch
from services.product_client import ProductNotFound, ProductServiceUnavailable


@pytest.fixture
def session():
    # In-memory SQLite: fast logic tests. SQLite ignores FOR UPDATE,
    # so the concurrency test must run on PostgreSQL.
    engine = create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as s:
        yield s


@pytest.fixture
def branches(session):
    riyadh, jezan = Branch(name="Riyadh"), Branch(name="Jezan")
    session.add_all([riyadh, jezan])
    session.flush()
    return riyadh, jezan


def fake_lookup(sku):
    # Pretends to be the Product API: knows HB-MON-2101 and the id "5"
    if sku in ("HB-MON-2101", "5"):
        return {"sku": "HB-MON-2101"}
    raise ProductNotFound(sku)


def unavailable_lookup(sku):
    raise ProductServiceUnavailable("down")
