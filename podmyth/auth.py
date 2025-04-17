from flask import Blueprint, render_template, request, redirect, url_for, flash
import re
from werkzeug.security import generate_password_hash, check_password_hash
from .models import Account
from . import db
from flask_login import login_user, logout_user, login_required, current_user


auth = Blueprint("auth", __name__)

@auth.route("/login", methods=["GET", "POST"])
def login():
    message = {}
    if request.method == "POST":
        email = request.form.get("email").strip()
        password = request.form.get("password").strip()
        user = Account.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            login_user(user, remember=True)
            return render_template("main.home.html", message="Welcome to the login page!")
        else:
            message["errors"] = True
            message["log-in"] = "Invalid email or password. Please try again."
            return render_template("home.html", message= message)
    message["errors"] = True
    message["log-in"] = "You have logged out."
    return render_template("home.html", message= message)


@auth.route("/logout")
@login_required
def logout():
    logout_user()
    message = {}
    message["sign-out"] = True
    return render_template("home.html", message= message)

@auth.route("/auth/signup", methods=["GET", "POST"])
def signup():
    message = {}
    message["errors"] = False
    message["sign-up"] = True
    if request.method == "POST":
        username = request.form.get("username").strip()
        email = request.form.get("email").strip()
        password = request.form.get("password").strip()
        confirm_password = request.form.get("confirm_password").strip()

        # Validate email format using regex
        email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        if not re.match(email_regex, email):
            message["email-error"] = "Invalid email address."
            message["errors"] = True
        elif len(password) < 6:
            message["password-error"] = "Password must be at least 8 characters long."
            message["errors"] = True
        elif password != confirm_password:
            message["confirm_password-error"] = "Passwords do not match."
            message["errors"] = True
        else:
            # Check if username or email already exists in the database
            existing_user = Account.query.filter((Account.username == username) | (Account.email == email)).first()
            if existing_user:
                message["username-error"] = "Username or email already exists."
                message["errors"] = True
            else:
                # Hash the password and create a new user
                hashed_password =generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)
                new_user = Account(username=username, email=email, password=hashed_password)
                db.session.add(new_user)
                db.session.commit()
                message["account"] = True
            
        # Here you would typically save the user to the database
    return render_template("home.html", message=message)

@auth.route("/auth/home")
@login_required
def home():
    return render_template("main.home.html", users=current_user)

@auth.route("/auth/users")
@login_required
def users():
    return render_template("main.users.html", users=current_user)

@auth.route("/auth/adduser")
@login_required
def adduser():
    return render_template("main.adduser.html", users=current_user)

@auth.route("/auth/profile")
@login_required
def profile():
    return render_template("main.profile.html", users=current_user)