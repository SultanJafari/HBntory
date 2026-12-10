import os
import sys
import types
from functools import wraps
from types import SimpleNamespace


os.environ.setdefault("POSTGRES_USER", "test")
os.environ.setdefault("POSTGRES_PASSWORD", "test")
os.environ.setdefault("POSTGRES_DB", "test")

import pytest
from flask import Flask, abort, g
from jinja2 import ChoiceLoader, DictLoader
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool


try:
    import auth.guards
except ImportError:
    guards = types.ModuleType("auth.guards")

    def role_required(role):
        def decorator(view):
            @wraps(view)
            def wrapped(*args, **kwargs):
                if g.current_user is None or g.current_user.role != role:
                    abort(403)
                return view(*args, **kwargs)
            return wrapped
        return decorator

    guards.role_required = role_required
    pkg = types.ModuleType("auth")
    pkg.__path__ = []
    pkg.guards = guards
    sys.modules["auth"] = pkg
    sys.modules["auth.guards"] = guards

import stock.routes as routes_module
from models import Base, Branch, Stock
from services.product_client import ProductNotFound, ProductServiceUnavailable
from services.stock import add_stock

SKU = "HB-MON-2101"
BRANCH_ID = 1
TEMPLATES = os.path.join(os.path.dirname(__file__), "..", "templates")


STUB_BASE = """<!DOCTYPE html><html><body>
{% for message in get_flashed_messages() %}<p>{{ message }}</p>{% endfor %}
{% block content %}{% endblock %}
</body></html>"""

EMPLOYEE_RIYADH = SimpleNamespace(username="sara", role="user", branch_id=1)
EMPLOYEE_JEDDAH = SimpleNamespace(username="omar", role="user", branch_id=2)
ADMIN = SimpleNamespace(username="admin", role="admin", branch_id=None)




@pytest.fixture
def db_engine():
    engine = create_engine(
        "sqlite://",
        poolclass=StaticPool,
        connect_args={"check_same_thread": False},
    )
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        riyadh = Branch(name="Riyadh")
        jeddah = Branch(name="Jeddah")
        session.add_all([riyadh, jeddah])
        session.flush()
        session.add(Stock(branch_id=riyadh.id, product_sku=SKU, quantity=5))
        session.add(Stock(branch_id=jeddah.id, product_sku=SKU, quantity=9))
        session.commit()
    return engine


def make_app(db_engine, user):
    app = Flask(__name__, template_folder=TEMPLATES)
    app.config["SECRET_KEY"] = "test"
    app.config["TESTING"] = True
    app.config["DB_ENGINE"] = db_engine
    app.jinja_env.loader = ChoiceLoader(
        [DictLoader({"base.html": STUB_BASE}), app.jinja_env.loader]
    )
    app.jinja_env.globals["csrf_token"] = lambda: "test-token"

    @app.before_request
    def fake_login():
        g.current_user = user

    app.register_blueprint(routes_module.stock)
    return app


@pytest.fixture
def make_client(db_engine):
    def make(user=EMPLOYEE_RIYADH):
        return make_app(db_engine, user).test_client()
    return make


@pytest.fixture
def client(make_client):
    return make_client()


def quantity_of(db_engine, sku, branch_id=BRANCH_ID):
    with Session(db_engine) as session:
        return session.scalar(
            select(Stock.quantity).where(
                Stock.product_sku == sku, Stock.branch_id == branch_id
            )
        )


def use_lookup(monkeypatch, lookup):
    monkeypatch.setattr(
        routes_module,
        "add_stock",
        lambda session, branch_id, sku, quantity: add_stock(
            session, branch_id, sku, quantity, lookup=lookup
        ),
    )


def catalog_ok(sku):
    if sku == SKU:
        return {"sku": SKU}
    raise ProductNotFound(f"Product {sku} does not exist")


def catalog_down(sku):
    raise ProductServiceUnavailable("Product API is not reachable")


def names_ok(sku):
    names = {SKU: "27 inch Lab Monitor"}
    if sku in names:
        return {"sku": sku, "name": names[sku]}
    raise ProductNotFound(f"Product {sku} does not exist")


@pytest.fixture(autouse=True)
def no_real_api(monkeypatch):
    monkeypatch.setattr(routes_module, "get_product", names_ok)







def test_stock_page_shows_rows(client):
    response = client.get("/stock")
    assert response.status_code == 200
    assert SKU.encode() in response.data


