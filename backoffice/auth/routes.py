from flask import Blueprint, g, redirect, render_template, request, session, url_for
from sqlalchemy import select
from sqlalchemy.orm import Session

from db import engine
from models import User
from services.security import verify_password
from auth.guards import login_required

auth = Blueprint("auth", __name__)


@auth.route("/login", methods=["GET", "POST"])
def login():
    if g.current_user:
        return redirect(url_for("auth.home"))
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        with Session(engine) as db_session:
            user = db_session.scalar(select(User).where(User.username == username))

        if user is None or user.is_deleted or not verify_password(user.password_hash, password):
            return render_template("auth/login.html", error="Invalid username or password")

        session.clear()
        session["user_id"] = user.id
        return redirect(url_for("auth.home"))

    return render_template("auth/login.html")


@auth.route("/logout", methods=["POST"])
def logout():
    session.clear()
    return redirect(url_for("auth.login"))


@auth.route("/")
@login_required 
def home():
    return render_template("home.html")