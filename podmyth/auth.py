from flask import Blueprint, render_template

auth = Blueprint("auth", __name__)

@auth.route("/login", methods=["POST"])
def login():
    return render_template("main.home.html", user="me", message="Welcome to the login page!")

@auth.route("/logout")
def logout():
    return render_template("home.html", message="You have been logged out.")

@auth.route("/auth/signup")
def signup():
    return render_template("main.signup.html")

@auth.route("/auth/home")
def home():
    return render_template("main.home.html")

@auth.route("/auth/users")
def users():
    return render_template("main.users.html")

@auth.route("/auth/adduser")
def adduser():
    return render_template("main.adduser.html")

@auth.route("/auth/profile")
def profile():
    return render_template("main.profile.html")