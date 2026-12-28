from . import db
from flask_login import UserMixin

class Account(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=False)
    email = db.Column(db.String(150), unique=True)
    password = db.Column(db.String(150))
    is_admin = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    date_logged_in = db.Column(db.DateTime(timezone=True), default=db.func.now())
    date_created = db.Column(db.DateTime(timezone=True), default=db.func.now())
    image = db.Column(db.String(150), default= "default.png")
    phone = db.Column(db.String(150), default= "0000000000")
    episodes = db.relationship("Episodes", backref="account", lazy=True)
    # Define any additional fields or relationships as needed

class Episodes(db.Model):
    __tablename__ = "episodes"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date_added = db.Column(db.DateTime, default=db.func.now())
    link = db.Column(db.String(150), nullable=False)
    embed_link = db.Column(db.String(150), nullable=False)
    image = db.Column(db.String(150), default="default.png")
    uploaded_by = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=False)
    
class Comments(db.Model):
    __tablename__ = "comments"
    id = db.Column(db.Integer, primary_key=True)
    episode_id = db.Column(db.Integer, db.ForeignKey("episodes.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=False)
    content = db.Column(db.Text, nullable=False)
    date_added = db.Column(db.DateTime, nullable=False,default=db.func.now())

class Podmerch(db.Model):
    __tablename__ = "podmerch"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    sizes = db.Column(db.Text, nullable=False)
    care_label = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    date_added = db.Column(db.DateTime, nullable=False,default=db.func.now())
    is_active = db.Column(db.Boolean, default=True)
    uploaded_by = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=False)

    # Define any additional fields or relationships as needed

class image(db.Model):
    __tablename__ = "images"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    foldername = db.Column(db.Text, nullable=False)
    podmerch_Id = db.Column(db.Integer, db.ForeignKey("podmerch.id"), nullable=False)
    


class Reviews(db.Model):
    
    __tablename__ = "reviews"
    id = db.Column(db.Integer, primary_key=True)
    episode_id = db.Column(db.Integer, db.ForeignKey("episodes.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=False)
    rating = db.Column(db.Float, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    date_added = db.Column(db.DateTime, nullable=False)
    # Define any additional fields or relationships as needed

class Order(db.Model):
    __tablename__ = "orders"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=False)
    total_price = db.Column(db.Float, nullable=False)
    date_ordered = db.Column(db.DateTime, nullable=False,default=db.func.now())
    status = db.Column(db.String(50), default="Pending")
    # Define any additional fields or relationships as needed
    
class Cart_item(db.Model):
    __tablename__ = "cart"
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    product_type = db.Column(db.Text, nullable=False, default="podmerch")
    product_id = db.Column(db.Integer, nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    size = db.Column(db.Text, nullable=True)
    
class Notifications(db.Model):
    __tablename__ = "notifications"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=False)
    message = db.Column(db.Text, nullable=False)
    type = db.Column(db.Text, nullable=False, default="podcast")
    date_added = db.Column(db.DateTime, default=db.func.now())
    is_read = db.Column(db.Boolean, default=False)
    # Define any additional fields or relationships as needed
    
class TheTeam(db.Model):
    __tablename__= "team"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150))
    surname = db.Column(db.String(150))
    position = db.Column(db.Text, nullable=False)
    biography = db.Column(db.Text, nullable=True)
    image = db.Column(db.String(150), default="default.png")
    # user_id = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=False)
    
    
class Article(db.Model):
        __tablename__ = "articles"
        id = db.Column(db.Integer, primary_key=True)
        title = db.Column(db.String(150), nullable=False)
        sub_title = db.Column(db.String(150), nullable=False)
        content = db.Column(db.Text, nullable=False)
        category = db.Column(db.String(150), nullable=False)
        author_id = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=False)
        author_name = db.Column(db.String(120), nullable=True)
        date_published = db.Column(db.DateTime, default=db.func.now())
        is_published = db.Column(db.Boolean, default=False)
        image = db.Column(db.String(150), default="default.png")
        
        # Define any additional fields or relationships as needed
        
class ArticleComments(db.Model):
        __tablename__ = "article_comments"
        id = db.Column(db.Integer, primary_key=True)
        article_id = db.Column(db.Integer, db.ForeignKey("articles.id"), nullable=False)
        user_id = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=True)
        content = db.Column(db.Text, nullable=False)
        date_added = db.Column(db.DateTime, nullable=False,default=db.func.now())
        # Define any additional fields or relationships as needed
        
