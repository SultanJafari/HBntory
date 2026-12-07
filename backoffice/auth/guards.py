from functools import wraps

from flask import abort, g, redirect, session, url_for
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from db import engine
from models import User


def load_current_user():
    g.current_user = None
    user_id = session.get("user_id")
    if user_id is None:
        return

    with Session(engine) as db_session:
        user = db_session.scalar(
            select(User).options(joinedload(User.branch)).where(User.id == user_id)
        )

    if user is None or user.is_deleted:
        session.clear()
        return

    g.current_user = user


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.current_user is None:
            return redirect(url_for("auth.login"))
        return view(*args, **kwargs)
    return wrapped


def role_required(role):
    def decorator(view):
        @wraps(view)
        def wrapped(*args, **kwargs):
            if g.current_user is None:
                return redirect(url_for("auth.login"))
            if g.current_user.role != role:
                abort(403)
            return view(*args, **kwargs)
        return wrapped
    return decorator