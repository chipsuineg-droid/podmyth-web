from flask import Blueprint, render_template, request, flash, redirect, url_for, session
from flask_login import current_user
from . import db, create_app

views = Blueprint("views", __name__)

@views.route("/")
def home():
   return render_template("index.html", user=current_user)

@views.route("/home")
def homepage():
   return render_template("index.html")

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
    episodes = {'latest':[]}
    for episode in latest_episodes:
        if i == 1:
            episodes['latest']= [episode.title, episode.description, episode.image, episode.link, episode.id]
        elif i > 1:
            episodes[f'episode {i-1}'] = [episode.title, episode.description, episode.image, episode.link, episode.id]
        i += 1
    return render_template("podcast.html", episodes=episodes, latest=episodes['latest'])

@views.route("/podcast/episodes")
def viewAll():
    from .models import Episodes
    page = request.args.get('page', 1, type=int)  # Get current page from request
    per_page = 8  # Number of episodes per page
    episodes = Episodes.query.paginate(page=page, per_page=per_page)
    wherefrom = "views.viewAll"

    return render_template("podcast.episodes.html", episodes=episodes, wherefrom=wherefrom)

@views.route("/podcast/episodes/find", methods=["GET","POST"])
def findEpisode():
    if request.method == "POST":
        from .models import Episodes
        from sqlalchemy import or_
        title = request.form.get("title").strip()
        page = request.args.get('page', 1, type=int)
        per_page = 8  # Adjust the number of items per page as needed
        print(title)
        episodes = Episodes.query.filter(or_(
            Episodes.title.like(f"%{title}%"),
            Episodes.description.like(f"%{title}%")
        )).paginate(page=page, per_page=per_page)
        wherefrom = "views.viewAll"
        if episodes.items:
            return render_template("podcast.episodes.html", episodes=episodes, wherefrom=wherefrom, title=title)
        else:
            flash("Episode with title or description was not found", "error")
            return render_template("podcast.episodes.html")
    
@views.route("/review/addcomment/<id>")
def commentMenu(id):
    from .models import Episodes, Comments, Account
    from .controller.comment import Comment
    from datetime import datetime
    page = request.args.get('page', 1, type=int)
    per_page = 4  # Adjust the number of items per page as needed
    Pages = Comments.query.filter(Comments.episode_id.like(id)).paginate(page=page, per_page=per_page)
    comments = []
    for comment in Pages.items:
        account = Account.query.filter_by(id=comment.user_id).first()
        image = "default.png"
        name = "Unknown"
        if account:
            image = account.image
            name = account.username
        comments.append(Comment(image=image, name=name,comment=comment.content, date=comment.date_added))

    episode = Episodes.query.filter_by(id=id).first()
    return render_template("review.comment.html", episode=episode, comments=comments, pages = Pages)

@views.route("/review/addcomment/new/<id>", methods=["GET","POST"])
def addcomment(id):
    if request.method == "POST" or request.method == "GET":
        email = request.form.get("email", "").strip()
        comment_message = request.form.get("comment", "").strip()
        if not email:
            flash("Please provide your email.", "error")
            return redirect(f"/review/addcomment/{id}")
        
        import re
        email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        if not re.match(email_regex, email):
            flash("Invalid email", "error")
            return redirect(f"/review/addcomment/{id}")
        
        if not comment_message:
            flash("Comment cannot be empty.", "error")
            return redirect(f"/review/addcomment/{id}")
        
        from .models import Account, Comments
        account = Account.query.filter_by(email=email).first()

        if account:
            user_id = account.id
        else:
            user_id = 0
        db.session.add(Comments(user_id = user_id,episode_id = id,content = comment_message))
        db.session.commit()
        # Save the comment in a database or process it here
        flash("Comment submitted successfully!", "success")
        return redirect(f"/review/addcomment/{id}")

@views.route("/podmerch")
def podmerch():
    from .models import Podmerch
    from .models import image
    from .controller.podmerch import Product
    merchandise = Podmerch.query.all()
    products=  []
    prod = []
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
        prod.append(Product(merch.id,merch.name, merch.price,merch.sizes,merch.description, merch.care_label,imglist[0],imglist,foldername))
    
        products.append({'name': merch.name, 'price': merch.price, 'image': imglist[0], 'link':merch.id, 'folder':foldername + "/"})
        
    return render_template("podmerch.html", products=products)

