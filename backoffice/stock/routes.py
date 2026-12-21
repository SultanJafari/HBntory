from flask import (
    Blueprint, abort, current_app, flash, g, redirect,
    render_template, request, url_for,
)
from sqlalchemy.orm import Session

from auth.guards import role_required
from db import engine
from language import inject_i18n
from models import Branch
from services.product_client import (
    ProductNotFound, ProductServiceUnavailable, get_product,
)
from services.stock import (
    BranchNotFound, InsufficientStock, InvalidQuantity,
    add_stock, get_quantity, list_branch_stock, remove_stock,
)

stock = Blueprint("stock", __name__)
# Gives the stock templates _() even when the app was built without the i18n blueprint (page tests).
stock.app_context_processor(inject_i18n)


def db_session():
    return Session(current_app.config.get("DB_ENGINE", engine))


@stock.route("/stock")
@role_required("user")
def list_stock():
    branch_id = g.current_user.branch_id
    with db_session() as session:
        try:
            rows = list_branch_stock(session, branch_id)
        except BranchNotFound:
            abort(404)
        branch = session.get(Branch, branch_id)

        items = []
        service_up = True
        for row in rows:
            name = "—"
            if service_up:
                try:
                    name = get_product(row.product_sku).get("name") or "—"
                except ProductServiceUnavailable:
                    service_up = False
                except ProductNotFound:
                    pass
            items.append({"sku": row.product_sku, "name": name, "quantity": row.quantity})

        return render_template("stock/list.html", branch=branch, items=items)


@stock.route("/stock/add", methods=["POST"])
@role_required("user")
def add_to_stock():
    branch_id = g.current_user.branch_id
    sku = request.form.get("sku", "").strip()
    try:
        quantity = int(request.form.get("quantity", ""))
    except ValueError:
        flash("Quantity must be a whole number.", "error")
        return redirect(url_for("stock.list_stock"))

    with db_session() as session:
        try:
            add_stock(session, branch_id, sku, quantity)
            session.commit()
            flash(f"Added {quantity} x {sku}.", "success")
        except BranchNotFound:
            abort(404)
        except InvalidQuantity as exc:
            flash(str(exc), "error")
        except ProductNotFound:
            flash(f"Product {sku} does not exist in the catalog.", "error")
        except ProductServiceUnavailable:
            flash("Product service is unavailable. Stock cannot be added right now.", "error")

    return redirect(url_for("stock.list_stock"))


@stock.route("/stock/remove", methods=["POST"])
@role_required("user")
def remove_from_stock():
    branch_id = g.current_user.branch_id
    sku = request.form.get("sku", "").strip()
    try:
        quantity = int(request.form.get("quantity", ""))
    except ValueError:
        flash("Quantity must be a whole number.", "error")
        return redirect(url_for("stock.list_stock"))

    with db_session() as session:
        try:
            remove_stock(session, branch_id, sku, quantity)
            session.commit()
            flash(f"Removed {quantity} x {sku}.", "success")
        except BranchNotFound:
            abort(404)
        except (InvalidQuantity, InsufficientStock) as exc:
            flash(str(exc), "error")

    return redirect(url_for("stock.list_stock"))


@stock.route("/stock/query")
@role_required("user")
def query_stock():
    branch_id = g.current_user.branch_id
    sku = request.args.get("sku", "").strip()
    if not sku:
        flash("Enter a SKU to look up.", "error")
        return redirect(url_for("stock.list_stock"))

    with db_session() as session:
        try:
            quantity = get_quantity(session, branch_id, sku)
        except BranchNotFound:
            abort(404)

    flash(f"{sku}: {quantity} in stock.")
    return redirect(url_for("stock.list_stock"))
