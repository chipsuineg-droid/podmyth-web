
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash
import re
from werkzeug.security import generate_password_hash, check_password_hash
from .models import Account
from . import db
from flask_login import login_user, logout_user, login_required, current_user
import os
from werkzeug.utils import secure_filename


auth = Blueprint("auth", __name__)


def admin_required(f):
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_admin:
            flash("Administrator access is required for that page.", "error")
            return redirect("/client")
        return f(*args, **kwargs)
    return decorated_function


def _home_context():
    from .models import Episodes, Podmerch, Event, Article
    from .views import _build_merch_list

    return {
        "user": current_user,
        "latest_episodes": Episodes.query.order_by(Episodes.date_added.desc()).limit(3).all(),
        "featured_products": _build_merch_list(
            Podmerch.query.filter_by(is_active=True).order_by(Podmerch.id.desc()).limit(4).all()
        ),
        "upcoming_events": Event.query.order_by(Event.is_featured.desc(), Event.id.asc()).limit(3).all(),
        "latest_articles": Article.query.order_by(Article.date_published.desc()).limit(3).all(),
    }


@auth.route("/login", methods=["GET", "POST"])
def login():
    message = {}
    
    if request.method == "POST":
        email = (request.form.get("email") or "").strip()
        password = (request.form.get("password") or "").strip()
        user = Account.query.filter_by(email=email).first()

        if not user:
            message["errors"] = True
            message["log-in"] = "Invalid email or password. Please try again."
        elif not user.is_active:
            message["errors"] = True
            message["log-in"] = "User account is not active. Please contact the admin."
        elif check_password_hash(user.password, password):
            user.date_logged_in = db.func.now()
            db.session.commit()
            login_user(user, remember=True)
            return redirect("/auth/home" if user.is_admin else "/client")
        else:
            message["errors"] = True
            message["log-in"] = "Invalid email or password. Please try again."

        return render_template("index.html", message=message, **_home_context())
    
    return render_template(
        "index.html",
        message={"errors": True, "log-in": "Please sign in to continue."},
        **_home_context(),
    )


@auth.route("/logout")
@login_required
def logout():
    logout_user()
    message = {}
    message["sign-out"] = True
    return render_template("index.html", message=message, **_home_context())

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
    return render_template("index.html", message=message, **_home_context())

@auth.route("/auth/home")
@admin_required
def home():
    import json
    from datetime import date
    from flask import current_app
    from .models import (
        Event,
        TicketBooking,
        Podmerch,
        Order,
        ServiceInquiry,
        Episodes,
        Article,
        PodAIWaitlist,
    )

    total_users = Account.query.count()
    active_users = Account.query.filter_by(is_active=True).count()
    recent_logins = (
        Account.query.order_by(Account.date_logged_in.desc()).limit(6).all()
    )
    recent_signups = (
        Account.query.order_by(Account.date_created.desc()).limit(6).all()
    )

    total_products = Podmerch.query.count()
    total_orders = Order.query.count()
    total_events = Event.query.count()
    all_bookings = TicketBooking.query.order_by(TicketBooking.date_booked.desc()).all()
    total_tickets = len(all_bookings)
    confirmed_tickets = sum(1 for b in all_bookings if b.status == "Confirmed")
    pending_tickets = sum(1 for b in all_bookings if b.status == "Pending Verification")
    ticket_revenue = round(
        sum(float(b.total_price or 0) for b in all_bookings if b.status == "Confirmed"),
        2,
    )
    events_map = {ev.id: ev.title for ev in Event.query.all()}

    total_inquiries = ServiceInquiry.query.count()
    total_episodes = Episodes.query.count()
    total_articles = Article.query.count()
    waitlist_count = PodAIWaitlist.query.count()

    site_stats = {"total_views": 0, "unique_visitors": 0, "today_views": 0}
    stats_path = os.path.join(current_app.instance_path, "site_stats.json")
    if os.path.exists(stats_path):
        try:
            with open(stats_path, "r", encoding="utf-8") as f:
                raw = json.load(f)
                site_stats["total_views"] = int(raw.get("total_views", 0))
                site_stats["unique_visitors"] = int(raw.get("unique_visitors", 0))
                site_stats["today_views"] = int(
                    (raw.get("daily") or {}).get(date.today().isoformat(), 0)
                )
        except Exception:
            pass

    recent_inquiries = ServiceInquiry.query.order_by(ServiceInquiry.date_submitted.desc()).limit(5).all()
    recent_orders = Order.query.order_by(Order.date_ordered.desc()).limit(5).all()
    from .models import Messages
    raw_msgs = Messages.query.order_by(Messages.date_added.desc()).limit(5).all()
    unread_messages = Messages.query.filter_by(is_read=False).count()
    accounts_by_id = {a.id: a for a in Account.query.all()}
    recent_messages = [
        {
            "id": m.id,
            "sender": accounts_by_id[m.sender_id].username if m.sender_id in accounts_by_id else "Visitor",
            "email": accounts_by_id[m.sender_id].email if m.sender_id in accounts_by_id else "",
            "content": m.content,
            "date_added": m.date_added,
            "is_read": m.is_read,
        }
        for m in raw_msgs
    ]
    pending_list = [b for b in all_bookings if b.status == "Pending Verification"][:5]

    stats = {
        "total_users": total_users,
        "active_users": active_users,
        "total_products": total_products,
        "total_orders": total_orders,
        "total_events": total_events,
        "total_tickets": total_tickets,
        "confirmed_tickets": confirmed_tickets,
        "pending_tickets": pending_tickets,
        "ticket_revenue": ticket_revenue,
        "total_inquiries": total_inquiries,
        "unread_messages": unread_messages,
        "total_episodes": total_episodes,
        "total_articles": total_articles,
        "waitlist_count": waitlist_count,
        "site_stats": site_stats,
    }
    return render_template(
        "main.home.html",
        user=current_user,
        stats=stats,
        recent_logins=recent_logins,
        recent_signups=recent_signups,
        recent_tickets=all_bookings[:6],
        pending_list=pending_list,
        recent_inquiries=recent_inquiries,
        recent_messages=recent_messages,
        recent_orders=recent_orders,
        events_map=events_map,
    )

@auth.route("/auth/users")
@admin_required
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
@admin_required
def adduser():
    return render_template("main.adduser.html", user=current_user)