def test_stock_page_shows_product_names(client):
    response = client.get("/stock")
    assert b"27 inch Lab Monitor" in response.data


def test_stock_page_works_when_product_api_is_down(client, monkeypatch):
    monkeypatch.setattr(routes_module, "get_product", catalog_down)
    response = client.get("/stock")
    assert response.status_code == 200
    assert SKU.encode() in response.data
    assert b"27 inch Lab Monitor" not in response.data








def test_user_sees_only_own_branch(make_client):
    response = make_client(EMPLOYEE_JEDDAH).get("/stock")
    assert b"Stock: Jeddah" in response.data
    assert b"<td>9</td>" in response.data
    assert b"<td>5</td>" not in response.data


def test_admin_is_forbidden(make_client):
    assert make_client(ADMIN).get("/stock").status_code == 403


def test_user_with_missing_branch_is_404(make_client):
    ghost = SimpleNamespace(username="x", role="user", branch_id=999)
    assert make_client(ghost).get("/stock").status_code == 404


def test_branch_comes_from_user_not_form(client, db_engine, monkeypatch):
    use_lookup(monkeypatch, catalog_ok)
    client.post(
        "/stock/add",
        data={"sku": SKU, "quantity": "2", "branch_id": "2"},
        follow_redirects=True,
    )
    assert quantity_of(db_engine, SKU, branch_id=1) == 7
    assert quantity_of(db_engine, SKU, branch_id=2) == 9







def test_add_stock_works(client, db_engine, monkeypatch):
    use_lookup(monkeypatch, catalog_ok)
    response = client.post(
        "/stock/add",
        data={"sku": SKU, "quantity": "2"},
        follow_redirects=True,
    )
    assert b"Added 2" in response.data
    assert quantity_of(db_engine, SKU) == 7


def test_add_unknown_product_is_refused(client, db_engine, monkeypatch):
    use_lookup(monkeypatch, catalog_ok)
    response = client.post(
        "/stock/add",
        data={"sku": "NOPE", "quantity": "1"},
        follow_redirects=True,
    )
    assert b"does not exist in the catalog" in response.data
    assert quantity_of(db_engine, "NOPE") is None


def test_add_is_refused_when_product_api_is_down(client, db_engine, monkeypatch):
    use_lookup(monkeypatch, catalog_down)
    response = client.post(
        "/stock/add",
        data={"sku": SKU, "quantity": "2"},
        follow_redirects=True,
    )
    assert b"unavailable" in response.data
    assert quantity_of(db_engine, SKU) == 5


def test_add_rejects_text_quantity(client, db_engine):
    response = client.post(
        "/stock/add",
        data={"sku": SKU, "quantity": "abc"},
        follow_redirects=True,
    )
    assert b"whole number" in response.data
    assert quantity_of(db_engine, SKU) == 5







def test_remove_stock_works(client, db_engine):
    response = client.post(
        "/stock/remove",
        data={"sku": SKU, "quantity": "2"},
        follow_redirects=True,
    )
    assert b"Removed 2" in response.data
    assert quantity_of(db_engine, SKU) == 3


def test_remove_more_than_available_is_refused(client, db_engine):
    response = client.post(
        "/stock/remove",
        data={"sku": SKU, "quantity": "50"},
        follow_redirects=True,
    )
    assert b"Only 5 in stock" in response.data
    assert quantity_of(db_engine, SKU) == 5


def test_remove_does_not_need_product_api(client, db_engine, monkeypatch):
    monkeypatch.setattr(routes_module, "get_product", catalog_down)
    response = client.post(
        "/stock/remove",
        data={"sku": SKU, "quantity": "1"},
        follow_redirects=True,
    )
    assert b"Removed 1" in response.data
    assert quantity_of(db_engine, SKU) == 4






def test_query_shows_quantity(client):
    response = client.get(f"/stock/query?sku={SKU}", follow_redirects=True)
    assert f"{SKU}: 5 in stock".encode() in response.data


def test_query_unknown_sku_shows_zero(client):
    response = client.get("/stock/query?sku=NOPE", follow_redirects=True)
    assert b"NOPE: 0 in stock" in response.data


def test_query_blank_sku_is_refused(client):
    response = client.get("/stock/query?sku=", follow_redirects=True)
    assert b"Enter a SKU" in response.data
