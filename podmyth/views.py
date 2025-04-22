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
    # Fetch the latest 4 episodes from a hypothetical database or API
    from .models import Episodes  # Assuming you have an Episode model
    latest_episodes = Episodes.query.order_by(Episodes.date_added.desc()).limit(4).all()
    i = 1
    episodes = {}
    for episode in latest_episodes:
        if i == 1:
            episodes['latest']= [episode.title, episode.description, episode.image, episode.link]
        elif i > 1:
            episodes[f'episode {i-1}'] = [episode.title, episode.description, episode.image, episode.link]
        i += 1
    return render_template("podcast.html", episodes=episodes, latest=episodes['latest'])


@views.route("/podcast/episodes")
def viewAll():
    from .models import Episodes
    episodes = Episodes.query.all()
    return render_template("podcast.episodes.html", episodes=episodes)


@views.route("/podcast/episodes/find", methods=["POST"])
def findEpisode():
    if request.method == "POST":
        title = request.form.get("title").strip()
        
        from .models import Episodes
        from sqlalchemy import or_
        episodes = Episodes.query.filter(or_(
                        Episodes.title.like(f"%{title}%"),
                        Episodes.description.like(f"%{title}%")                
                            )).all()
        if episodes:
            return render_template("podcast.episodes.html", episodes=episodes)
        else:
            flash("Episode with title or description was not found","error")
            return render_template("podcast.episodes.html")
    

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



