import os
import re
from os import path
from flask import Flask, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from .controller.team import Team

db = SQLAlchemy()
DB_NAME = "Podmyth.db"


def create_app():
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get(
        "SECRET_KEY", "podmyth-dev-secret-key-change-in-prod"
    )
    app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_NAME}"
    db.init_app(app)

    from .views import views
    from .auth import auth
    from .client import client

    app.register_blueprint(views, url_prefix="/")
    app.register_blueprint(auth, url_prefix="/")
    app.register_blueprint(client, url_prefix="/")

    from .models import Account, Event

    try:
        CreateDB(app)
    except Exception as e:
        print(f"Error creating database: {e}")

    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = "views.home"

    @app.context_processor
    def _inject_admin_counts():
        from flask import request as _req
        from flask_login import current_user as _cu
        if not (_req.path or "").startswith("/auth"):
            return {}
        try:
            if not (_cu.is_authenticated and getattr(_cu, "is_admin", False)):
                return {}
            from .models import TicketBooking, ServiceInquiry, Messages, Order
            return {
                "admin_counts": {
                    "pending_tickets": TicketBooking.query.filter_by(status="Pending Verification").count(),
                    "inquiries": ServiceInquiry.query.count(),
                    "unread_messages": Messages.query.filter_by(is_read=False).count(),
                    "orders": Order.query.count(),
                }
            }
        except Exception:
            return {}

    @app.before_request
    def _track_site_visitor():
        import json
        from datetime import date
        from flask import request as _req

        if _req.method != "GET":
            return
        p = _req.path or "/"
        if p.startswith("/static/") or p.startswith("/auth/") or p == "/favicon.ico":
            return
        stats_path = path.join(app.instance_path, "site_stats.json")
        try:
            os.makedirs(app.instance_path, exist_ok=True)
            data = {"total_views": 0, "unique_visitors": 0, "daily": {}}
            if path.exists(stats_path):
                with open(stats_path, "r", encoding="utf-8") as f:
                    loaded = json.load(f)
                    if isinstance(loaded, dict):
                        data.update(loaded)
            data["total_views"] = int(data.get("total_views", 0)) + 1
            today_key = date.today().isoformat()
            daily = data.get("daily") or {}
            daily[today_key] = int(daily.get(today_key, 0)) + 1
            data["daily"] = daily
            if not session.get("_pm_v"):
                session["_pm_v"] = 1
                data["unique_visitors"] = int(data.get("unique_visitors", 0)) + 1
            with open(stats_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
        except Exception:
            pass

    def truncate_words(s, num_words):
        if not s:
            return ""
        words = re.findall(r"\S+", str(s))
        if len(words) <= num_words:
            return str(s)
        return " ".join(words[:num_words]) + "..."

    def episode_thumb_src(img_value):
        if not img_value:
            return "/static/img/contactTeam.jpg"
        val = str(img_value).strip()
        if val.startswith("http://") or val.startswith("https://"):
            return val
        return f"/static/thumbnails/{val}"

    def event_img_src(img_value):
        if not img_value:
            return "/static/img/team.jpg"
        val = str(img_value).strip()
        if val.startswith("http://") or val.startswith("https://") or val.startswith("/static/"):
            return val
        return f"/static/img/{val}"

    app.jinja_env.filters["truncatewords"] = truncate_words
    app.jinja_env.filters["episode_thumb"] = episode_thumb_src
    app.jinja_env.filters["event_img"] = event_img_src

    def article_img_src(img_value):
        if not img_value:
            return "/static/img/health.jpg"
        val = str(img_value).strip().replace("\\", "/")
        if val.startswith("http://") or val.startswith("https://") or val.startswith("/static/"):
            return val
        candidates = [
            f"thumbnails/articles/{val}",
            f"thumbnails/{val}",
            f"articles/{val}",
            f"uploads/{val}",
            f"img/{val}",
            val,
        ]
        for rel in candidates:
            full = path.join(app.root_path, "static", rel)
            if path.isfile(full):
                return f"/static/{rel}"
        return "/static/img/health.jpg"

    def article_excerpt_text(content_value, max_words=28):
        import html as _html
        import re as _re

        if not content_value:
            return ""
        txt = str(content_value)
        txt = _re.sub(r"Here is the text styled as an HTML blog post[^.]*\.", " ", txt, flags=_re.IGNORECASE)
        txt = _re.sub(r"```[a-zA-Z]*", "", txt)
        txt = _re.sub(r"<head[\s\S]*?</head>", " ", txt, flags=_re.IGNORECASE)
        txt = _re.sub(r"<style[\s\S]*?</style>", " ", txt, flags=_re.IGNORECASE)
        txt = _re.sub(r"<script[\s\S]*?</script>", " ", txt, flags=_re.IGNORECASE)
        txt = _re.sub(r"/\*[\s\S]*?\*/", " ", txt)
        txt = _re.sub(r"<[^>]+>", " ", txt)
        txt = _html.unescape(txt)
        # Also strip bare CSS blocks saved without <style> tags
        txt = _re.sub(
            r"(?:body|html|h[1-6]|p|ul|ol|li|a|img|div|span|section|article|header|footer|blockquote|\.[a-zA-Z0-9_-]+|#[a-zA-Z0-9_-]+|@media|\*)(?:[\s,.:>+~*a-zA-Z0-9_-]*)\{[^{}]*\}",
            " ",
            txt,
            flags=_re.IGNORECASE,
        )
        txt = _re.sub(r"[#*_`]{1,}", "", txt)
        txt = _re.sub(r"\s+", " ", txt).strip()
        words = txt.split()
        if len(words) > max_words:
            return " ".join(words[:max_words]) + "..."
        return txt

    def article_clean_body_html(content_value):
        import re as _re

        if not content_value:
            return ""
        txt = str(content_value)
        txt = _re.sub(r"```[a-zA-Z]*", "", txt)
        txt = _re.sub(r"<head[\s\S]*?</head>", "", txt, flags=_re.IGNORECASE)
        txt = _re.sub(r"<style[\s\S]*?</style>", "", txt, flags=_re.IGNORECASE)
        txt = _re.sub(r"<script[\s\S]*?</script>", "", txt, flags=_re.IGNORECASE)
        m = _re.search(r"<body[^>]*>([\s\S]*?)</body>", txt, flags=_re.IGNORECASE)
        if m:
            txt = m.group(1)
        txt = _re.sub(r"</?(?:!DOCTYPE|html|body)[^>]*>", "", txt, flags=_re.IGNORECASE)
        txt = _re.sub(
            r"(?:^|\n)\s*(?:body|html|h[1-6]|p|ul|ol|li|a|img|div|span|section|article|header|footer|blockquote|\.[a-zA-Z0-9_-]+|#[a-zA-Z0-9_-]+|@media|\*)(?:[\s,.:>+~*a-zA-Z0-9_-]*)\{[^{}]*\}",
            "",
            txt,
            flags=_re.IGNORECASE,
        )
        return txt.strip()

    app.jinja_env.filters["article_img"] = article_img_src
    app.jinja_env.filters["article_excerpt"] = article_excerpt_text
    app.jinja_env.filters["article_clean_body"] = article_clean_body_html

    @login_manager.user_loader
    def load_user(id):
        return Account.query.get(int(id))

    @app.context_processor
    def inject_global_ui():
        cart = session.get("cart") or {}
        cart_items = cart.get("Products", []) if isinstance(cart, dict) else []
        try:
            cart_total = round(float(cart.get("total", 0)), 2) if isinstance(cart, dict) else 0.0
        except (TypeError, ValueError):
            cart_total = 0.0
        cart_count = 0
        for item in cart_items:
            try:
                cart_count += int(item.get("qnty", 1))
            except (TypeError, ValueError):
                cart_count += 1

        try:
            next_featured_event = (
                Event.query.order_by(Event.is_featured.desc(), Event.id.asc()).first()
            )
        except Exception:
            next_featured_event = None

        from .views import get_top_announcements

        return {
            "cart_items": cart_items,
            "cart_total": cart_total,
            "cart_count": cart_count,
            "next_featured_event": next_featured_event,
            "top_announcements": get_top_announcements(),
        }

    return app


def CreateDB(app):
    db_existed = path.exists("instance/" + DB_NAME)
    if db_existed:
        print("Database exists")

    with app.app_context():
        db.create_all()
        _ensure_ticket_meta_columns(db)
        _ensure_article_columns(db)
        if not db_existed:
            createAdminDefaultAccount(db)
        seed_initial_events(db)
        normalize_event_dashes(db)
        sync_podmyth_youtube_episodes(db)
        seed_tanc_catalog(db)


def normalize_event_dashes(db):
    from .models import Event

    changed = False
    for ev in Event.query.all():
        for attr in ("title", "subtitle", "description", "event_date", "location"):
            val = getattr(ev, attr, None)
            if isinstance(val, str) and ("\u2013" in val or "\u2014" in val):
                setattr(ev, attr, val.replace("\u2013", " to ").replace("\u2014", ", "))
                changed = True
    if changed:
        db.session.commit()


def seed_initial_events(db):
    from .models import Event, EventRegistration, TicketBooking, TicketMeta

    legacy_fake_titles = {
        "PodMyth Health Innovation Hackathon 2026",
        "PodGuide Mentorship & Careers Summit",
        "PodMyth Live: AI, Genetics & The Future of Medicine",
        "PodDonations Community Health Outreach",
        "Harare Community Health Outreach",
        "PodMyth Medical Walkathon 2026",
        "Harare Health Half Marathon",
        "PodMyth Annual Medical Gala Dinner",
        "Nyanga Medical Wellness Camp and Hike",
    }

    fake_events = Event.query.filter(Event.title.in_(legacy_fake_titles)).all()
    if fake_events:
        fake_ids = [ev.id for ev in fake_events]
        fake_bookings = TicketBooking.query.filter(TicketBooking.event_id.in_(fake_ids)).all()
        if fake_bookings:
            fake_booking_ids = [b.id for b in fake_bookings]
            TicketMeta.query.filter(TicketMeta.booking_id.in_(fake_booking_ids)).delete(
                synchronize_session=False
            )
            TicketBooking.query.filter(TicketBooking.event_id.in_(fake_ids)).delete(
                synchronize_session=False
            )
        EventRegistration.query.filter(EventRegistration.event_id.in_(fake_ids)).delete(
            synchronize_session=False
        )
        Event.query.filter(Event.id.in_(fake_ids)).delete(synchronize_session=False)
        db.session.commit()

    real_events = [
        {
            "title": "Soup Kitchen",
            "subtitle": "Cooking and feeding street children. Free to volunteer, attend, and donate.",
            "category": "Outreach",
            "description": (
                "Join us on the first Saturday of January as we cook and serve warm nutritious meals "
                "for street children in Harare. Attendance is completely free. Come ready to cook, "
                "serve, volunteer your time, or bring food ingredients and donations."
            ),
            "event_date": "Saturday, January 2, 2027",
            "location": "Harare CBD, Zimbabwe",
            "price": "Free",
            "status": "Volunteers Open",
            "image": "https://images.unsplash.com/photo-1694286068611-d0c24cbc2cd5?fm=jpg&q=80&w=1600&auto=format&fit=crop",
            "is_featured": True,
        },
        {
            "title": "Investing on the Zimbabwe Stock Exchange Coffee Date",
            "subtitle": "Mid-January Saturday morning coffee session on local equities and investing.",
            "category": "Coffee",
            "description": (
                "Spend a Saturday morning at Eight2Five Hub learning how to invest on the Zimbabwe Stock "
                "Exchange over fresh coffee. Built for young clinicians, students, and professionals "
                "exploring practical wealth-building habits. Your investment is $10."
            ),
            "event_date": "Saturday, January 16, 2027",
            "location": "Eight2Five Hub, Harare",
            "price": "$10",
            "status": "Tickets Open",
            "image": "https://eight2five.africa/wp-content/uploads/2020/05/80940d60-c8de-4e8c-b7f6-4ff7bf832a9b.jpg",
            "is_featured": False,
        },
        {
            "title": "Hike for a Purpose",
            "subtitle": "Guided April community hike for wellness, fellowship, and outreach impact.",
            "category": "Camp & Hike",
            "description": (
                "Join Hike for a Purpose in April for an outdoor mountain trail experience uniting "
                "fitness, community connection, and social impact. Exact April dates and departure details "
                "will be shared directly with registered hikers ahead of the trip. Fee is $50."
            ),
            "event_date": "April 2027 (Dates TBA)",
            "location": "Zimbabwe Highlands Trail (Venue TBA)",
            "price": "$50",
            "status": "Registration Open",
            "image": "https://images.unsplash.com/photo-1642085732613-9d83870d35b6?fm=jpg&q=80&w=1600&auto=format&fit=crop",
            "is_featured": False,
        },
    ]

    existing_by_title = {ev.title: ev for ev in Event.query.all()}
    changed = False
    for spec in real_events:
        ev = existing_by_title.get(spec["title"])
        if ev:
            for field, val in spec.items():
                if getattr(ev, field) != val:
                    setattr(ev, field, val)
                    changed = True
        else:
            db.session.add(Event(**spec))
            changed = True
    if changed:
        db.session.commit()


def sync_podmyth_youtube_episodes(db):
    from .models import Episodes, Account

    uploader = Account.query.filter_by(is_admin=True).first() or Account.query.first()
    uploader_id = uploader.id if uploader else 1

    # Clean up corrupted or messy titles from older YouTube scrapes if present
    changed = False
    for ep in Episodes.query.all():
        if ep.title and "Skip navigation" in ep.title:
            ep.title = "The Rise Of Superbugs: Why Superbugs Could Be More Dangerous Than We Think"
            changed = True
        if ep.title and "(EP1) Y-ikes!" in ep.title:
            ep.title = "Y-ikes! Sex Determination, Genes and Chromosomes Demystified"
            changed = True

    existing_ids = set()
    for ep in Episodes.query.all():
        for field in (ep.embed_link or "", ep.link or ""):
            match = re.search(r"([A-Za-z0-9_-]{11})", field)
            if match:
                existing_ids.add(match.group(1))
            if "x92YiSQfKWo" in field:
                existing_ids.add("x92YiSQfKWo")
            if "YRPcnT_ycFI" in field:
                existing_ids.add("YRPcnT_ycFI")

    verified_episodes = [
        {
            "vid": "8yXrQS0pCs4",
            "title": "I Was Diagnosed With Diabetes At 9 Years: Here Is My Story",
            "description": (
                "A candid conversation about being diagnosed with Type 1 diabetes at age 9, "
                "daily glucose management, and clearing misconceptions around living with diabetes."
            ),
            "link": "https://www.youtube.com/watch?v=8yXrQS0pCs4",
            "embed_link": "8yXrQS0pCs4",
            "image": "https://i.ytimg.com/vi/8yXrQS0pCs4/hqdefault.jpg",
        },
        {
            "vid": "0aaGJolXXrA",
            "title": "Blood Pressure (BP) Is Not A Disease: Here Is The Truth",
            "description": (
                "Clarifying what blood pressure numbers actually measure, why blood pressure "
                "itself is not a disease, and how hypertension is accurately diagnosed and managed."
            ),
            "link": "https://www.youtube.com/watch?v=0aaGJolXXrA",
            "embed_link": "0aaGJolXXrA",
            "image": "https://i.ytimg.com/vi/0aaGJolXXrA/hqdefault.jpg",
        },
        {
            "vid": "hUGA7djWPL0",
            "title": "Instead of Instagramming Them, Mammogram Them: A True Survivor's Story",
            "description": (
                "A breast cancer survivor shares her story, emphasizing early detection, "
                "clinical screening, and why timely mammograms save lives."
            ),
            "link": "https://www.youtube.com/watch?v=hUGA7djWPL0",
            "embed_link": "hUGA7djWPL0",
            "image": "https://i.ytimg.com/vi/hUGA7djWPL0/hqdefault.jpg",
        },
        {
            "vid": "dn6EVBlEQ5Q",
            "title": "Kutorwa Mvura Yekumusana Kunouraya? Lumbar Puncture Fears Demystified",
            "description": (
                "Episode 3 featuring Dr. Anesuishe Gatsi addresses widespread community fears "
                "around lumbar puncture procedures and separates clinical fact from myth."
            ),
            "link": "https://www.youtube.com/watch?v=dn6EVBlEQ5Q",
            "embed_link": "dn6EVBlEQ5Q",
            "image": "https://i.ytimg.com/vi/dn6EVBlEQ5Q/hqdefault.jpg",
        },
        {
            "vid": "YRPcnT_ycFI",
            "title": "The Rise Of Superbugs: Why Superbugs Could Be More Dangerous Than We Think",
            "description": (
                "Episode 2 explores antimicrobial resistance (AMR), antibiotic stewardship, "
                "and why drug-resistant infections pose a growing global health challenge."
            ),
            "link": "https://www.youtube.com/watch?v=YRPcnT_ycFI",
            "embed_link": "YRPcnT_ycFI",
            "image": "https://i.ytimg.com/vi/YRPcnT_ycFI/hqdefault.jpg",
        },
        {
            "vid": "x92YiSQfKWo",
            "title": "Y-ikes! Sex Determination, Genes and Chromosomes Demystified",
            "description": (
                "Episode 1 breaks down genetics, chromosomes, and biological sex determination "
                "while addressing gender-based misconceptions with clear medical science."
            ),
            "link": "https://www.youtube.com/watch?v=x92YiSQfKWo",
            "embed_link": "x92YiSQfKWo",
            "image": "https://i.ytimg.com/vi/x92YiSQfKWo/hqdefault.jpg",
        },
    ]

    for item in verified_episodes:
        if item["vid"] not in existing_ids:
            db.session.add(
                Episodes(
                    title=item["title"],
                    description=item["description"],
                    link=item["link"],
                    embed_link=item["embed_link"],
                    image=item["image"],
                    uploaded_by=uploader_id,
                )
            )
            changed = True

    if changed:
        db.session.commit()


def seed_tanc_catalog(db):
    from .models import Podmerch, image, Account
    from .tanc_catalog import TANC_CATALOG_PRODUCTS

    uploader = Account.query.filter_by(is_admin=True).first() or Account.query.first()
    uploader_id = uploader.id if uploader else 1

    existing_by_name = {p.name: p for p in Podmerch.query.all()}

    if "TANC Tailored Clinical Lab Coat" in existing_by_name:
        legacy_coat = Podmerch.query.filter_by(name="Lab Coat", price=9.99).first()
        if legacy_coat and legacy_coat.is_active:
            legacy_coat.is_active = False

    changed = False
    for item in TANC_CATALOG_PRODUCTS:
        merch = existing_by_name.get(item["name"])
        if merch:
            if not merch.is_active:
                merch.is_active = True
                changed = True
            for field in ("price", "sizes", "description", "care_label"):
                if getattr(merch, field) != item[field]:
                    setattr(merch, field, item[field])
                    changed = True
            first_img = image.query.filter_by(podmerch_Id=merch.id).first()
            if first_img and first_img.name != item["image_url"]:
                first_img.name = item["image_url"]
                first_img.foldername = "external"
                changed = True
            elif not first_img:
                db.session.add(
                    image(
                        name=item["image_url"],
                        foldername="external",
                        podmerch_Id=merch.id,
                    )
                )
                changed = True
        else:
            merch = Podmerch(
                name=item["name"],
                price=item["price"],
                sizes=item["sizes"],
                description=item["description"],
                care_label=item["care_label"],
                uploaded_by=uploader_id,
                is_active=True,
            )
            db.session.add(merch)
            db.session.flush()
            db.session.add(
                image(
                    name=item["image_url"],
                    foldername="external",
                    podmerch_Id=merch.id,
                )
            )
            changed = True

    if changed:
        db.session.commit()


def _ensure_article_columns(db):
    """Safely add author_name column to articles if upgrading an existing DB."""
    from sqlalchemy import text

    try:
        rows = db.session.execute(text("PRAGMA table_info(articles)")).fetchall()
        cols = {row[1] for row in rows}
        if "author_name" not in cols:
            db.session.execute(text("ALTER TABLE articles ADD COLUMN author_name VARCHAR(120)"))
        db.session.commit()
    except Exception:
        db.session.rollback()


def _ensure_ticket_meta_columns(db):
    """Safely add payment_ref and pop_image columns to ticket_meta if upgrading an existing DB."""
    from sqlalchemy import text

    try:
        rows = db.session.execute(text("PRAGMA table_info(ticket_meta)")).fetchall()
        cols = {row[1] for row in rows}
        if "payment_ref" not in cols:
            db.session.execute(text("ALTER TABLE ticket_meta ADD COLUMN payment_ref VARCHAR(120)"))
        if "pop_image" not in cols:
            db.session.execute(text("ALTER TABLE ticket_meta ADD COLUMN pop_image VARCHAR(240)"))
        db.session.commit()
    except Exception:
        db.session.rollback()


def createAdminDefaultAccount(db):
    from .models import Account, TheTeam
    from werkzeug.security import generate_password_hash

    if path.exists("instance/" + DB_NAME):
        username = "admin"
        email = "admin@podmyth.co.zw"
        password = "admin00"
        hashed_password = generate_password_hash(
            password, method="pbkdf2:sha256", salt_length=16
        )
        new_user = Account(
            username=username, email=email, password=hashed_password, is_admin=True
        )
        team = Team()
        for founder in team.getFounders():
            db.session.add(
                TheTeam(
                    name=founder["name"],
                    surname=founder["surname"],
                    position=founder["position"],
                    biography=founder["bio"],
                    image=founder["image"],
                )
            )
        db.session.add(new_user)
        db.session.commit()
