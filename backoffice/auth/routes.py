from flask import Blueprint, render_template, request 
from sqlalchemy import select 
from sqlalchemy.orm import Session
from services.security import verify_password


from db import engine 
from models import User

auth = Blueprint("auth", __name__)


@auth.route("/login", methods=['POST', 'GET'] )
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        with Session(engine) as db_session:
            user = db_session.scalar(select(User).where(User.username == username))

        if user is None or user.is_deleted or not verify_password(user.password_hash, password):
            return "Invalid username or password"
        return f"Welcome {user.username}, role: {user.role}"

    
    return render_template("auth/login.html")