@views.route("/podmerch/product/<id>")
def podmerchProduct(id):
    from .models import Podmerch
    from .models import image
    from .controller.podmerch import Product
    
    from sqlalchemy import or_
    merch = Podmerch.query.filter_by(id=id).first()
    merchandise = merch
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
    prod = Product(merch.id,merch.name, merch.price,merch.sizes,merch.description, merch.care_label,imglist[0],imglist,foldername)
    products=  []
    # Fetch similar products based on a shared attribute, e.g., name or price range
    similar_products = Podmerch.query.filter(
        or_(
            Podmerch.name.like(f"%{merchandise.name}%"),
            Podmerch.price.between(merchandise.price * 0.8, merchandise.price * 1.2)  # Price range filter
        ),
        Podmerch.id != id  # Exclude the current product
    ).limit(4).all()

    for similar in similar_products:
        images = image.query.filter_by(podmerch_Id=similar.id).all()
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
        products.append({'name': similar.name, 'price': similar.price, 'image': imglist[0], 'link': similar.id, 'folder': foldername + "/"})
    

    return render_template("podmerch.product.html",merchandise = prod, products=products)
    
@views.route("/podtech")
def podtech():
    return render_template("podtech.html")

@views.route("/podmercht/product/find", methods=["GET","POST"])
def findProduct():
    if request.method == "POST":
        from .models import Podmerch, image
        from sqlalchemy import or_
        name = request.form.get("title").strip()
        page = request.args.get('page', 1, type=int)
        per_page = 8  # Adjust the number of items per page as needed
        merchandise = Podmerch.query.filter(or_(
            Podmerch.name.like(f"{name}%"),
            Podmerch.description.like(f"%{name}%")
        )).paginate(page=page, per_page=per_page)
        wherefrom = "views.podmerch"
        if merchandise.items:
            products=  []
            for merch in merchandise.items:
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
                products.append({'name': merch.name, 'price': merch.price, 'image': imglist[0], 'link': merch.id, 'folder': foldername + "/"})
            print(products)
            return render_template("podmerch.html", products=products, wherefrom=wherefrom, merchandise=merchandise) 
        else:
            flash("Product with name or description was not found", "error")
            return render_template("podmerch.html", wherefrom=wherefrom) 

@views.route('/podmerch/add_to_cart/<id>', methods=['POST'])
def add_to_cart(id):
    if request.method == "POST":
        sizes = request.form.get("size").strip()
        quantity = request.form.get("quantity").strip()
        from .models import Podmerch
        merch = Podmerch.query.get(id)
        total = 0
        if merch:
            product= {}
            products = []
            if "cart" not in session:
                session["cart"] = {"Products":[]}
                session["cart"] = {"total":0}
            else:
                products = session["cart"]["Products"]
                
            product["id"] = id
            product["name"] = merch.name
            product["sizes"] = sizes
            product["qnty"] = quantity
            product["price"] = merch.price
            total = int(quantity) * merch.price
            
            products.append(product)
            
            session["cart"]["total"] += total
            session["cart"]["Products"]= products
            session.modified = True  # Ensure session updates
    
    return redirect(f"/podmerch/product/{id}")

@views.route("/podmerch/clear_cart")
def clearPodmerchCart():
    session.pop("cart", None)
    return redirect("/podmerch")

@views.route("/podmerch/order")
def podmerchOrder():
    return render_template("podmerch.order.html")

