from flask import Blueprint, render_template, request 

auth = Blueprint("auth", __name__)


@auth.route("/login", methods=['POST', 'GET'] )
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        return f"Got username: {username}"

    
    return render_template("auth/login.html")