class ArticleLikes(db.Model):
        __tablename__ = "article_likes"
        id = db.Column(db.Integer, primary_key=True)
        article_id = db.Column(db.Integer, db.ForeignKey("articles.id"), nullable=False)
        user_id = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=False)
        date_added = db.Column(db.DateTime, nullable=False,default=db.func.now())
        # Define any additional fields or relationships as needed        
        
class Messages(db.Model):
        __tablename__ = "messages"
        id = db.Column(db.Integer, primary_key=True)
        sender_id = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=True)
        receiver_id = db.Column(db.Integer, db.ForeignKey("account.id"), nullable=True)
        content = db.Column(db.Text, nullable=False)
        date_added = db.Column(db.DateTime, nullable=False,default=db.func.now())
        is_read = db.Column(db.Boolean, default=False)
        # Define any additional fields or relationships as needed


class Event(db.Model):
    __tablename__ = "events"
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(180), nullable=False)
    subtitle = db.Column(db.String(240), nullable=True)
    category = db.Column(db.String(80), nullable=False, default="Summit")
    description = db.Column(db.Text, nullable=False)
    event_date = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(180), nullable=False)
    price = db.Column(db.String(60), nullable=False, default="Free")
    status = db.Column(db.String(40), nullable=False, default="Upcoming")
    image = db.Column(db.String(180), nullable=False, default="contactTeam.jpg")
    is_featured = db.Column(db.Boolean, default=False)
    date_created = db.Column(db.DateTime, default=db.func.now())


class EventRegistration(db.Model):
    __tablename__ = "event_registrations"
    id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(60), nullable=True)
    organization = db.Column(db.String(150), nullable=True)
    date_registered = db.Column(db.DateTime, default=db.func.now())


class PodAIWaitlist(db.Model):
    __tablename__ = "podai_waitlist"
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False, unique=True)
    role = db.Column(db.String(100), nullable=False, default="Medical Student")
    interest = db.Column(db.Text, nullable=True)
    date_joined = db.Column(db.DateTime, default=db.func.now())


class TicketBooking(db.Model):
    __tablename__ = "ticket_bookings"
    id = db.Column(db.Integer, primary_key=True)
    ticket_code = db.Column(db.String(40), unique=True, nullable=False)
    event_id = db.Column(db.Integer, db.ForeignKey("events.id"), nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(60), nullable=False)
    tier = db.Column(db.String(60), nullable=False, default="General")
    quantity = db.Column(db.Integer, nullable=False, default=1)
    unit_price = db.Column(db.Float, nullable=False, default=0.0)
    total_price = db.Column(db.Float, nullable=False, default=0.0)
    status = db.Column(db.String(40), nullable=False, default="Reserved")
    date_booked = db.Column(db.DateTime, default=db.func.now())


class ServiceInquiry(db.Model):
    __tablename__ = "service_inquiries"
    id = db.Column(db.Integer, primary_key=True)
    division = db.Column(db.String(80), nullable=False)
    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(60), nullable=True)
    organization = db.Column(db.String(150), nullable=True)
    topic = db.Column(db.String(200), nullable=True)
    details = db.Column(db.Text, nullable=False)
    date_submitted = db.Column(db.DateTime, default=db.func.now())


class OrderDetail(db.Model):
    __tablename__ = "order_details"
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("orders.id"), nullable=False)
    order_ref = db.Column(db.String(40), unique=True, nullable=False)
    customer_name = db.Column(db.String(150), nullable=False)
    customer_email = db.Column(db.String(150), nullable=False)
    customer_phone = db.Column(db.String(60), nullable=False)
    delivery_method = db.Column(db.String(80), nullable=False, default="Harare Pickup")
    delivery_address = db.Column(db.String(240), nullable=True)
    notes = db.Column(db.Text, nullable=True)


class TicketMeta(db.Model):
    __tablename__ = "ticket_meta"
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(
        db.Integer,
        db.ForeignKey("ticket_bookings.id", ondelete="CASCADE"),
        nullable=False,
    )
    payment_method = db.Column(db.String(60), nullable=False, default="EcoCash")
    promo_code = db.Column(db.String(40), nullable=True)
    discount_amount = db.Column(db.Float, nullable=False, default=0.0)
    payment_ref = db.Column(db.String(120), nullable=True)
    pop_image = db.Column(db.String(240), nullable=True)