@views.route("/podmerch/order/submit", methods=["POST"])
def customer_info():
    if request.method == "POST":
        name = request.form.get("name").strip()
        email = request.form.get("email").strip()
        phone = request.form.get("phone").strip()

        from .models import Account, Order, Cart_item, Notifications
        user = Account.query.filter((Account.email == email)).first()
        if user:
            message = ""
            # Create the order and commit it first to get the order ID
            newOrder = Order(user_id=user.id, total_price=session["cart"]["total"])
            db.session.add(newOrder)
            db.session.commit()  # Commit now so newOrder.id is assigned

            for product in session["cart"]["Products"]:
                message += f"Name: {product['name']} Quantity: {product['qnty']} Sizes: {product['sizes']}\n"
                newitem = Cart_item(order_id=newOrder.id, product_id=product["id"], quantity=product["qnty"], size=product["sizes"]) 
                db.session.add(newitem)

            db.session.commit()  # Commit cart items after adding them

            whatsapp_message = f"Hello, my name is {name}. I ordered: {message.strip()}."
            whatsapp_link = f"https://wa.me/+263786467061?text={whatsapp_message}"
            session["link"] = whatsapp_link
            return render_template("podmerch.order.html", whatsapp_link=whatsapp_link) 
        else:
            flash("Email is not registered. Please sign up before placing an order.", "user-not-found")
            return render_template("podmerch.order.html", whatsapp_link=None) 

    return render_template("podmerch.order.html", whatsapp_link=None)