@auth.route("/auth/user/add/new", methods=["POST"])
@admin_required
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
    return render_template("main.profile.html", user=user, mainUser = current_user)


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
            if current_user.is_admin:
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
                    web_root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                    # Define the folder to save the image
                    image_folder = os.path.join(os.getcwd(),web_root_dir+ "/podmyth/static", "profile.image")
                    if not os.path.exists(image_folder):
                        os.makedirs(image_folder)
                    
                    # Save the image to the folder
                    image_path = os.path.join(image_folder, new_filename)
                    image.save(image_path)
                    
                    user.image = new_filename
                
                
                user.username = username
                user.email = email
                user.phone = phone
                if current_user.is_admin:
                # Check if the user is an admin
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
    
    return render_template("main.profile.html", user=user, mainUser = current_user)


@auth.route("/auth/user/toggle/<int:account_id>", methods=["POST"])
@admin_required
def toggle_user_active(account_id):
    acc = Account.query.get(account_id)
    if not acc:
        flash("User account not found.", "not-found")
        return redirect("/auth/users")
    if acc.id == current_user.id:
        flash("You cannot deactivate your own active admin session.", "not-found")
        return redirect("/auth/users")
    acc.is_active = not bool(acc.is_active)
    db.session.commit()
    state = "activated" if acc.is_active else "deactivated"
    flash(f"Account '{acc.username}' {state}.", "success")
    return redirect("/auth/users")


@auth.route("/auth/user/delete/<account_id>")
@admin_required
def delete(account_id):
    account = Account.query.get(account_id)
    if account:
        db.session.delete(account)
        db.session.commit()
        flash("Account deleted successfully.", "success")
    else:
        flash("Account not found.", "error")
    return redirect(url_for("auth.users"))


@auth.route("/auth/user/find/", methods=["GET","POST"])
@admin_required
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
    if current_user.is_admin:
        return redirect("/auth/changepassword")
    else:
        return redirect("/client/changepassword")


@auth.route("/auth/podcast/upload")
@admin_required
def podcast():
    return render_template("main.podcast.upload.html", user = current_user)
    

@auth.route("/auth/podcast/upload/new", methods=["POST"])
@admin_required
def uploadpodcast():
    if request.method == "POST":
        if "file" in request.files:
            thumbnail = request.files["file"]
            title = request.form.get("title").strip()
            description = request.form.get("description").strip()
            link = request.form.get("link").strip()
            embedlink = request.form.get("embedlink").strip()
            
        if thumbnail.filename != "":
                    from .models import Episodes, Notifications, Account
                    from datetime import datetime
                    # # Secure the filename and generate a new unique name
                    # episode_count = db.session.query(db.func.count(Episodes.id)).scalar()
                    
                    filename = secure_filename(thumbnail.filename)
                    new_filename = f"{current_user.id}_{filename}"
                    web_root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                    # Define the folder to save the image
                    image_folder = os.path.join(os.getcwd(), web_root_dir +"/podmyth/static", "thumbnails")
                    if not os.path.exists(image_folder):
                        os.makedirs(image_folder)
                    
                    # Save the image to the folder
                    image_path = os.path.join(image_folder, new_filename)
                    thumbnail.save(image_path)
                    
                    db.session.add(Episodes(title=title, link=link, image = new_filename, description=description, embed_link=embedlink,uploaded_by =current_user.id))       
                    db.session.commit()
                    # Notify the user about the new podcast episode
                    # Notify all client users about the new podcast episode
                    client_users = Account.query.filter_by(is_admin=False).all()
                    for client in client_users:
                        notification = Notifications(
                            message=f"New podcast episode '{title}' uploaded on {datetime.now()}.",
                            type="podcast",
                            user_id=client.id
                        )
                        db.session.add(notification)
                    db.session.commit()
                    
                    flash("Podcast was uploaded successfully.", "success")
                    return redirect("/auth/podcast/upload")
        else:
            flash("Thumbnail field was left empty.", "error")
            return redirect("/auth/podcast/upload")

                  
@auth.route("/auth/podcast/episodes")
@admin_required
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
@admin_required
def editEpisode(id):
    from .models import Episodes
    episode = Episodes.query.filter_by(id = id).first()
    if not episode:
        flash("Updating failed.", "error")
    return render_template("main.podcast.edit.html", user = current_user, episode=episode)


@auth.route("/auth/podcast/episode/find", methods =["POST"])
@admin_required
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
@admin_required
def updatePodcastEpisode(id):
    if request.method == "POST":
        title = request.form.get("title").strip()
        description = request.form.get("description").strip()
        link = request.form.get("link").strip()
        embedlink = request.form.get("embedlink").strip()
        
        
        from .models import Episodes
        episode = Episodes.query.filter_by(id = id).first()
        image = ""
        
        if "file" in request.files:
            image = request.files["file"]
             # Secure the filename and generate a new unique name
            filename = secure_filename(image.filename)
            new_filename = f"1_{episode.image}"
            web_root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            # Define the folder to save the image
            image_folder = os.path.join(os.getcwd(), web_root_dir+"/podmyth/static", "thumbnails")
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
        episode.embed_link = embedlink   
        db.session.commit()
        flash("Episode succefully updated.","success")
        return redirect(f"/auth/podcast/episode/edit/{episode.id}")
    
    flash("Failed to update!", "error")
    return redirect(f"/auth/podcast/episode/edit/{episode.id}")


@auth.route("/auth/podcast/episode/delete/<id>")
@admin_required
def deleteEpisode(id):
    from .models import Episodes
    episode = Episodes.query.get(id)
    if episode:
        db.session.delete(episode)
        db.session.commit()
        flash("Episode deleted successfully.", "success")
    return redirect("/auth/podcast/episodes")


@auth.route("/auth/podmerch/upload")
@admin_required
def productsUpload():
    return render_template("main.podmerch.upload.html", user=current_user) 

