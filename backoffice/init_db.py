import os
from argon2 import PasswordHasher
from sqlalchemy import select, text
from sqlalchemy.orm import Session
from db import engine
from models import Base, Branch, Stock, User

hasher = PasswordHasher()

def get_or_create_branch(session, name):
    branch = session.scalar(select(Branch).where(Branch.name == name))
    if branch is None:
        branch = Branch(name=name)
        session.add(branch)
        session.flush()
        print("Created branch: ", name)
    return branch

def create_user_if_missing(session, username, role, branch, password):
    user = session.scalar(select(User).where(User.username == username))
    if user is None:
        user = User(username=username, role=role, branch=branch, password_hash=hasher.hash(password))
        session.add(user)
        print("Created user:", username)


def create_stock_if_missing(session, branch, sku, quantity):
    row = session.scalar(select(Stock).where(Stock.branch_id == branch.id, Stock.product_sku == sku))
    if row is None:
        session.add(Stock(branch=branch, product_sku=sku, quantity=quantity))
        print("Created stock: ", branch.name, sku, quantity)

def create_mcp_reader(session, password):
    exists = session.scalar(text("SELECT 1 FROM pg_roles WHERE rolname = 'mcp_reader'"))
    if exists is None:
        create_sql = session.scalar(text("SELECT format('CREATE ROLE mcp_reader LOGIN PASSWORD %L', CAST(:password AS text))"), {"password": password})
        session.connection().exec_driver_sql(create_sql)
        print("Created database role: mcp_reader")
    session.execute(text("GRANT SELECT ON branches, stock TO mcp_reader"))
    session.execute(text("ALTER ROLE mcp_reader SET default_transaction_read_only = on"))

with Session(engine) as session:
    Base.metadata.create_all(engine)
    riyadh = get_or_create_branch(session, "Riyadh")
    jezan = get_or_create_branch(session, "Jezan")

    create_user_if_missing(session, "admin", "admin", None, os.environ["ADMIN_PASSWORD"])
    create_user_if_missing(session, "sara", "user", riyadh, os.environ["USER_1_PASSWORD"])

    create_stock_if_missing(session, riyadh, "HB-MON-2102", 3)
    create_stock_if_missing(session, riyadh, "HB-MON-2101", 5)
    create_stock_if_missing(session, jezan, "HB-MON-2102", 7)

    create_mcp_reader(session, os.environ["MCP_DB_PASSWORD"])
    session.commit()
    print("init done")
