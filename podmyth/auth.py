from flask import Blueprint, render_template, request, redirect, url_for, flash
import re
from werkzeug.security import generate_password_hash, check_password_hash
from .models import Account
from . import db
from flask_login import login_user, logout_user, login_required, current_user
import os
from werkzeug.utils import secure_filename


auth = Blueprint("auth", __name__)

@auth.route("/login", methods=["GET", "POST"])
def login():
    message = {}
    if request.method == "POST":
        email = request.form.get("email").strip()
        password = request.form.get("password").strip()
        user = Account.query.filter_by(email=email).first()
        if not user.is_active:
            message["errors"] = True
            message["log-in"] = "User account is not active. Please contact the admin to activate it."
            return render_template("home.html", message= message)
        elif user and check_password_hash(user.password, password):
            if user.is_admin:    
                user.date_logged_in = db.func.now()
                db.session.commit()
                login_user(user, remember=True)
                return redirect("/auth/home")
            else:
                render_template("<html><h1>This Page is coming Soon</h1></html>")
                
                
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
        phone = request.form.get("phone").strip()
        password = request.form.get("password").strip()
        confirm_password = request.form.get("confirm_password").strip()

        # Validate email and phone format using regex
        email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        phone_regex = r"^0\d{9}$"
        pattern = r"^\+?\d{1,3}\d{9}$"
        if not re.match(email_regex, email):
            message["email-error"] = "Invalid email address."
            message["errors"] = True
        elif len(password) < 6:
            message["password-error"] = "Password must be at least 8 characters long."
            message["errors"] = True
        elif password != confirm_password:
            message["confirm_password-error"] = "Passwords do not match."
            message["errors"] = True
        elif not re.match(phone_regex, phone) and not re.match(pattern, phone) :
            message["phone-error"] = "Invalid phone."
            message["errors"] = True
        else:
            # Check if username or email already exists in the database
            existing_user = Account.query.filter((Account.email == email)).first()
            if existing_user:
                message["username-error"] = "email already exists."
                message["errors"] = True
            else:
                # Hash the password and create a new user
                hashed_password =generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)
                new_user = Account(username=username, email=email, password=hashed_password, phone=phone)
                db.session.add(new_user)
                db.session.commit()
                message["account"] = True
            
        # Here you would typically save the user to the database
    return render_template("home.html", message=message)

@auth.route("/auth/home")
@login_required
def home():
   
    return render_template("main.home.html", user=current_user)

@auth.route("/auth/users")
@login_required
def users():
    
     # Fetch all accounts from the database
    accounts = Account.query.all()
    # Convert the accounts into a list of lists
    accounts_list = {}
    for account in accounts:
        accounts_list[account.id] = [account.image, account.username, account.email, account.is_active,  account.is_admin, account.date_logged_in, account.date_created, account.phone] 
    length = [i for i in range(8)]
    return render_template("main.users.html", user=current_user, accounts=accounts_list, positions=length)

@auth.route("/auth/users/addnew")
@login_required
def adduser():
    return render_template("main.adduser.html", user=current_user)

@auth.route("/auth/user/add/new", methods=["POST"])
@login_required
def newUser():
    if request.method =="POST":
         # Check if an image file is uploaded
        if "file" in request.files:
            print(os.path.join(os.getcwd(), "static", "profile.image"))
            image = request.files["file"]
            username = request.form.get("username").strip()
            email = request.form.get("email").strip()
            phone = request.form.get("phone").strip()
            account_type = request.form.get("acccount_type").strip()
            active_status = request.form.get("active-status").strip()
            password = request.form.get("password").strip()
            confirm_password = request.form.get("confirmpassword").strip()
            
            # Validate email and phone format using regex
            email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
            phone_regex = r"^0\d{9}$"
            pattern = r"^\+?\d{1,3}\d{9}$"
            
            if not re.match(email_regex, email):
                flash("Invalid email", "error")
            elif not re.match(phone_regex, phone) and not re.match(pattern, phone) :
                flash("Invalid email address.", "error")
            elif len(password) < 6:
                flash("Password must be at least 8 characters long.", "error")
            elif password != confirm_password:
                flash("Passwords do not match.", "error")
            elif not re.match(phone_regex, phone) and not re.match(pattern, phone) :
                flash("Invalid phone number", "error")
            else:
                # Check if username or email already exists in the database
                existing_user = Account.query.filter((Account.email == email)).first()
                if existing_user:
                    flash("Email already exist.", "error")
                else:
                    # Hash the password and create a new user
                    hashed_password =generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)
                    
                    
                if image.filename != "":
                    # Secure the filename and generate a new unique name
                    filename = secure_filename(image.filename)
                    new_filename = f"{current_user.id}_{filename}"
                    
                    # Define the folder to save the image
                    image_folder = os.path.join(os.getcwd(), "podmyth//static", "profile.image")
                    if not os.path.exists(image_folder):
                        os.makedirs(image_folder)
                    
                    # Save the image to the folder
                    image_path = os.path.join(image_folder, new_filename)
                    image.save(image_path)
                    
                    # Update the user's profile image path in the database
                    image = new_filename
                    is_admin = False
                    is_active =False
                    if account_type == "Admin":
                        is_admin = True 
                    if active_status == "Active":
                        is_active = True
                    
                    new_user = Account(username=username, email=email, password=hashed_password, phone=phone, image=image, is_active=is_active, is_admin=is_admin)
                    db.session.add(new_user)
                    db.session.commit()
                    flash("new user account created.", "success")
    
    return redirect("/auth/users/addnew")