@auth.route("/auth/podmerch/upload/new", methods=["POST"])
@admin_required
def uploadMerch():
    if request.method == "POST":
        if "file" in request.files:
            

            # Generate a serial value for the current date and time in seconds
            from datetime import datetime
            serial_value = int(datetime.now().strftime("%Y%m%d%H%M%S"))
            images = request.files.getlist("file")
            web_root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            image_folder = os.path.join(os.getcwd(), web_root_dir+"/podmyth/static/podmerch", str(serial_value))
            if not os.path.exists(image_folder):
                os.makedirs(image_folder)
            
            saved_images = []
            for image in images:
                if image.filename != "":
                    filename = secure_filename(image.filename)
                    new_filename = f"{current_user.id}_{filename}"
                    image_path = os.path.join(image_folder, new_filename)
                    image.save(image_path)
                    saved_images.append(new_filename)
        else:
            flash("Please select at least one image.", "error")
            return redirect("/auth/podmerch/upload")
                    
        sizes = request.form.getlist("size")
        if not len(sizes) > 0:
            flash("Please select at least one size.", "error")
            return redirect("/auth/podmerch/upload")
        
        name = request.form.get("name").strip()
        price = request.form.get("price").strip()
        price = round(float(price), 2)
        description = request.form.get("description").strip()
        carelabel = request.form.get("care_label").strip()
            
        size = ','.join(sizes)
        from .models import image, Podmerch
        # Save the Podmerch details to the database
        new_merch = Podmerch(name=name, price=price, description=description, care_label=carelabel, sizes=size, uploaded_by=current_user.id)
        db.session.add(new_merch)
        db.session.commit()

        # Capture the Podmerch ID and save associated images
        merch_id = new_merch.id
        for img in saved_images:
            new_image = image(name=img, podmerch_Id=merch_id, foldername = serial_value)
            db.session.add(new_image)
        db.session.commit()

        flash("Podmerch uploaded successfully.", "success")
        return redirect("/auth/podmerch/upload")


@auth.route("/auth/podmerch")
@admin_required
def podmerch():
    from .models import Podmerch
    from .models import image
    from .controller.podmerch import Product
    merchandise = Podmerch.query.all()
    products=  []
    for merch in merchandise:
        images = image.query.filter_by(podmerch_Id=merch.id).all()
        foldername = ""
        imglist = ["default.png"]
        i = 1
        for img in images:
            print(img.name)
            if i == 1:
                i += 1
                foldername = img.foldername
                imglist[0] = img.name
            else:
                imglist.append(img.name)
        products.append(Product(merch.id,merch.name, merch.price,merch.sizes,merch.description, merch.care_label,imglist[0],imglist,foldername))
    
    return render_template("main.podmerch.products.html",user=current_user, products=products )


@auth.route("/auth/podmerch/prices", methods=["GET", "POST"])
@admin_required
def podmerch_prices():
    from .models import Podmerch
    from .tanc_catalog import get_product_meta

    if request.method == "POST":
        updated = 0
        for merch in Podmerch.query.filter_by(is_active=True).all():
            raw_val = request.form.get(f"price_{merch.id}")
            if raw_val is not None:
                try:
                    new_price = round(max(0.0, float(raw_val)), 2)
                    if abs(float(merch.price) - new_price) > 0.001:
                        merch.price = new_price
                        updated += 1
                except ValueError:
                    continue
        db.session.commit()
        flash(f"Updated USD prices for {updated} store item(s).", "success")
        return redirect(url_for("auth.podmerch_prices"))

    items = []
    for merch in Podmerch.query.filter_by(is_active=True).order_by(Podmerch.id.asc()).all():
        meta = get_product_meta(merch.name)
        items.append({
            "id": merch.id,
            "name": merch.name,
            "price": merch.price,
            "sizes": merch.sizes,
            "department_label": meta.get("department_label", "Store"),
            "subcategory": meta.get("subcategory", "General"),
        })
    return render_template("main.podmerch.prices.html", user=current_user, items=items)

@auth.route("/auth/podmerch/delete/<id>")
@admin_required
def deletePodmerch(id):
    from .models import Podmerch, image
    import shutil
    podmerch = Podmerch.query.get(id)
    img = image.query.filter_by(podmerch_Id = id).all()
    foldername = ""
    if podmerch:
        db.session.delete(podmerch)
        for pic in img:
            foldername = pic.foldername
            db.session.delete(pic)
        db.session.commit()
        # Delete the folder containing the images
        folder_path = os.path.join(os.getcwd(), "podmyth//static//podmerch", str(foldername))
        print(folder_path)
        if os.path.exists(folder_path):
            shutil.rmtree(folder_path)
        flash("Merch was successfully deleted.", "success")
    else:
       flash("Failed to delete product.", "error") 
    
    return redirect("/auth/podmerch")

@auth.route("/auth/podmerch/edit/<id>")
@admin_required
def editPodmerch(id):
    from .models import Podmerch, image
    podmerch = Podmerch.query.get(id)
    images = image.query.filter_by(podmerch_Id = id).all()
    foldername = ""
    imglist = ["default.png"]
    i = 1
    for img in images:
        if i == 1:
            i += 1
            foldername = img.foldername
            imglist[0] = img.name
        else:
            imglist.append(img.name)
    
    return render_template("main.podmerch.edit.html", user=current_user, podmerch=podmerch, images=imglist, foldername=foldername)

@auth.route("/auth/podmerch/edit/update/<id>", methods=["POST"])
@admin_required
def updatePodmerch(id):
    if request.method == "POST":
        name = request.form.get("name").strip()
        price = request.form.get("price").strip()
        price = round(float(price), 2)
        description = request.form.get("description").strip()
        carelabel = request.form.get("care_label").strip()
        sizes = request.form.getlist("size")
        size = ','.join(sizes)
        
        from .models import Podmerch
        podmerch = Podmerch.query.filter_by(id = id).first()
        
        if "file" in request.files:
            images = request.files.getlist("file")
            web_root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            image_folder = os.path.join(os.getcwd(), web_root_dir+"/podmyth/static/podmerch", str(podmerch.id))
            if not os.path.exists(image_folder):
                os.makedirs(image_folder)
            
            saved_images = []
            for image in images:
                if image.filename != "":
                    filename = secure_filename(image.filename)
                    new_filename = f"{current_user.id}_{filename}"
                    image_path = os.path.join(image_folder, new_filename)
                    image.save(image_path)
                    saved_images.append(new_filename)
        
        if not len(sizes) > 0:
            flash("Please select at least one size.", "error")
            return redirect("/auth/podmerch/upload")
        
        if not images == "":
            from .models import image
            for img in saved_images:
                new_image = image(name=img, podmerch_Id=id, foldername=podmerch.id)
                db.session.add(new_image)
                
        podmerch.name = name
        podmerch.price = price
        podmerch.description = description
        podmerch.care_label = carelabel
        podmerch.sizes = size
        db.session.commit()
        
    return redirect(f"/auth/podmerch/edit/{id}")