@views.route("/podmerch/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        from .models import Account
        import re
        from werkzeug.security import generate_password_hash, check_password_hash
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
            flash("Invalid email address.","error")
        elif len(password) < 6:
            flash("Password must be at least 8 characters long.", "error")
        elif password != confirm_password:
            flash("Passwords do not match.", "error")
        elif not re.match(phone_regex, phone) and not re.match(pattern, phone) :
           flash("Invalid phone.", "error")
        else:
            # Check if username or email already exists in the database
            existing_user = Account.query.filter((Account.email == email)).first()
            if existing_user:
                flash("email already exists.", "error")
            else:
                # Hash the password and create a new user
                hashed_password = generate_password_hash(password, method="pbkdf2:sha256", salt_length=16)
                new_user = Account(username=username, email=email, password=hashed_password, phone=phone)
                db.session.add(new_user)
                db.session.commit()
                flash("User account created. To view Order status after completing ordering sign in using these details.", "success")
            
        # Here you would typically save the user to the database
    return render_template("podmerch.order.html", whatsapp_link=None)

@views.route("/podmerch/order/complete")
def completeOrder():
    session.pop("cart", None)
    session.pop("link", None)
    return redirect("/podmerch")


@views.route("/podarticles")
def podarticles():
    return render_template("podarticles.html")

@views.route("/podarticles/<category>")
def podarticles_category(category):
    from .models import Article
    page = request.args.get('page', 1, type=int)  # Get current page from request
    per_page = 8  # Number of articles per page
    # Fetch articles based on the category
    articles_prev = Article.query.filter(Article.category.like(f"{category}%")).paginate(page=page, per_page=per_page)
    articles_prev.items.sort(key=lambda x: x.date_published, reverse=True)
    wherefrom = "views.podarticles_category"   
    articles = []
    for article in articles_prev:
        from .controller.article import ArticlePatch
        # Patch the article data so that it can be used in the template
        print(article.id)
        articles.append(ArticlePatch(article.id, article.title, article.content, article.image, article.date_published, category))
   
    return render_template("podarticles.category.html", articles=articles, wherefrom=wherefrom, pages=articles_prev, category=category)

@views.route("/podarticles/<category>/<id>")
def podarticles_article(category, id):
    from .models import Article, ArticleComments
    
    article = Article.query.filter_by(id=id).first()
    comments_prev = ArticleComments.query.filter_by(article_id=id).all()
    from .controller.comment import Comment
    from .models import Account
    writer = Account.query.filter_by(id=article.author_id).first()
    writer = writer.username if writer else "Unknown"
    comments = []
    for comment in comments_prev:
        from .models import Account
        account = Account.query.filter_by(id=comment.user_id).first()
        image = "default.png"
        name = "Unknown"
        if account:
            image = account.image
            name = account.username
        comments.append(Comment(image=image, name=name, comment=comment.content, date=comment.date_added))
    comments = sorted(comments, key=lambda x: x.date, reverse=True)
    return render_template("podarticles.article.html", article=article, comments=comments, category=category, writer=writer)


@views.route("/ourstory")
def ourstory():
    return render_template("ourstory.html")

@views.route("/podarticles/find/article", methods=["POST"])
def findArticle():
    if request.method == "POST":
        from .models import Article
        from werkzeug.utils import secure_filename
        import os
        search = request.form.get("search").strip()
        if not search:
            flash("Search term cannot be empty.", "error")
            return redirect("/podarticles")
        from sqlalchemy import or_
        page = request.args.get('page', 1, type=int)
        per_page = 8
        all_articles = Article.query.filter(or_(Article.title.like(f"%{search}%"), Article.content.like(f"%{search}%"))).paginate(page=page, per_page=per_page)
        all_articles.items.sort(key=lambda x: x.date_published, reverse=True)
        wherefrom = "views.findArticle"
        articles = []
        for article in all_articles:
            from .controller.article import ArticlePatch
            # Patch the article data so that it can be used in the template
            articles.append(ArticlePatch(article.id, article.title, article.content, article.image, article.date_published, search))
    
        return render_template("podarticles.category.html", articles=articles, wherefrom=wherefrom, pages=all_articles, category=search)
    

@views.route("/podarticles/<category>/<id>/addcomment", methods=["POST"])
def podarticles_addcomment(category, id):
    
    if request.method == "POST":
        from .models import ArticleComments
        email = request.form.get("email").strip()
       
        comment = request.form.get("comment").strip()
        if not comment:
            flash("Comment cannot be empty.", "error")
            return redirect(f"/podarticles/{category}/{id}")
        elif not email:
            flash("Please provide your email.", "error")
            return redirect(f"/podarticles/{category}/{id}")
        import re
        email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
        if not re.match(email_regex, email):
            flash("Invalid email", "error")
            return redirect(f"/podarticles/{category}/{id}")
        
        # Check if the user is authenticated
        # and get their user ID
        from .models import Account
        user = Account.query.filter_by(email=email).first()
        if user:
            user_id = user.id
        else:
            user_id = 0
        
        new_comment = ArticleComments(article_id=id, user_id=user_id, content=comment)
        db.session.add(new_comment)
        db.session.commit()
        flash("Thank you for the comment!", "success")
    
    return redirect(f"/podarticles/{category}/{id}")


@views.route('/like', methods=['POST'])
def like_post():
    from .models import ArticleLikes
    from flask import jsonify
    data = request.json
    post_id = data.get('post_id')
    likes={}

    return jsonify(success=True, likes=likes[post_id])

@views.route('/getImages')
def getImages():
    import os
    from os import listdir
    from os.path import isfile, join
    from flask import jsonify
    image_list = []
    web_root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    folder_path = os.path.join(os.getcwd(), web_root_dir+"/podmyth/static", "slides")
    try:
        # List all files in the specified folder
        files = [f for f in listdir(folder_path) if isfile(join(folder_path, f))]
        # Filter out only image files (you can adjust the extensions as needed)
        image_list = [f for f in files if f.lower().endswith(('.png', '.jpg', '.jpeg', '.gif'))]
    except Exception as e:
        print(f"Error accessing folder: {e}")
    
    return jsonify(images=image_list)

@views.route('/getTrends')
def get_latest_episodes():
    # Fetch the latest 3 episodes from a hypothetical database or API
    from .models import Episodes  # Assuming you have an Episode model
    from flask import jsonify
    latest_episodes = Episodes.query.order_by(Episodes.date_added.desc()).limit(3).all()
    i = 1
    episodes = []
    for episode in latest_episodes:
        episodes.append({"title":episode.title, "description":episode.description, "image":episode.image, "link":episode.link,"id" :episode.id})
       
    # fetch the trending podmerch
    from .models import Podmerch, image
    from .controller.podmerch import Product
    from sqlalchemy import func, desc
    from .models import Cart_item
    merchandise = Podmerch.query.all()
        # Get product IDs with the most orders (top 4)
    top_products = (
            Cart_item.query
            .with_entities(Cart_item.product_id, func.count(Cart_item.id).label('order_count'))
            .group_by(Cart_item.product_id)
            .order_by(desc('order_count'))
            .limit(4)
            .all()
        )
    # Fetch the actual Podmerch objects for these IDs
    top_product_ids = [prod.product_id for prod in top_products]
    merchandise = Podmerch.query.filter(Podmerch.id.in_(top_product_ids)).all()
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
        products.append({"description":merch.description,'name': merch.name, 'price': merch.price, 'image': imglist[0], 'id': merch.id, 'folder':foldername + "/"})
   
    return jsonify(episodes=episodes, products=products)

