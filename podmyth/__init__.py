from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from os import path
from flask_login import LoginManager

db = SQLAlchemy()
DB_NAME = "Podmyth.db"

def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = "your_secret_key"
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_NAME}"
    db.init_app(app)
    

    
    from .views import views
    from .auth import auth
    
    app.register_blueprint(views, url_prefix="/")
    app.register_blueprint(auth, url_prefix="/")
    
    from .models import Account, Episodes, Comments, Podmerch, Reviews, Order
    
    CreateDB(app)
    
    
    # Initialize LoginManager
    login_manager = LoginManager()
    login_manager.init_app(app)

    # Redirect unauthorized users to root route ('/')
    login_manager.login_view = '/'
    
    
    @login_manager.user_loader
    def load_user(id):
        return Account.query.get(int(id))
    
    return app

def CreateDB(app):
    
    if not path.exists("instance/" + DB_NAME):
        
        with app.app_context():
            db.create_all()
            db.session.commit()
    else:
        print("Database exists")