@auth.route("/auth/podmerch/find", methods=["POST"])
@admin_required
def findPodmerch():
    if request.method == "POST":
        searchValue = request.form.get("search")
        from .models import Podmerch, image
        from .controller.podmerch import Product
        merchandise = Podmerch.query.filter(Podmerch.name.like(f"{searchValue}%")).all()
        products=  []
        for merch in merchandise:
            images = image.query.filter_by(podmerch_Id=merch.id).all()
            foldername = ""
            imglist = ["default.png"]
            i = 1
            for img in images:
                if i == 1:
                    i += 1
                    foldername = img.foldername
                    imglist[0] = img.name
                else:
                    imglist.append(img.name)
            products.append(Product(merch.id,merch.name, merch.price,merch.sizes,merch.description, merch.care_label,imglist[0],imglist,foldername))
    
    return render_template("main.podmerch.products.html",user=current_user, products=products )

@auth.route("/auth/podarticle/upload/new", methods=["POST", "GET"])
@admin_required
def uploadArticle():
    if request.method == "POST":
        if "file" in request.files:
            thumbnail = request.files["file"]
            title = request.form.get("title").strip()
            sub_titel = request.form.get("sub-title").strip()
            note = request.form.get("note").strip()
            note = note.replace("\n", "</br>")
            category = request.form.get("category").strip()
            
        if thumbnail.filename != "":
                    from .models import Article
                    # # Secure the filename and generate a new unique name
                  
                    filename = secure_filename(thumbnail.filename)
                    new_filename = f"{current_user.id}_{filename}"
                    web_root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                    # Define the folder to save the image
                    image_folder = os.path.join(os.getcwd(),web_root_dir + "/podmyth/static", "thumbnails/articles/")
                    if not os.path.exists(image_folder):
                        os.makedirs(image_folder)
                    
                    # Save the image to the folder
                    image_path = os.path.join(image_folder, new_filename)
                    thumbnail.save(image_path)
                    
                    db.session.add(Article(title=title, sub_title=sub_titel, content=note, category=category, image = new_filename, author_id =current_user.id))       
                    db.session.commit()
                    flash("Article was uploaded successfully.", "success")
    
        else:
            flash("Thumbnail field was left empty.", "error")
        
    return render_template("main.podarticles.upload.html", user=current_user)


@auth.route("/podarticle/upload")
@admin_required
def uploadArticlePage():
    return render_template("main.podarticles.upload.html", user=current_user)

@auth.route("/auth/podmerch/orders")
@admin_required
def podmerchOrders():
    from .models import Order

    orders = Order.query.filter(Order.status.like("pending")).all()
    orders_list = []
    for order in orders:
        client = Account.query.get(order.user_id)
        orders_list.append({
            "id": order.id,
            "name": client.username,
            "status": order.status,
            "date": order.date_ordered
        })
    other_orders = Order.query.filter(~Order.status.like("pending")).all()
    other_orders_list = []
    for order in other_orders:
        client = Account.query.get(order.user_id)
        other_orders_list.append({
            "id": order.id,
            "name": client.username,
            "status": order.status,
            "date": order.date_ordered
        })
       
    return render_template("main.podmerch.orders.html", user=current_user, orders=orders_list,other_orders=other_orders_list)

@auth.route("/auth/podmerch/orders/<id>")
@admin_required
def reviewOrder(id):
    return render_template("main.podmerch.order.review.html", user=current_user, order_id=id)
    
@auth.route("/auth/podmerch/order/<order_id>")
@admin_required
def viewOrder(order_id):
    from .models import Order, Cart_item, Podmerch, Account
    
    from flask import jsonify
    order = Order.query.filter_by(id=order_id).first()
    if not order:
        flash("Order not found.", "error")
        return redirect("/auth/podmerch/orders")
    user = Account.query.filter_by(id=order.user_id).first()
    cart_items = Cart_item.query.filter(Cart_item.order_id.like(order.id)).all()
    items = []
    for cart_item in cart_items:
        product = Podmerch.query.filter_by(id=cart_item.product_id).first()
        if product:
            items.append({
                "name": product.name,
                "price": product.price,
                "quantity": cart_item.quantity,
                "size": cart_item.size
            })
    data = {
        "id": order.id,
        "items": items,
        "date": order.date_ordered,
        "status": order.status,
        "total": order.total_price
    }
    
    return jsonify({"order": data, "owner": {"username": user.username, "email": user.email, "phone": user.phone}})


@auth.route("/auth/podmerch/process-order/<order_id>")
@admin_required
def processOrder(order_id):
    from .models import Order
    from . import db
    from flask import jsonify as jasonify
    order = Order.query.filter_by(id=order_id).first()
    if order:
        order.status = "processed"
        db.session.commit()
        return jasonify({"status": "success", "message": "Order processed successfully."})  
    else:
        return jasonify({"status": "error", "message": "Order not found."})
    
@auth.route("/auth/podmerch/order/pending/<order_id>")
@admin_required
def pendingOrder(order_id):
    from .models import Order
    from . import db
    from flask import jsonify as jasonify
    order = Order.query.filter_by(id=order_id).first()
    if order:
        order.status = "Pending"
        db.session.commit()
        return jasonify({"status": "success", "message": "Order set to pending successfully."})  
    else:
        return jasonify({"status": "error", "message": "Order not found."})


def _redirect_events_or_tickets():
    target = (request.args.get("next") or "").strip()
    if target in ("/auth/tickets", "/auth/events"):
        return redirect(target)
    return redirect("/auth/events")


@auth.route("/auth/events", methods=["GET", "POST"])
@admin_required
def admin_events():
    import os
    from flask import current_app
    from werkzeug.utils import secure_filename
    from .models import Event, EventRegistration, TicketBooking
    from .views import get_ecocash_merchant, get_top_announcements, get_gsheet_sync_settings

    categories = [
        "Outreach", "Coffee", "Hike", "Picnic", "Symposium",
        "Conference", "Lunch", "Walkathon", "Marathon", "Dinner", "Summit",
    ]

    if request.method == "POST":
        title = (request.form.get("title") or "").strip()
        subtitle = (request.form.get("subtitle") or "").strip()
        category = (request.form.get("category") or "Summit").strip()
        description = (request.form.get("description") or "").strip()
        event_date = (request.form.get("event_date") or "").strip()
        location = (request.form.get("location") or "").strip()
        price = (request.form.get("price") or "Free").strip() or "Free"
        status = (request.form.get("status") or "Upcoming").strip() or "Upcoming"
        image_name = (request.form.get("image") or "contactTeam.jpg").strip() or "contactTeam.jpg"
        is_featured = bool(request.form.get("is_featured"))

        up_file = request.files.get("image_file")
        if up_file and up_file.filename:
            ext = os.path.splitext(up_file.filename)[1].lower()
            if ext in {".png", ".jpg", ".jpeg", ".webp", ".avif"}:
                up_dir = os.path.join(current_app.root_path, "static", "uploads", "events")
                os.makedirs(up_dir, exist_ok=True)
                fname = secure_filename(up_file.filename)
                up_file.save(os.path.join(up_dir, fname))
                image_name = f"uploads/events/{fname}"

        if not title or not description or not event_date or not location:
            flash("Please complete all required event fields.", "error")
        else:
            if is_featured:
                Event.query.update({Event.is_featured: False})
            ev = Event(
                title=title,
                subtitle=subtitle,
                category=category,
                description=description,
                event_date=event_date,
                location=location,
                price=price,
                status=status,
                image=image_name,
                is_featured=is_featured,
            )
            db.session.add(ev)
            db.session.commit()
            flash(f"Event '{title}' created.", "success")
        return _redirect_events_or_tickets()

    events = Event.query.order_by(Event.is_featured.desc(), Event.id.desc()).all()
    reg_counts = {
        ev.id: EventRegistration.query.filter_by(event_id=ev.id).count() for ev in events
    }
    ticket_counts = {
        ev.id: TicketBooking.query.filter_by(event_id=ev.id).count() for ev in events
    }
    return render_template(
        "main.events.html",
        user=current_user,
        events=events,
        reg_counts=reg_counts,
        ticket_counts=ticket_counts,
        categories=categories,
        merchant_settings=get_ecocash_merchant(),
        announcements=get_top_announcements(),
        gsheet_sync=get_gsheet_sync_settings(),
    )


