from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

hasher = PasswordHasher()


def hash_password(password):
    return hasher.hash(password)


def verify_password(password_hash, password):
    try:
        return hasher.verify(password_hash, password)
    except VerifyMismatchError:
        return False


def password_problem(password, username=""):
    if len(password) < 10:
        return "Password must be at least 10 characters"
    if not any(c.isalpha() for c in password) or not any(c.isdigit() for c in password):
        return "Password must contain letters and numbers"
    if username and username.lower() in password.lower():
        return "Password must not contain the username"
    return None
