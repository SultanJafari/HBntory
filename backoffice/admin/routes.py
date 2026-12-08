from flask import Blueprint, flash, redirect, render_template, request, url_for
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from auth.guards import role_required
from db import engine
from models import Branch, User
from services.security import hash_password

admin = Blueprint("admin", __name__, url_prefix="/admin")


@admin.route("/users")
@role_required("admin")
def list_users():
    with Session(engine) as db_session:
        users = db_session.scalars(
            select(User).options(joinedload(User.branch)).order_by(User.username)
        ).all()
    return render_template("admin/users.html", users=users)


@admin.route("/users/new", methods=["GET", "POST"])
@role_required("admin")
def create_user():
    with Session(engine) as db_session:
        branches = db_session.scalars(select(Branch).order_by(Branch.name)).all()

        if request.method == "POST":
            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")
            branch_id = request.form.get("branch_id", "")

            error = None
            if not username or not password:
                error = "Username and password are required"
            elif not branch_id.isdigit() or db_session.get(Branch, int(branch_id)) is None:
                error = "Choose a valid branch"

            if error is None:
                db_session.add(User(
                    username=username,
                    role="user",
                    branch_id=int(branch_id),
                    password_hash=hash_password(password),
                ))
                try:
                    db_session.commit()
                except IntegrityError:
                    db_session.rollback()
                    error = "Username already exists"
                else:
                    flash(f"User {username} created")
                    return redirect(url_for("admin.list_users"))

            return render_template("admin/user_form.html", branches=branches, error=error)

    return render_template("admin/user_form.html", branches=branches)