@auth.route("/auth/events/edit/<int:id>", methods=["POST"])
@admin_required
def edit_event(id):
    import os
    from flask import current_app
    from werkzeug.utils import secure_filename
    from .models import Event

    ev = Event.query.get(id)
    if not ev:
        flash("Event not found.", "error")
        return _redirect_events_or_tickets()

    ev.title = (request.form.get("title") or ev.title).strip()
    ev.subtitle = (request.form.get("subtitle") or "").strip()
    ev.category = (request.form.get("category") or ev.category).strip()
    ev.event_date = (request.form.get("event_date") or ev.event_date).strip()
    ev.location = (request.form.get("location") or ev.location).strip()
    ev.price = (request.form.get("price") or ev.price).strip() or "Free"
    ev.status = (request.form.get("status") or ev.status).strip() or "Upcoming"
    ev.description = (request.form.get("description") or ev.description).strip()
    custom_img = (request.form.get("image") or "").strip()
    if custom_img:
        ev.image = custom_img

    up_file = request.files.get("image_file")
    if up_file and up_file.filename:
        ext = os.path.splitext(up_file.filename)[1].lower()
        if ext in {".png", ".jpg", ".jpeg", ".webp", ".avif"}:
            up_dir = os.path.join(current_app.root_path, "static", "uploads", "events")
            os.makedirs(up_dir, exist_ok=True)
            fname = f"ev_{ev.id}_{secure_filename(up_file.filename)}"
            up_file.save(os.path.join(up_dir, fname))
            ev.image = f"uploads/events/{fname}"

    is_featured = bool(request.form.get("is_featured"))
    if is_featured:
        Event.query.update({Event.is_featured: False})
    ev.is_featured = is_featured

    db.session.commit()
    flash(f"Event '{ev.title}' updated.", "success")
    return _redirect_events_or_tickets()


@auth.route("/auth/events/merchant", methods=["POST"])
@admin_required
def update_ecocash_merchant():
    from .views import set_ecocash_merchant

    code = (request.form.get("merchant_code") or "").strip()
    name = (request.form.get("merchant_name") or "PodMyth Group").strip()
    if not code:
        flash("Please enter a valid EcoCash merchant code.", "error")
    else:
        set_ecocash_merchant(code, name)
        flash(f"EcoCash Merchant Code updated to {code} ({name}).", "success")
    return _redirect_events_or_tickets()


@auth.route("/auth/announcements/add", methods=["POST"])
@admin_required
def add_top_announcement():
    from .views import get_top_announcements, save_top_announcements

    badge = (request.form.get("badge") or "").strip()
    text = (request.form.get("text") or "").strip()
    href = (request.form.get("href") or "/podevents").strip()
    if not text:
        flash("Please enter an announcement message.", "error")
        return _redirect_events_or_tickets()

    items = list(get_top_announcements())
    items.insert(0, {
        "badge": badge,
        "text": text,
        "href": href,
        "external": href.startswith("http"),
    })
    save_top_announcements(items)
    flash("Top bar announcement added.", "success")
    return _redirect_events_or_tickets()


@auth.route("/auth/announcements/delete/<int:idx>", methods=["POST"])
@admin_required
def delete_top_announcement(idx):
    from .views import get_top_announcements, save_top_announcements

    items = list(get_top_announcements())
    if 0 <= idx < len(items):
        items.pop(idx)
        save_top_announcements(items)
        flash("Announcement removed.", "success")
    return _redirect_events_or_tickets()


