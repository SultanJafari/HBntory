import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool

import admin.routes
import auth.guards
import auth.routes
from app import create_app
from models import Base, Branch, User
from services.security import hash_password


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
            User(username="old", role="user", branch_id=riyadh.id,
                 password_hash=hash_password("old-pass"), is_deleted=True),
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


def get_user(engine, username):
    with Session(engine) as s:
        return s.scalar(select(User).where(User.username == username))


# --- Authentication ---

def test_valid_login_redirects_home(client):
    response = login(client, "sara", "sara-pass")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/")


def test_wrong_password_is_rejected(client):
    response = login(client, "sara", "wrong")
    assert b"Invalid username or password" in response.data


def test_unknown_user_is_rejected(client):
    response = login(client, "ahmad", "anything")
    assert b"Invalid username or password" in response.data


def test_soft_deleted_user_cannot_log_in(client):
    response = login(client, "old", "old-pass")
    assert b"Invalid username or password" in response.data


def test_password_is_stored_hashed(engine):
    user = get_user(engine, "sara")
    assert user.password_hash != "sara-pass"
    assert user.password_hash.startswith("$argon2id$")


def test_user_deleted_while_logged_in_is_logged_out(client, engine):
    login(client, "sara", "sara-pass")
    with Session(engine) as s:
        s.scalar(select(User).where(User.username == "sara")).is_deleted = True
        s.commit()
    response = client.get("/")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


# --- Authorization ---

def test_anonymous_is_redirected_to_login(client):
    response = client.get("/admin/users")
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_common_user_cannot_open_admin_pages(client):
    login(client, "sara", "sara-pass")
    assert client.get("/admin/users").status_code == 403


def test_admin_can_list_users(client):
    login(client, "admin", "admin-pass")
    response = client.get("/admin/users")
    assert response.status_code == 200
    assert b"sara" in response.data


# --- Admin user management ---

def test_admin_cannot_create_duplicate_username(client):
    login(client, "admin", "admin-pass")
    response = client.post("/admin/users/new",
                           data={"username": "sara", "password": "x", "branch_id": "1"})
    assert b"Username already exists" in response.data


def test_admin_cannot_edit_the_admin_account(client, engine):
    login(client, "admin", "admin-pass")
    admin_id = get_user(engine, "admin").id
    assert client.get(f"/admin/users/{admin_id}/edit").status_code == 404


def test_soft_delete_keeps_the_user_row(client, engine):
    login(client, "admin", "admin-pass")
    sara_id = get_user(engine, "sara").id
    client.post(f"/admin/users/{sara_id}/delete")
    user = get_user(engine, "sara")
    assert user is not None
    assert user.is_deleted is True