@auth.route("/auth/profile/edit/<id>")
@login_required
def profile(id):
    user = Account.query.get(id)
    return render_template("main.profile.html", user=user)


@auth.route("/auth/profile/update/<id>", methods= ["POST"])
@login_required
def profileEdit(id):
    if request.method == "POST":
        # Check if an image file is uploaded
        if "file" in request.files:
            image = request.files["file"]
            username = request.form.get("username").strip()
            email = request.form.get("email").strip()
            phone = request.form.get("phone").strip()
            account_type = request.form.get("acccount_type").strip()
            active_status = request.form.get("active-status").strip()
            

            # Validate email and phone format using regex
            email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
            phone_regex = r"^0\d{9}$"
            pattern = r"^\+?\d{1,3}\d{9}$"
            user = Account.query.filter_by(id=id).first()
            
            if not re.match(email_regex, email):
                flash("Invalid email address.", "error")
                print("Error 2")
            elif not re.match(phone_regex, phone) and not re.match(pattern, phone) :
                flash("Invalid phone number.", "error")
                print("Error 2")
            else:
                if image.filename != "":
                    # Secure the filename and generate a new unique name
                    filename = secure_filename(image.filename)
                    new_filename = f"{current_user.id}_{filename}"
                    
                    # Define the folder to save the image
                    image_folder = os.path.join(os.getcwd(), "podmyth//static", "profile.image")
                    if not os.path.exists(image_folder):
                        os.makedirs(image_folder)
                    
                    # Save the image to the folder
                    image_path = os.path.join(image_folder, new_filename)
                    image.save(image_path)
                    
                    user.image = new_filename
                
                
                user.username = username
                user.email = email
                user.phone = phone
                if account_type == "Admin":
                    user.is_admin = True
                else:
                    user.is_admin = False
                        
                if active_status == "Active":
                    user.is_active = True
                else:
                    user.is_active = False        
                db.session.commit()
                flash("User profile updated successfully.", "success")
    
    return render_template("main.profile.html", user=user)


@auth.route("/auth/user/delete/<account_id>")
@login_required
def delete(account_id):
    account = Account.query.get(account_id)
    if account:
        db.session.delete(account)
        db.session.commit()
        flash("Account deleted successfully.", "success")
    else:
        flash("Account not found.", "error")
    return redirect(url_for("auth.users"))

@auth.route("/auth/update/<account_id>")
def update(account_id):
    pass

@auth.route("/auth/user/find/", methods=["GET","POST"])
def findUser():
    if request.method == "POST":
        searchValue = request.form.get("search")
        # Check if the search value is an email using regex
        results = []
        email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        if re.match(email_regex, searchValue):
            results = Account.query.filter(Account.email.like(f"{searchValue}%")).all()
        else:
            results = Account.query.filter(Account.username.like(f"{searchValue}%")).all()
        if results:    
            accounts_list = {}
            
            for account in results:
                accounts_list[account.id] = [account.image, account.username, account.email, account.is_active,  account.is_admin, account.date_logged_in, account.date_created,  account.phone] 
            length = [i for i in range(8)]
            return render_template("main.users.html", users=current_user, accounts=accounts_list, positions=length)
        
        else:
            flash("User not found.", "not-found")
            return redirect(url_for("auth.users"))
        
@auth.route("/auth/changepassword")
@login_required
def changepassword():
    return render_template("main.password.html", user = current_user)
    
            
@auth.route("/auth/profile/changepassword", methods=["GET","POST"])
@login_required
def changeProfilePassword():
    if request.method == "POST":
        current_password = request.form.get("current_password").strip()
        new_password = request.form.get("new_password").strip()
        confirm_new_password = request.form.get("confirm_new_password").strip()

        # Check if the current password matches
        if not check_password_hash(current_user.password, current_password):
            flash("Current password is incorrect.", "error")
        elif len(new_password) < 6:
            flash("New password must be at least 6 characters long.", "error")
        elif new_password != confirm_new_password:
            flash("New passwords do not match.", "error")
        else:
            # Update the password
            current_user.password = generate_password_hash(new_password, method="pbkdf2:sha256", salt_length=16)
            db.session.commit()
            flash("Password updated successfully.", "success")
    return render_template("main.password.html", user=current_user)



@auth.route("/auth/podcast/upload")
@login_required
def podcast():
    return render_template("main.podcast.upload.html", user = current_user)
    