@auth.route("/auth/events/import-csv/<int:id>", methods=["POST"])
@admin_required
def import_google_form_csv(id):
    import csv
    import io
    import secrets
    from .models import Event, TicketBooking, TicketMeta
    from .views import _parse_base_price, _compute_tier_price

    ev = Event.query.get(id)
    if not ev:
        flash("Event not found.", "error")
        return _redirect_events_or_tickets()

    csv_file = request.files.get("csv_file")
    if not csv_file or not csv_file.filename:
        flash("Please choose a Google Forms CSV file to import.", "error")
        return _redirect_events_or_tickets()

    try:
        from .views import _parse_base_price, _compute_tier_price, _load_instance_json, _save_instance_json

        raw = csv_file.read().decode("utf-8-sig", errors="replace")
        reader = csv.DictReader(io.StringIO(raw))
        base_price = _parse_base_price(ev.price)
        deliv_map = _load_instance_json("ticket_delivery.json")
        surv_map = _load_instance_json("event_surveys.json")
        imported = 0

        existing_emails = {
            (b.email or "").strip().lower()
            for b in TicketBooking.query.filter_by(event_id=ev.id).all()
            if b.email
        }

        for row in reader:
            norm = {(k or "").strip().lower(): (v or "").strip() for k, v in row.items()}
            full_name = next((v for k, v in norm.items() if "name" in k and "payment" not in k and v), "")
            email = next((v for k, v in norm.items() if "email" in k and v), "")
            if not full_name or not email or email.lower() in existing_emails:
                continue
            existing_emails.add(email.lower())
            phone = next((v for k, v in norm.items() if ("phone" in k or "whatsapp" in k or "mobile" in k or "contact" in k) and v), "N/A")
            tier = next((v for k, v in norm.items() if "tier" in k and v), "Early Bird")
            pop_url = next((v for k, v in norm.items() if "proof of payment" in k and v), "")
            payer_name = next((v for k, v in norm.items() if "name used to make payment" in k and v), "")
            pay_ref = next((v for k, v in norm.items() if ("ref" in k or "ecocash" in k or "transaction" in k) and v), "") or payer_name or pop_url
            status_val = next((v for k, v in norm.items() if "status" in k and v), "") or "Pending Verification"
            qty_raw = next((v for k, v in norm.items() if ("qty" in k or "quantity" in k or "tickets" in k) and v), "1")
            try:
                qty = max(1, min(20, int(qty_raw)))
            except ValueError:
                qty = 1

            unit_price = _compute_tier_price(base_price, tier)
            total_price = round(unit_price * qty, 2)
            code = f"PM-2026-{secrets.token_hex(3).upper()}"
            while TicketBooking.query.filter_by(ticket_code=code).first():
                code = f"PM-2026-{secrets.token_hex(3).upper()}"

            booking = TicketBooking(
                ticket_code=code,
                event_id=ev.id,
                full_name=full_name,
                email=email,
                phone=phone,
                tier=tier,
                quantity=qty,
                unit_price=unit_price,
                total_price=total_price,
                status=status_val,
            )
            db.session.add(booking)
            db.session.flush()
            db.session.add(
                TicketMeta(
                    booking_id=booking.id,
                    payment_method="EcoCash (POP Uploaded)" if pop_url else "Google Form",
                    payment_ref=pay_ref or None,
                )
            )

            deliv_raw = next((v for k, v in norm.items() if "receive your ticket" in k and v), "")
            if deliv_raw:
                chan = "Email" if "email" in deliv_raw.lower() else "WhatsApp"
                deliv_map[code] = {"channel": chan, "target": email if chan == "Email" else phone}

            surv_entry = {
                "age_group": next((v for k, v in norm.items() if "age group" in k and v), ""),
                "organization": next((v for k, v in norm.items() if ("organization" in k or "institution" in k) and v), ""),
                "gender": next((v for k, v in norm.items() if k.startswith("gender") and v), ""),
                "occupation": next((v for k, v in norm.items() if "occupation" in k and v), ""),
                "experience": next((v for k, v in norm.items() if "understanding" in k and v), ""),
                "invested_before": next((v for k, v in norm.items() if "ever invested" in k and v), ""),
                "topic": next((v for k, v in norm.items() if "which areas" in k and v), ""),
                "misconception": next((v for k, v in norm.items() if "misconception" in k and v), ""),
                "preference": next((v for k, v in norm.items() if "valuable" in k and v), ""),
                "heard_from": next((v for k, v in norm.items() if "hear about" in k and v), ""),
            }
            if any(surv_entry.values()):
                surv_map[code] = surv_entry
            imported += 1

        db.session.commit()
        _save_instance_json("ticket_delivery.json", deliv_map)
        _save_instance_json("event_surveys.json", surv_map)
        flash(f"Imported {imported} Google Form attendee(s) into '{ev.title}'.", "success")
    except Exception as exc:
        db.session.rollback()
        flash(f"Could not import CSV: {exc}", "error")
    return _redirect_events_or_tickets()


@auth.route("/auth/events/delete/<int:id>")
@admin_required
def delete_event(id):
    from .models import Event, EventRegistration, TicketBooking, TicketMeta

    ev = Event.query.get(id)
    if ev:
        booking_ids = [b.id for b in TicketBooking.query.filter_by(event_id=id).all()]
        if booking_ids:
            TicketMeta.query.filter(TicketMeta.booking_id.in_(booking_ids)).delete(synchronize_session=False)
            TicketBooking.query.filter_by(event_id=id).delete()
        EventRegistration.query.filter_by(event_id=id).delete()
        db.session.delete(ev)
        db.session.commit()
        flash("Event deleted.", "success")
    else:
        flash("Event not found.", "error")
    return _redirect_events_or_tickets()


@auth.route("/auth/podai/waitlist")
@admin_required
def admin_podai_waitlist():
    from .models import PodAIWaitlist

    entries = PodAIWaitlist.query.order_by(PodAIWaitlist.date_joined.desc()).all()
    return render_template("main.podai.waitlist.html", user=current_user, entries=entries)


def _load_json_instance(filename):
    import json
    from flask import current_app
    p = os.path.join(current_app.instance_path, filename)
    if not os.path.exists(p):
        return {}
    try:
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


@auth.route("/auth/tickets")
@admin_required
def admin_tickets():
    from .models import TicketBooking, TicketMeta, Event
    from .views import get_gsheet_sync_settings, sync_from_gsheet

    sync_res = sync_from_gsheet()
    if sync_res.get("imported", 0) > 0:
        flash(f"Synced {sync_res['imported']} new attendee(s) from Google Sheet.", "success")
    elif not sync_res.get("ok") and sync_res.get("reason") not in (None, "not_configured"):
        flash(f"Google Sheet sync notice: {sync_res.get('reason')}", "error")

    status_filter = (request.args.get("status") or "All").strip()
    search_q = (request.args.get("q") or "").strip()
    query = TicketBooking.query.order_by(TicketBooking.date_booked.desc())
    if status_filter == "Unconfirmed":
        query = query.filter(TicketBooking.status != "Confirmed")
    elif status_filter in {"Confirmed", "Pending Verification", "Reserved", "Cancelled"}:
        query = query.filter_by(status=status_filter)
    if search_q:
        like_q = f"%{search_q}%"
        query = query.filter(
            db.or_(
                TicketBooking.full_name.ilike(like_q),
                TicketBooking.email.ilike(like_q),
                TicketBooking.phone.ilike(like_q),
                TicketBooking.ticket_code.ilike(like_q),
            )
        )
    bookings = query.all()
    events = Event.query.order_by(Event.id.desc()).all()
    events_map = {ev.id: ev.title for ev in events}
    meta_map = {m.booking_id: m for m in TicketMeta.query.all()}
    surveys_map = _load_json_instance("event_surveys.json")
    delivery_map = _load_json_instance("ticket_delivery.json")
    confirmed_map = _load_json_instance("ticket_confirmations.json")
    confirmed_rows = (
        TicketBooking.query.filter_by(status="Confirmed")
        .order_by(TicketBooking.date_booked.desc())
        .all()
    )
    events_by_id = {ev.id: ev for ev in events}
    confirmed_attendees = []
    for cb in confirmed_rows:
        conf_ts = confirmed_map.get(cb.ticket_code)
        if not conf_ts and cb.date_booked:
            conf_ts = cb.date_booked.strftime("%Y-%m-%d %H:%M")
        ev_obj = events_by_id.get(cb.event_id)
        ev_title = ev_obj.title if ev_obj else f"Event #{cb.event_id}"
        ev_date = ev_obj.event_date if ev_obj else ""
        ev_loc = ev_obj.location if ev_obj else ""
        ev_time = "10:00 – 14:00 hrs" if "coffee" in ev_title.lower() or "investing" in ev_title.lower() or "zimbabwe stock exchange" in ev_title.lower() else ""
        confirmed_attendees.append(
            {
                "ticket_code": cb.ticket_code,
                "booking_no": f"PM-{cb.id:04d}",
                "event_title": ev_title,
                "event_date": ev_date,
                "event_time": ev_time,
                "event_location": ev_loc,
                "full_name": cb.full_name,
                "phone": cb.phone or "—",
                "email": cb.email or "—",
                "tier": f"{cb.tier} x {cb.quantity}",
                "quantity": int(cb.quantity or 1),
                "amount_num": float(cb.total_price or 0.0),
                "amount_paid": "Free" if cb.total_price == 0 else f"${cb.total_price:.2f}",
                "confirmed_at": conf_ts or "Confirmed",
            }
        )
    return render_template(
        "main.tickets.html",
        user=current_user,
        bookings=bookings,
        events=events,
        events_map=events_map,
        meta_map=meta_map,
        surveys_map=surveys_map,
        delivery_map=delivery_map,
        confirmed_map=confirmed_map,
        confirmed_attendees=confirmed_attendees,
        status_filter=status_filter,
        search_q=search_q,
        gsheet_sync=get_gsheet_sync_settings(),
    )


