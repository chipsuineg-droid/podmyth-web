from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from os import path
from flask_login import LoginManager
from .controller.team import Team
import re

db = SQLAlchemy()
DB_NAME = "Podmyth.db"

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "your_secret_key"
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_NAME}"
    db.init_app(app)
    

    
    from .views import views
    from .auth import auth
    from .client import client
    
    app.register_blueprint(views, url_prefix="/")
    app.register_blueprint(auth, url_prefix="/")
    app.register_blueprint(client, url_prefix="/")
    
    from .models import Account
    
    try:
        CreateDB(app)
    except Exception as e:
        print(f"Error creating database: {e}")
    
    # Initialize LoginManager
    login_manager = LoginManager()
    login_manager.init_app(app)

    # Redirect unauthorized users to root route ('/')
    login_manager.login_view = '/'
    
        # Custom truncatewords filter
    def truncate_words(s, num_words):
        words = re.findall(r'\S+', s)
        if len(words) <= num_words:
                return s
        return ' '.join(words[:num_words]) + '...'
    
    # Register the filter
    app.jinja_env.filters['truncatewords'] = truncate_words
    
    @login_manager.user_loader
    def load_user(id):
        return Account.query.get(int(id))
    
    return app


    

def CreateDB(app):
    

    
    if not path.exists("instance/" + DB_NAME):
        
        with app.app_context():
            db.create_all()
            createAdminDefaultAccount(db)
        
    else:
        print("Database exists")

def createAdminDefaultAccount(db):
    from .models import Account, TheTeam
    from werkzeug.security import generate_password_hash
    
    if path.exists("instance/" + DB_NAME):
        username = "admin"
        email = "admin@podmyth.co.zw"
        password = "admin00"
        hashed_password = generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)
        new_user = Account(username=username, email=email, password=hashed_password, is_admin = True)
        team = Team()
        for founder in team.getFounders():
            db.session.add(TheTeam( name = founder["name"],
                                    surname =  founder["surname"],
                                    position = founder["position"],
                                    biography = founder["bio"],
                                    image = founder["image"]))
        # Add the new admin user to the database
        db.session.add(new_user)
        db.session.commit()

