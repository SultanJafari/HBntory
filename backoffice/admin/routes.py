from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload

from auth.guards import role_required
from db import engine
from models import Branch, User
from services.security import hash_password, password_problem, verify_password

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
            else:
                error = password_problem(password, username)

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


def get_common_user(db_session, user_id):
    user = db_session.get(User, user_id)
    if user is None or user.role != "user" or user.is_deleted:
        abort(404)
    return user


@admin.route("/users/<int:user_id>/edit", methods=["GET", "POST"])
@role_required("admin")
def edit_user(user_id):
    with Session(engine) as db_session:
        user = get_common_user(db_session, user_id)
        branches = db_session.scalars(select(Branch).order_by(Branch.name)).all()

        if request.method == "POST":
            new_password = request.form.get("password", "")
            branch_id = request.form.get("branch_id", "")

            error = None
            if not branch_id.isdigit() or db_session.get(Branch, int(branch_id)) is None:
                error = "Choose a valid branch"
            elif new_password:
                if verify_password(user.password_hash, new_password):
                    error = "New password must be different from the current one"
                else:
                    error = password_problem(new_password, user.username)

            if error:
                return render_template("admin/user_edit.html", user=user,
                                       branches=branches, error=error)

            user.branch_id = int(branch_id)
            if new_password:
                user.password_hash = hash_password(new_password)
            db_session.commit()
            flash(f"User {user.username} updated")
            return redirect(url_for("admin.list_users"))

        return render_template("admin/user_edit.html", user=user, branches=branches)


@admin.route("/users/<int:user_id>/delete", methods=["POST"])
@role_required("admin")
def delete_user(user_id):
    with Session(engine) as db_session:
        user = get_common_user(db_session, user_id)
        user.is_deleted = True
        db_session.commit()
        flash(f"User {user.username} deleted")
    return redirect(url_for("admin.list_users"))


@admin.route("/branches", methods=["GET", "POST"])
@role_required("admin")
def branches():
    with Session(engine) as db_session:
        error = None
        if request.method == "POST":
            name = request.form.get("name", "").strip()
            if not name:
                error = "Branch name is required"
            else:
                db_session.add(Branch(name=name))
                try:
                    db_session.commit()
                except IntegrityError:
                    db_session.rollback()
                    error = "Branch already exists"
                else:
                    flash(f"Branch {name} created")
                    return redirect(url_for("admin.branches"))

        all_branches = db_session.scalars(select(Branch).order_by(Branch.name)).all()
        return render_template("admin/branches.html", branches=all_branches, error=error)