@auth.route("/auth/tickets/gsheet-sync", methods=["POST"])
@admin_required
def admin_gsheet_sync():
    from .views import set_gsheet_sync_settings

    webapp_url = (request.form.get("webapp_url") or "").strip()
    webhook_secret = (request.form.get("webhook_secret") or "").strip()
    set_gsheet_sync_settings(webapp_url, webhook_secret)
    flash("Google Sheets 2-way sync settings saved.", "success")
    return _redirect_events_or_tickets()


@auth.route("/auth/tickets/create", methods=["POST"])
@admin_required
def admin_create_ticket():
    import secrets
    from .models import Event, TicketBooking, TicketMeta
    from .views import _parse_base_price, _compute_tier_price

    event_id = request.form.get("event_id", type=int)
    ev = Event.query.get(event_id) if event_id else None
    if not ev:
        flash("Please select a valid event.", "error")
        return redirect("/auth/tickets")

    full_name = (request.form.get("full_name") or "").strip()
    email = (request.form.get("email") or "").strip() or "events@podmyth.co.zw"
    phone = (request.form.get("phone") or "").strip()
    tier = (request.form.get("tier") or "Standard").strip()
    status = (request.form.get("status") or "Confirmed").strip()
    payment_method = (request.form.get("payment_method") or "Direct / Cash").strip()
    payment_ref = (request.form.get("payment_ref") or "").strip()
    try:
        qty = max(1, min(20, int(request.form.get("quantity") or 1)))
    except ValueError:
        qty = 1

    if not full_name:
        flash("Attendee full name is required.", "error")
        return redirect("/auth/tickets")

    base_price = _parse_base_price(ev.price)
    unit_price = _compute_tier_price(base_price, tier)
    total_price = round(unit_price * qty, 2)

    code = f"PM-2026-{secrets.token_hex(3).upper()}"
    while TicketBooking.query.filter_by(ticket_code=code).first():
        code = f"PM-2026-{secrets.token_hex(3).upper()}"

    booking = TicketBooking(
        ticket_code=code,
        event_id=ev.id,
        full_name=full_name,
        email=email,
        phone=phone or "N/A",
        tier=tier,
        quantity=qty,
        unit_price=unit_price,
        total_price=total_price,
        status=status if status in {"Confirmed", "Pending Verification", "Reserved"} else "Confirmed",
    )
    db.session.add(booking)
    db.session.flush()
    db.session.add(
        TicketMeta(
            booking_id=booking.id,
            payment_method=payment_method,
            payment_ref=payment_ref or "ADMIN-ISSUED",
        )
    )
    db.session.commit()
    flash(f"Created ticket {code} for {full_name} ({ev.title}).", "success")
    return redirect("/auth/tickets")


