import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

import admin.routes
import auth.guards
import auth.routes
from app import create_app
from models import Base, Branch, Stock, User
from services.security import hash_password
from flask import url_for

@pytest.fixture
def engine(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    for module in (auth.guards, auth.routes, admin.routes):
        monkeypatch.setattr(module, "engine", engine)

    with Session(engine) as s:
        riyadh = Branch(name="Riyadh")
        s.add(riyadh)
        s.flush()
        s.add_all([
            User(username="admin", role="admin", password_hash=hash_password("admin-pass")),
            User(username="sara", role="user", branch_id=riyadh.id,
                 password_hash=hash_password("sara-pass")),
        ])
        s.commit()
    return engine


@pytest.fixture
def client(engine, monkeypatch):
    monkeypatch.setenv("SECRET_KEY", "test-secret")
    app = create_app()
    app.config.update(TESTING=True, WTF_CSRF_ENABLED=False)
    return app.test_client()


def login(client, username, password):
    return client.post("/login", data={"username": username, "password": password})


def login_admin(client):
    login(client, "admin", "admin-pass")


def add_branch(engine, name):
    with Session(engine) as s:
        branch = Branch(name=name)
        s.add(branch)
        s.commit()
        return branch.id


def branch_names(engine):
    with Session(engine) as s:
        return set(s.scalars(select(Branch.name)).all())


# --- Edit ---

def test_edit_branch_renames_it(client, engine):
    branch_id = add_branch(engine, "Jeddah")
    login_admin(client)
    response = client.post(f"/admin/branches/{branch_id}/edit",
                           data={"name": "Dammam"}, follow_redirects=True)
    assert b"Branch Dammam updated" in response.data
    assert "Dammam" in branch_names(engine)
    assert "Jeddah" not in branch_names(engine)


def test_edit_branch_rejects_empty_name(client, engine):
    branch_id = add_branch(engine, "Jeddah")
    login_admin(client)
    response = client.post(f"/admin/branches/{branch_id}/edit", data={"name": "  "})
    assert b"Branch name is required" in response.data
    assert "Jeddah" in branch_names(engine)


def test_edit_branch_rejects_duplicate_name(client, engine):
    branch_id = add_branch(engine, "Jeddah")
    login_admin(client)
    response = client.post(f"/admin/branches/{branch_id}/edit", data={"name": "Riyadh"})
    assert b"Branch already exists" in response.data
    assert "Jeddah" in branch_names(engine)


def test_edit_unknown_branch_is_404(client):
    login_admin(client)
    assert client.get("/admin/branches/999/edit").status_code == 404


# --- Delete ---

def test_delete_empty_branch(client, engine):
    branch_id = add_branch(engine, "Jeddah")
    login_admin(client)
    response = client.post(f"/admin/branches/{branch_id}/delete", follow_redirects=True)
    assert b"Branch Jeddah deleted" in response.data
    assert "Jeddah" not in branch_names(engine)


def test_cannot_delete_branch_with_users(client, engine):
    with Session(engine) as s:
        riyadh_id = s.scalar(select(Branch.id).where(Branch.name == "Riyadh"))
    login_admin(client)
    response = client.post(f"/admin/branches/{riyadh_id}/delete", follow_redirects=True)
    assert b"cannot be deleted" in response.data
    assert "Riyadh" in branch_names(engine)


def test_cannot_delete_branch_with_stock(client, engine):
    branch_id = add_branch(engine, "Jeddah")
    with Session(engine) as s:
        s.add(Stock(branch_id=branch_id, product_sku="HB-TEST-1", quantity=3))
        s.commit()
    login_admin(client)
    response = client.post(f"/admin/branches/{branch_id}/delete", follow_redirects=True)
    assert b"cannot be deleted" in response.data
    assert "Jeddah" in branch_names(engine)


def test_delete_unknown_branch_is_404(client):
    login_admin(client)
    assert client.post("/admin/branches/999/delete").status_code == 404


# --- Access ---

def test_employee_cannot_delete_branch(client, engine):
    branch_id = add_branch(engine, "Jeddah")
    login(client, "sara", "sara-pass")
    response = client.post(f"/admin/branches/{branch_id}/delete")
    assert response.status_code in (302, 403)
    assert "Jeddah" in branch_names(engine)





# ---- Restoring deleted users ----

def restore_url(client, user_id):
    with client.application.test_request_context():
        return url_for("admin.restore_user", user_id=user_id)


def login(client, username, password):
    return client.post("/login", data={"username": username, "password": password})


def make_deleted_user(engine, username="omar"):
    with Session(engine) as s:
        branch = s.scalar(select(Branch))
        user = User(username=username, role="user", branch_id=branch.id,
                    password_hash=hash_password("omar-pass"), is_deleted=True)
        s.add(user)
        s.commit()
        return user.id


def test_admin_can_restore_deleted_user(client, engine):
    user_id = make_deleted_user(engine)
    login(client, "admin", "admin-pass")
    response = client.post(restore_url(client, user_id))
    assert response.status_code == 302
    with Session(engine) as s:
        assert s.get(User, user_id).is_deleted is False


def test_restored_user_can_log_in_again(client, engine):
    user_id = make_deleted_user(engine)
    login(client, "admin", "admin-pass")
    client.post(restore_url(client, user_id))
    other = client.application.test_client()
    response = login(other, "omar", "omar-pass")
    assert response.status_code == 302


def test_regular_user_cannot_restore(client, engine):
    user_id = make_deleted_user(engine)
    login(client, "sara", "sara-pass")
    response = client.post(restore_url(client, user_id))
    assert response.status_code != 200
    with Session(engine) as s:
        assert s.get(User, user_id).is_deleted is True


def test_restore_unknown_user_does_not_crash(client):
    login(client, "admin", "admin-pass")
    response = client.post(restore_url(client, 9999))
    assert response.status_code == 302
