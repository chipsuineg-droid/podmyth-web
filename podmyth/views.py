from flask import Blueprint, render_template, request, flash, redirect, url_for
from flask_login import login_user, logout_user, login_required, current_user
from . import db

views = Blueprint("views", __name__)

@views.route("/")
def home():
   return render_template("home.html", user=current_user)

@views.route("/home")
def homepage():
   return render_template("home.html")

@views.route("/contact")
def contact():
    return render_template("contact.html")

@views.route("/reviews")
def review():
    reviews = {'name': 'comment'}
    return render_template("review.html", reviews=reviews)

@views.route("/reviews/comment", methods=["POST"])
def review_post():
    name = request.form.get("name")
    comment = request.form.get("comment")

    if len(name) < 1:
        flash("Name is too short!", category="error")
    elif len(comment) < 1:
        flash("Comment is too short!", category="error")
    else:
        flash("Review added!", category="success")
    
    return redirect(url_for("views.review"))

@views.route("/subsi")
def subsidiaries():
    return render_template("subsidiaries.html")

@views.route("/team")
def team():
    from .models import TheTeam
    team = TheTeam.query.all()
    return render_template("team.html", Team=team)

@views.route("/about")
def about():
    return render_template("about.html")

@views.route("/podcast")
def podcast():
    episodes = {'latest': ['title', 'description', 'team.jpg', 'link'],
                'episode 1': ['title', 'description', 'image', 'link'],
                'episode 2': ['title', 'description', 'image', 'link'],
                'episode 3': ['title', 'description', 'image', 'link']
                }
    return render_template("podcast.html", episodes=episodes, latest=episodes['latest'])

@views.route("/podmerch")
def podmerch():
    products = [{'name': 't-shirt', 'price': 20.00, 'image': 'team.jpg', 'link':'address'},
                {'name': 'mug', 'price': 10.00, 'image': 'mug.jpg', 'link':'address'},
                {'name': 'cap', 'price': 15.00, 'image': 'cap.jpg', 'link':'address'},
                {'name': 'sticker', 'price': 5.20, 'image': 'sticker.jpg', 'link':'address'}
                ]
    return render_template("podmerch.html", products=products , i=0)

@views.route("/podtech")
def podtech():
    return render_template("podtech.html")