@auth.route("/auth/podcast/upload/new", methods=["POST"])
@login_required
def uploadpodcast():
    if request.method == "POST":
        if "file" in request.files:
            thumbnail = request.files["file"]
            title = request.form.get("title").strip()
            description = request.form.get("description").strip()
            link = request.form.get("link").strip()
            
            
        if thumbnail.filename != "":
                    from .models import Episodes
                    # # Secure the filename and generate a new unique name
                    # episode_count = db.session.query(db.func.count(Episodes.id)).scalar()
                    
                    filename = secure_filename(thumbnail.filename)
                    new_filename = f"{current_user.id}_{filename}"
                    
                    # Define the folder to save the image
                    image_folder = os.path.join(os.getcwd(), "podmyth//static", "thumbnails")
                    if not os.path.exists(image_folder):
                        os.makedirs(image_folder)
                    
                    # Save the image to the folder
                    image_path = os.path.join(image_folder, new_filename)
                    thumbnail.save(image_path)
                    
                    db.session.add(Episodes(title=title, link=link, image = new_filename, description=description, uploaded_by =current_user.id))       
                    db.session.commit()
                    flash("Podcast was uploaded successfully.", "success")
                    return redirect("/auth/podcast/upload")
        else:
            flash("Thumbnail field was left empty.", "error")
            return redirect("/auth/podcast/upload")
                    
@auth.route("/auth/podcast/episodes")
@login_required
def episdesList():
    from .models import Episodes
    episodes = Episodes.query.all()
    episodes_list = []
    for episode in episodes:
        uploader = Account.query.get(episode.uploaded_by)
        episodes_list.append({
            "id": episode.id,
            "title": episode.title,
            "link": episode.link,
            "image": episode.image,
            "description": episode.description,
            "uploaded_by": {
                "id": uploader.id,
                "username": uploader.username,
                "email": uploader.email
            },
            "date_uploaded": episode.date_added
        })
    return render_template("main.podcast.episodes.html", user=current_user, episodes=episodes_list)

@auth.route("/auth/podcast/episode/edit/<id>")
@login_required
def editEpisode(id):
    from .models import Episodes
    episode = Episodes.query.filter_by(id = id).first()
    if not episode:
        flash("Updating failed.", "error")
    return render_template("main.podcast.edit.html", user = current_user, episode=episode)

@auth.route("/auth/podcast/episode/find", methods =["POST"])
@login_required
def findepisode():
    if request.method == "POST":
        title = request.form.get("search")
        option = request.form.get("date-option")
        date = request.form.get("date")
        from .models import Episodes
        from sqlalchemy import or_
        value = True
        if not option:
            episodes = Episodes.query.filter(or_(
                        Episodes.title.like(f"{title}%"),
                        Episodes.description.like(f"{title}%")                
                            )).all()
            if episodes:
                value = True
        else:
            episodes = Episodes.query.filter(or_(
                        Episodes.title.like(f"{title}%"),
                        Episodes.description.like(f"{title}%")
                            ) & Episodes.date_added.like(f"{date}")).all()
            if episodes:
                value = True
        if value == True:
            from .models import Account
            episodes_list = []
            for episode in episodes:
                uploader = Account.query.get(episode.uploaded_by)
                episodes_list.append({
                    "id": episode.id,
                    "title": episode.title,
                    "link": episode.link,
                    "image": episode.image,
                    "description": episode.description,
                    "uploaded_by": {
                        "id": uploader.id,
                        "username": uploader.username,
                        "email": uploader.email
                    },
                    "date_uploaded": episode.date_added
                })
            return render_template("main.podcast.episodes.html", user=current_user, episodes=episodes_list)
        
        flash("Episode was not found", "error")
        return redirect("/auth/podcast/episodes")
        
        
        


@auth.route("/auth/podcast/episode/update/<id>", methods=["POST"])
@login_required
def updatePodcastEpisode(id):
    if request.method == "POST":
        title = request.form.get("title").strip()
        description = request.form.get("description").strip()
        link = request.form.get("link").strip()
        
        
        from .models import Episodes
        episode = Episodes.query.filter_by(id = id).first()
        image = ""
        
        if "file" in request.files:
            image = request.files["file"]
             # Secure the filename and generate a new unique name
            filename = secure_filename(image.filename)
            new_filename = f"{episode.image}_1"
                    
            # Define the folder to save the image
            image_folder = os.path.join(os.getcwd(), "podmyth//static", "thumbnails")
            if not os.path.exists(image_folder):
                os.makedirs(image_folder)
                    
            # Save the image to the folder
            image_path = os.path.join(image_folder, new_filename)
            image.save(image_path)
            image = new_filename
                   

        
        if not image == "":
            episode.image = image
            
        episode.title = title
        episode.description = description
        episode.link = link   
        db.session.commit()
        flash("Episode succefully updated.","success")
        return redirect(f"/auth/podcast/episode/edit/{episode.id}")
    
    flash("Failed to update!", "error")
    return redirect(f"/auth/podcast/episode/edit/{episode.id}")



@auth.route("/auth/podcast/episode/delete/<id>")
@login_required
def deleteEpisode(id):
    from .models import Episodes
    episode = Episodes.query.get(id)
    if episode:
        db.session.delete(episode)
        db.session.commit()
        flash("Episode deleted successfully.", "success")
    return redirect("/auth/podcast/episodes")
    