@auth.route("/auth/tickets/send/<int:id>", methods=["POST"])
@admin_required
def admin_send_ticket(id):
    import smtplib
    from email.message import EmailMessage
    from urllib.parse import quote
    from .models import TicketBooking, Event

    booking = TicketBooking.query.get(id)
    if not booking:
        flash("Ticket not found.", "error")
        return redirect("/auth/tickets")

    ev = Event.query.get(booking.event_id)
    channel = (request.form.get("channel") or "email").strip().lower()
    recipient = (request.form.get("recipient") or "").strip()
    pass_url = url_for("views.view_ticket", ticket_code=booking.ticket_code, _external=True)
    ev_title = ev.title if ev else "PodMyth Event"
    ev_date = ev.event_date if ev else ""
    ev_loc = ev.location if ev else ""

    if channel == "whatsapp":
        raw_phone = recipient or booking.phone or ""
        digits = "".join(ch for ch in raw_phone if ch.isdigit())
        if digits.startswith("0") and len(digits) == 10:
            digits = "263" + digits[1:]
        first_name = (booking.full_name or "").strip().split()[0] if (booking.full_name or "").strip() else "there"
        from .views import _is_zse_investment_event_title

        if _is_zse_investment_event_title(ev_title):
            msg = (
                f"Good day {first_name},\n\n"
                f"Thank you for securing your seat at *Capital Markets Debunked: Investing on the Zimbabwe Stock Exchange and Other Stock Markets*. Please find your official event ticket attached.\n\n"
                f"View & Print : {pass_url}\n\n"
                f"*Event Details:*\n\n"
                f"* *Date:* Saturday, 16 January 2027\n"
                f"* *Time:* 1000 to 1400 hrs (Arrival and registration from 0930 hrs)\n"
                f"* *Venue:* Eight2Five Innovation Hub, Harare\n\n"
                f"Please present this ticket (printed or on your phone) at the registration desk on the day. Should you happen to lose your ticket, you can easily track and retrieve it on our website here: https://podmyth.co.zw/podevents/lookup\n\n"
                f"Please also bring a plus one along to learn and grow together. If you notice any errors on your ticket or have any questions, please reach out to me directly on +263 774 874414 or at genius@podmyth.co.zw.\n\n"
                f"We look forward to hosting you and kicking off 2027 on a strong financial note.\n\n"
                f"Warm regards,\n\n"
                f"Genius\n\n"
                f"PodMyth Impact\n\n"
                f"www.podmyth.co.zw"
            )
        else:
            msg = (
                f"Good day {first_name},\n\n"
                f"Thank you for securing your seat at *{ev_title}*. Your ticket status is *{booking.status}*.\n\n"
                f"View & Print : {pass_url}\n\n"
                f"*Event Details:*\n"
                f"* *Date:* {ev_date}\n"
                f"* *Venue:* {ev_loc}\n"
                f"* *Ticket Code:* {booking.ticket_code} (#PM-{booking.id:04d})\n\n"
                f"Warm regards,\nPodMyth Impact\nwww.podmyth.co.zw"
            )
        wa_url = f"https://wa.me/{digits}?text={quote(msg)}" if digits else f"https://wa.me/?text={quote(msg)}"
        return redirect(wa_url)

    to_email = recipient or booking.email
    if not to_email or "@" not in to_email:
        flash("Please provide a valid recipient email address.", "error")
        return redirect("/auth/tickets")

    sender_email = os.environ.get("PODMYTH_EVENTS_EMAIL", "events@podmyth.co.zw")
    smtp_host = os.environ.get("SMTP_HOST", os.environ.get("MAIL_SERVER", "localhost"))
    smtp_port = int(os.environ.get("SMTP_PORT", "587"))
    smtp_user = os.environ.get("SMTP_USER", sender_email)
    smtp_pass = os.environ.get("SMTP_PASS", os.environ.get("MAIL_PASSWORD", ""))

    email_msg = EmailMessage()
    email_msg["Subject"] = f"Your PodEvents Ticket ({booking.ticket_code}) — {ev_title}"
    email_msg["From"] = f"PodEvents <{sender_email}>"
    email_msg["To"] = to_email
    email_msg["Reply-To"] = sender_email
    email_msg.set_content(
        f"Hello {booking.full_name},\n\n"
        f"Your PodEvents ticket for {ev_title} is {booking.status}.\n"
        f"Date: {ev_date}\nVenue: {ev_loc}\n"
        f"Ticket Code: {booking.ticket_code}\n"
        f"Booking Number: #PM-{booking.id:04d}\n"
        f"Tier & Quantity: {booking.tier} x {booking.quantity}\n\n"
        f"Open & Print your Verified Digital Pass:\n{pass_url}\n\n"
        f"— PodEvents | PodMyth Group (events@podmyth.co.zw)"
    )

    try:
        if smtp_pass:
            with smtplib.SMTP(smtp_host, smtp_port, timeout=12) as server:
                server.starttls()
                server.login(smtp_user, smtp_pass)
                server.send_message(email_msg)
        else:
            with smtplib.SMTP(smtp_host, 25, timeout=8) as server:
                server.send_message(email_msg)
        flash(f"Ticket {booking.ticket_code} emailed to {to_email} from {sender_email}.", "success")
    except Exception as exc:
        flash(
            f"SMTP not configured on this host ({exc}). Set SMTP_HOST/SMTP_PASS for {sender_email}, or use the Mail App / WhatsApp button.",
            "error",
        )
    return redirect("/auth/tickets")


@auth.route("/auth/tickets/status/<int:id>", methods=["POST"])
@admin_required
def update_ticket_status(id):
    from .models import TicketBooking

    booking = TicketBooking.query.get(id)
    if not booking:
        flash("Ticket booking not found.", "error")
        return redirect("/auth/tickets")

    new_status = (request.form.get("status") or "Confirmed").strip()
    if new_status in {"Confirmed", "Pending Verification", "Reserved", "Cancelled"}:
        booking.status = new_status
        db.session.commit()
        if new_status == "Confirmed":
            from datetime import datetime
            from .views import _load_instance_json, _save_instance_json

            cmap = _load_instance_json("ticket_confirmations.json")
            cmap[booking.ticket_code] = datetime.now().strftime("%Y-%m-%d %H:%M")
            _save_instance_json("ticket_confirmations.json", cmap)
        flash(f"Ticket {booking.ticket_code} marked as {new_status}.", "success")
    return redirect("/auth/tickets")


@auth.route("/auth/tickets/delete/<int:id>", methods=["POST"])
@admin_required
def delete_ticket_booking(id):
    from .models import TicketBooking, TicketMeta

    booking = TicketBooking.query.get(id)
    if booking:
        TicketMeta.query.filter_by(booking_id=booking.id).delete()
        db.session.delete(booking)
        db.session.commit()
        flash("Ticket booking deleted.", "success")
    return redirect("/auth/tickets")


@auth.route("/auth/inquiries")
@admin_required
def admin_inquiries():
    from .models import ServiceInquiry

    inquiries = ServiceInquiry.query.order_by(ServiceInquiry.date_submitted.desc()).all()
    return render_template("main.inquiries.html", user=current_user, inquiries=inquiries)


@auth.route("/auth/messages")
@admin_required
def admin_messages():
    from .models import Messages

    raw_msgs = Messages.query.order_by(Messages.date_added.desc()).all()
    accounts_by_id = {a.id: a for a in Account.query.all()}
    msgs = [
        {
            "id": m.id,
            "sender": accounts_by_id[m.sender_id].username if m.sender_id in accounts_by_id else "Visitor",
            "email": accounts_by_id[m.sender_id].email if m.sender_id in accounts_by_id else "",
            "content": m.content,
            "date_added": m.date_added,
            "is_read": m.is_read,
        }
        for m in raw_msgs
    ]
    return render_template("main.messages.html", user=current_user, messages_list=msgs)


@auth.route("/auth/messages/read/<int:msg_id>", methods=["POST"])
@admin_required
def admin_message_read(msg_id):
    from .models import Messages

    m = Messages.query.get(msg_id)
    if m:
        m.is_read = True
        db.session.commit()
        flash("Message marked as read.", "success")
    return redirect("/auth/messages")


@auth.route("/auth/messages/delete/<int:msg_id>", methods=["POST"])
@admin_required
def admin_message_delete(msg_id):
    from .models import Messages

    m = Messages.query.get(msg_id)
    if m:
        db.session.delete(m)
        db.session.commit()
        flash("Message deleted.", "success")
    return redirect("/auth/messages")