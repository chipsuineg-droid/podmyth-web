import os
import re
import secrets
from datetime import datetime
from urllib.parse import quote, parse_qs, urlparse
from flask import Blueprint, Response, current_app, render_template, request, flash, redirect, url_for, session, jsonify
from flask_login import current_user
from sqlalchemy import or_, func, desc
from werkzeug.utils import secure_filename
from . import db

views = Blueprint("views", __name__)

EMAIL_REGEX = r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$"
DEFAULT_EVENT_CATEGORIES = [
    "Outreach",
    "Coffee",
    "Camp & Hike",
    "Picnic",
    "Symposium",
    "Conference",
    "Lunch",
    "Walkathon",
    "Marathon",
    "Dinner",
]


def _get_youtube_embed_url(embed_or_link):
    if not embed_or_link:
        return None
    raw = str(embed_or_link).strip()
    if not raw:
        return None

    if "youtube.com/embed/" in raw:
        return raw if raw.startswith("http") else f"https://{raw}"

    if "youtube.com" in raw or "youtu.be" in raw:
        parsed = urlparse(raw if raw.startswith("http") else f"https://{raw}")
        if "youtu.be" in parsed.netloc:
            vid = parsed.path.strip("/").split("/")[0]
            if vid:
                return f"https://www.youtube.com/embed/{vid}"
        if "youtube.com" in parsed.netloc:
            qs = parse_qs(parsed.query)
            if "v" in qs and qs["v"]:
                return f"https://www.youtube.com/embed/{qs['v'][0]}"
            parts = [p for p in parsed.path.split("/") if p]
            if len(parts) >= 2 and parts[0] in ("shorts", "live", "embed"):
                return f"https://www.youtube.com/embed/{parts[1]}"

    # Extract 11-char ID if query string like x92YiSQfKWo?si=...
    vid_part = raw.split("?")[0].strip()
    if re.match(r"^[A-Za-z0-9_-]{6,20}$", vid_part):
        return f"https://www.youtube.com/embed/{vid_part}"

    return None


def _resolve_merch_image_src(foldername, img_name):
    if not img_name or img_name == "default.png":
        return "/static/img/default.png"
    val = str(img_name).strip()
    if val.startswith("http://") or val.startswith("https://") or foldername == "external":
        return val
    if foldername:
        return f"/static/podmerch/{foldername}/{val}"
    return "/static/img/default.png"


from .tanc_catalog import (
    COLOUR_GUIDE_COLLECTIONS,
    STORE_DEPARTMENTS,
    STORE_HERO_SLIDES,
    TANC_CORE_COLORS,
    get_product_meta,
    resolve_color_image,
)
from .tanc_guides import (
    TANC_COMPARATIVE_SIZE_TABLE,
    TANC_CONFIDENCE_CARDS,
    TANC_FAQS,
    TANC_GUIDE_BANNERS,
    TANC_PRICING_GUIDE,
    TANC_SIZE_CHART_GROUPS,
)


def _get_product_meta(product_name):
    return get_product_meta(product_name)


def _build_merch_list(merchandise_records):
    from .models import image

    products = []
    for merch in merchandise_records:
        images = image.query.filter_by(podmerch_Id=merch.id).all()
        foldername = ""
        imglist = ["default.png"]
        for idx, img in enumerate(images):
            if idx == 0:
                foldername = str(img.foldername) if img.foldername else ""
                imglist[0] = img.name
            else:
                imglist.append(img.name)

        primary_img = imglist[0]
        image_src = _resolve_merch_image_src(foldername, primary_img)
        if foldername and foldername != "external" and primary_img != "default.png":
            image_path = f"podmerch/{foldername}/{primary_img}"
        else:
            image_path = "img/default.png"

        meta = _get_product_meta(merch.name)
        image_src = resolve_color_image(merch.name, meta.get("default_color"), image_src)
        color_slugs = ",".join(c["slug"] for c in meta["colors"])
        products.append(
            {
                "id": merch.id,
                "name": merch.name,
                "price": merch.price,
                "sizes": [s.strip() for s in (merch.sizes or "").split(",") if s.strip()],
                "description": merch.description,
                "care_label": merch.care_label,
                "image": primary_img,
                "images": imglist,
                "link": merch.id,
                "folder": f"{foldername}/" if foldername else "",
                "foldername": foldername,
                "image_path": image_path,
                "image_src": image_src,
                "category": meta["category"],
                "department": meta["department"],
                "department_label": meta["department_label"],
                "subcategory": meta["subcategory"],
                "subcategory_slug": meta["subcategory_slug"],
                "collection": meta["collection"],
                "fabric_badge": meta["fabric_badge"],
                "gender_fit": meta["gender_fit"],
                "is_scrub_set": meta["is_scrub_set"],
                "sizing_note": meta["sizing_note"],
                "default_color": meta["default_color"],
                "colors": meta["colors"],
                "color_slugs": color_slugs,
                "supports_embroidery": meta["supports_embroidery"],
            }
        )
    return products


def _parse_base_price(price_str):
    if not price_str:
        return 0.0
    m = re.search(r"(\d+(?:\.\d+)?)", str(price_str))
    return float(m.group(1)) if m else 0.0


def _compute_tier_price(base_price, tier):
    tier_norm = (tier or "Early Bird").strip().lower()
    if "early" in tier_norm:
        return round(base_price, 2)
    if "standard" in tier_norm:
        return round(base_price * 1.5, 2) if base_price > 0 else 15.0
    if "student" in tier_norm:
        return round(base_price * 0.8, 2) if base_price > 0 else 0.0
    if "vip" in tier_norm:
        return round(base_price * 1.5, 2) if base_price > 0 else 15.0
    if "group" in tier_norm:
        return round(base_price * 4.5, 2) if base_price > 0 else 0.0
    return round(base_price, 2)


def _apply_promo_code(subtotal, raw_code):
    code = (raw_code or "").strip().upper()
    if code in ("PODMYTH10", "STUDENT10") and subtotal > 0:
        return code, round(subtotal * 0.10, 2)
    return ("", 0.0)


def _build_event_tiers(base_price):
    if base_price <= 0:
        return [
            {
                "key": "General",
                "label": "Volunteer & Attend",
                "badge": "Free",
                "price": 0.0,
                "summary": "Register to cook, serve, and volunteer with the team on the day.",
                "terms": "Free community registration. Come ready to participate or bring dry food ingredients and donations.",
            },
            {
                "key": "Student",
                "label": "Student Volunteer",
                "badge": "Free",
                "price": 0.0,
                "summary": "For university and medical students volunteering together.",
                "terms": "Free student volunteer registration. Digital pass confirms attendance headcount for kitchen prep.",
            },
            {
                "key": "VIP",
                "label": "Meal Donation Support",
                "badge": "Sponsor Meals",
                "price": 15.0,
                "summary": "Optional $15 contribution toward ingredients, food packs, and cooking supplies.",
                "terms": "100% of your voluntary contribution goes directly toward purchasing ingredients and serving supplies.",
            },
            {
                "key": "Group of 5",
                "label": "Volunteer Group (5)",
                "badge": "Free",
                "price": 0.0,
                "summary": "Register five friends or colleagues cooking and serving together.",
                "terms": "Registers five volunteers under one reference code for arrival coordination.",
            },
        ]

    return [
        {
            "key": "Early Bird",
            "label": "Early Bird",
            "badge": "Early Bird",
            "price": _compute_tier_price(base_price, "Early Bird"),
            "summary": "Early bird event admission with verified digital pass and barcode.",
            "terms": "Personal digital pass delivered after verification. Transferable before check-in. Full refund if organizer cancels.",
        },
        {
            "key": "Standard",
            "label": "Standard",
            "badge": "Standard Fee",
            "price": _compute_tier_price(base_price, "Standard"),
            "summary": "Standard event admission with verified digital pass and barcode.",
            "terms": "Personal digital pass delivered after verification. Transferable before check-in. Full refund if organizer cancels.",
        },
    ]


_MONTH_MAP = {
    "january": 1, "jan": 1,
    "february": 2, "feb": 2,
    "march": 3, "mar": 3,
    "april": 4, "apr": 4,
    "may": 5,
    "june": 6, "jun": 6,
    "july": 7, "jul": 7,
    "august": 8, "aug": 8,
    "september": 9, "sep": 9, "sept": 9,
    "october": 10, "oct": 10,
    "november": 11, "nov": 11,
    "december": 12, "dec": 12,
}


def _parse_event_calendar_info(event):
    raw = (getattr(event, "event_date", "") or "").lower()
    month = 8
    for name, num in _MONTH_MAP.items():
        if re.search(rf"\b{name}\b", raw):
            month = num
            break

    year_m = re.search(r"\b(20\d{2})\b", raw)
    year = int(year_m.group(1)) if year_m else datetime.now().year

    day_nums = re.findall(r"\b([12]?\d|3[01])\b", raw)
    day = int(day_nums[0]) if day_nums else 15
    try:
        dt = datetime(year, month, day, 8, 0, 0)
    except ValueError:
        dt = datetime(year, month, 15, 8, 0, 0)

    countdown_dt = dt
    now_dt = datetime.now()
    while countdown_dt <= now_dt:
        try:
            countdown_dt = countdown_dt.replace(year=countdown_dt.year + 1)
        except ValueError:
            countdown_dt = datetime(countdown_dt.year + 1, month, 28, 8, 0, 0)

    cat_low = (getattr(event, "category", "") or "").lower()
    if "coffee" in cat_low:
        time_label = "9:00 AM to 11:30 AM CAT"
    elif "lunch" in cat_low or "picnic" in cat_low:
        time_label = "12:00 PM to 3:30 PM CAT"
    elif "symposium" in cat_low or "conference" in cat_low:
        time_label = "8:30 AM to 4:30 PM CAT"
    elif "outreach" in cat_low:
        time_label = "8:00 AM to 1:00 PM CAT"
    elif "dinner" in cat_low:
        time_label = "6:00 PM to 10:30 PM CAT"
    elif "camp" in cat_low or "hike" in cat_low:
        time_label = "7:00 AM Departure (Dates TBA)" if "tba" in raw else "7:00 AM to 4:00 PM CAT"
    else:
        time_label = "8:00 AM to 1:00 PM CAT"

    return {
        "year": dt.year,
        "month": dt.month,
        "day": dt.day,
        "date_iso": dt.strftime("%Y-%m-%d"),
        "countdown_iso": countdown_dt.strftime("%Y-%m-%dT%H:%M:%S"),
        "ics_start": countdown_dt.strftime("%Y%m%dT080000"),
        "ics_end": countdown_dt.strftime("%Y%m%dT130000"),
        "time_label": time_label,
        "is_tba": "tba" in raw,
    }


def _build_ticket_barcode_bars(code):
    raw = str(code or "PM-2026-000000")
    bars = []
    x = 8
    # Guard left
    bars.append((x, 2))
    x += 4
    bars.append((x, 2))
    x += 5

    for idx, ch in enumerate(raw):
        val = ord(ch)
        for bit in range(4):
            w = 3 if ((val >> bit) & 1) else 1
            if (idx + bit) % 2 == 0 or w > 1:
                bars.append((x, w))
            x += w + 2

    # Guard right
    bars.append((x, 2))
    x += 4
    bars.append((x, 2))
    return {"width": x + 8, "bars": bars}


@views.route("/")
@views.route("/home")
def home():
    from .models import Episodes, Podmerch, Event, Article

    latest_episodes = Episodes.query.order_by(Episodes.id.desc()).limit(3).all()
    all_active_merch = _build_merch_list(
        Podmerch.query.filter_by(is_active=True).order_by(Podmerch.id.asc()).all()
    )
    hero_product = next(
        (p for p in all_active_merch if "Lily" in p["name"] or "Core Scrub" in p["name"]),
        all_active_merch[0] if all_active_merch else None,
    )
    hero_stethoscope = next(
        (p for p in all_active_merch if "Stethoscope" in p["name"]),
        None,
    )
    signature_names = [
        "TANC Core Scrub Set",
        "TANC LITE Scrub Set",
        "ScrubLab Lily Three Pocket Scrub Top",
        "ScrubLab Cleo Jogger Cargo Pants",
        "ScrubLab Leo Men's Scrub Top",
        "TANC Tailored Clinical Lab Coat",
        "TANC Classic Stainless Steel Stethoscope",
        "Littmann Cardiology IV Stethoscope",
    ]
    by_name = {p["name"]: p for p in all_active_merch}
    featured_products = [by_name[n] for n in signature_names if n in by_name]
    if len(featured_products) < 8:
        for p in all_active_merch:
            if p not in featured_products:
                featured_products.append(p)
            if len(featured_products) >= 8:
                break
    upcoming_events = (
        Event.query.order_by(Event.is_featured.desc(), Event.id.asc()).limit(3).all()
    )
    latest_articles = Article.query.order_by(Article.date_published.desc()).limit(3).all()
    all_best_sellers = _build_best_sellers(all_active_merch)
    preferred_order = (
        "TANC Core Scrub Set",
        "TANC LITE Scrub Set",
        "TANC Supersoft Underscrubs",
        "TANC Tailored Clinical Lab Coat",
        "TANC Soft Shell Jackets",
        "Littmann Classic III Stethoscope",
    )
    order_map = {name: idx for idx, name in enumerate(preferred_order)}
    best_sellers = sorted(all_best_sellers, key=lambda b: order_map.get(b.get("display_name"), 99))

    return render_template(
        "index.html",
        user=current_user,
        latest_episodes=latest_episodes,
        featured_products=featured_products,
        best_sellers=best_sellers,
        hero_product=hero_product,
        hero_stethoscope=hero_stethoscope,
        upcoming_events=upcoming_events,
        latest_articles=latest_articles,
    )


@views.route("/newsletter/subscribe", methods=["POST"])
def newsletter_subscribe():
    import json

    data = request.get_json(silent=True) or request.form
    email = (data.get("email") or "").strip().lower()
    if not email or not re.match(EMAIL_REGEX, email):
        return jsonify({"ok": False, "message": "Please enter a valid email address."}), 400

    p = os.path.join(current_app.root_path, "..", "instance", "newsletter.json")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    subs = []
    try:
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                subs = json.load(f)
    except Exception:
        subs = []
    if not any(s.get("email") == email for s in subs if isinstance(s, dict)):
        subs.append({"email": email, "subscribed_at": datetime.utcnow().isoformat()})
        with open(p, "w", encoding="utf-8") as f:
            json.dump(subs, f, indent=2)

    return jsonify({
        "ok": True,
        "code": "PODMYTH5",
        "message": "Subscribed! Use code PODMYTH5 for 5% off your first order.",
    })


@views.route("/homepage")
def homepage():
    return redirect(url_for("views.home"))


@views.route("/contact")
def contact():
    return render_template("contact.html")


@views.route("/reviews")
def review():
    reviews = {"name": "comment"}
    return render_template("review.html", reviews=reviews)


@views.route("/reviews/comment", methods=["POST"])
def review_post():
    name = (request.form.get("name") or "").strip()
    comment = (request.form.get("comment") or "").strip()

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

    excluded = {"chandler", "elijah", "solomon", "simbarashe"}
    overrides = {
        "genius": {
            "position": "Chief Technology Officer",
            "quote": "Ini ndini, Iwe ndiwe, Tese Tiri!",
            "linkedin": "https://www.linkedin.com/in/genius-tanaka-chipfupa-8b4725296/",
        },
        "tafadzwa": {
            "position": "Chief Design Officer",
            "quote": "Taking baby steps",
        },
        "thembani": {
            "position": "PodCast Co-host",
        },
        "nomqhele": {
            "position": "Lead Strategist",
            "quote": "And still we rise!",
            "linkedin": "https://www.linkedin.com/in/nomqhele-shava-961b28229?utm_source=share_via&utm_content=profile&utm_medium=member_ios",
        },
        "tawana": {
            "position": "PodHealth Director",
            "quote": "Much to do, much to learn, much to be",
            "linkedin": "https://www.linkedin.com/in/tawana-kuwana-1bb00b360?utm_source=share_via&utm_content=profile&utm_medium=member_ios",
        },
    }

    members = []
    seen = set()
    for m in TheTeam.query.all():
        key = (m.name or "").strip().lower()
        if key in excluded:
            continue
        seen.add(key)
        ov = overrides.get(key, {})
        bio = (m.biography or "").strip()
        if bio.lower() in {"null", "nan", "none"}:
            bio = ""
        members.append({
            "name": m.name,
            "surname": m.surname,
            "position": ov.get("position", m.position),
            "quote": ov.get("quote", bio),
            "image": m.image,
            "linkedin": ov.get("linkedin", ""),
        })
    if "tawana" not in seen:
        members.append({
            "name": "Tawana",
            "surname": "Kuwana",
            "position": "PodHealth Director",
            "quote": "Much to do, much to learn, much to be",
            "image": "Tawana.jpg",
            "linkedin": "https://www.linkedin.com/in/tawana-kuwana-1bb00b360?utm_source=share_via&utm_content=profile&utm_medium=member_ios",
        })
    order_rank = {"genius": 1, "nomqhele": 2, "tafadzwa": 3, "tawana": 4, "thembani": 5}
    members.sort(key=lambda x: order_rank.get((x["name"] or "").strip().lower(), 99))
    from flask import make_response
    resp = make_response(render_template("team.html", Team=members))
    resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return resp


@views.route("/about")
def about():
    return render_template("about.html")


@views.route("/ourstory")
def ourstory():
    return render_template("ourstory.html")


# ---------------- PODEVENTS & ONLINE TICKETING ----------------
@views.route("/podevents")
def podevents():
    from .models import Event, EventRegistration, TicketBooking

    selected_category = (request.args.get("category") or "").strip()
    search_query = (request.args.get("q") or "").strip()

    query = Event.query
    if selected_category and selected_category.lower() != "all":
        query = query.filter(Event.category.ilike(selected_category))
    if search_query:
        query = query.filter(
            or_(
                Event.title.ilike(f"%{search_query}%"),
                Event.subtitle.ilike(f"%{search_query}%"),
                Event.description.ilike(f"%{search_query}%"),
                Event.location.ilike(f"%{search_query}%"),
                Event.category.ilike(f"%{search_query}%"),
            )
        )

    events = query.order_by(Event.is_featured.desc(), Event.id.asc()).all()
    all_events = Event.query.order_by(Event.is_featured.desc(), Event.id.asc()).all()
    featured_event = all_events[0] if all_events else None

    categories = list(DEFAULT_EVENT_CATEGORIES)
    for ev in all_events:
        if ev.category and ev.category not in categories:
            categories.append(ev.category)

    reg_counts = {}
    base_prices = {}
    from_prices = {}
    event_meta = {}
    calendar_events_json = []

    for ev in all_events:
        rsvp_count = EventRegistration.query.filter_by(event_id=ev.id).count()
        ticket_qty = (
            db.session.query(func.sum(TicketBooking.quantity))
            .filter_by(event_id=ev.id)
            .scalar()
            or 0
        )
        reg_counts[ev.id] = rsvp_count + int(ticket_qty)
        bp = _parse_base_price(ev.price)
        base_prices[ev.id] = bp
        from_prices[ev.id] = _compute_tier_price(bp, "Early Bird")
        cal = _parse_event_calendar_info(ev)
        event_meta[ev.id] = cal
        img_val = (ev.image or "team.jpg").strip()
        img_url = (
            img_val
            if img_val.startswith(("http://", "https://", "/static/"))
            else f"/static/img/{img_val}"
        )
        calendar_events_json.append(
            {
                "id": ev.id,
                "title": ev.title,
                "subtitle": ev.subtitle or "",
                "category": ev.category,
                "status": ev.status,
                "date_iso": cal["date_iso"],
                "event_date": ev.event_date,
                "location": ev.location,
                "from_price": from_prices[ev.id],
                "image": img_url,
                "is_tba": cal["is_tba"],
                "url": url_for("views.podevents_detail", event_id=ev.id),
                "ics_url": url_for("views.podevents_ics", event_id=ev.id),
            }
        )

    first_cal = event_meta.get(all_events[0].id) if all_events else None
    calendar_initial_year = first_cal["year"] if first_cal else datetime.now().year
    calendar_initial_month = first_cal["month"] if first_cal else datetime.now().month

    return render_template(
        "podevents.html",
        events=events,
        all_events=all_events,
        featured_event=featured_event,
        categories=categories,
        active_category=selected_category or "All",
        search_query=search_query,
        reg_counts=reg_counts,
        base_prices=base_prices,
        from_prices=from_prices,
        event_meta=event_meta,
        calendar_events_json=calendar_events_json,
        calendar_initial_year=calendar_initial_year,
        calendar_initial_month=calendar_initial_month,
    )


@views.route("/podevents/create", methods=["GET", "POST"])
def podevents_create():
    from .models import Event, ServiceInquiry

    if request.method == "POST":
        organizer_name = (request.form.get("organizer_name") or "").strip()
        organizer_email = (request.form.get("organizer_email") or "").strip()
        organizer_phone = (request.form.get("organizer_phone") or "").strip()
        title = (request.form.get("title") or "").strip()
        subtitle = (request.form.get("subtitle") or "").strip()
        category = (request.form.get("category") or "Conference").strip()
        event_date = (request.form.get("event_date") or "").strip()
        location = (request.form.get("location") or "").strip()
        raw_price = (request.form.get("price") or "").strip()
        description = (request.form.get("description") or "").strip()

        if not organizer_name:
            flash("Please provide your name or organization.", "error")
            return redirect(url_for("views.podevents_create"))
        if not organizer_email or not re.match(EMAIL_REGEX, organizer_email):
            flash("Please provide a valid contact email address.", "error")
            return redirect(url_for("views.podevents_create"))
        if not title or not event_date or not location or not description:
            flash("Please complete the event title, date, venue, and description.", "error")
            return redirect(url_for("views.podevents_create"))

        if not raw_price or raw_price.lower() == "free" or raw_price in ("0", "$0", "$0.00"):
            price_str = "Free"
            status_str = "Registration Open"
        else:
            parsed_num = _parse_base_price(raw_price)
            price_str = f"${parsed_num:g}" if parsed_num > 0 else raw_price
            status_str = "Tickets Open"

        fallback_map = {
            "coffee": "https://eight2five.africa/wp-content/uploads/2020/05/80940d60-c8de-4e8c-b7f6-4ff7bf832a9b.jpg",
            "outreach": "https://images.unsplash.com/photo-1694286068611-d0c24cbc2cd5?fm=jpg&q=80&w=1600&auto=format&fit=crop",
            "camp & hike": "https://images.unsplash.com/photo-1642085732613-9d83870d35b6?fm=jpg&q=80&w=1600&auto=format&fit=crop",
            "picnic": "https://images.unsplash.com/photo-1642085732613-9d83870d35b6?fm=jpg&q=80&w=1600&auto=format&fit=crop",
            "lunch": "https://eight2five.africa/wp-content/uploads/2020/05/80940d60-c8de-4e8c-b7f6-4ff7bf832a9b.jpg",
            "symposium": "contactTeam.jpg",
            "conference": "contactTeam.jpg",
        }
        image_rel = fallback_map.get(category.lower(), "team.jpg")

        uploaded = request.files.get("cover_image")
        if uploaded and uploaded.filename:
            clean_name = secure_filename(uploaded.filename)
            ext = clean_name.rsplit(".", 1)[-1].lower() if "." in clean_name else ""
            if ext in ("png", "jpg", "jpeg", "webp"):
                web_root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
                events_dir = os.path.join(web_root_dir, "podmyth", "static", "img", "events")
                os.makedirs(events_dir, exist_ok=True)
                stored_name = f"{secrets.token_hex(4)}_{clean_name}"
                uploaded.save(os.path.join(events_dir, stored_name))
                image_rel = f"events/{stored_name}"

        new_ev = Event(
            title=title,
            subtitle=subtitle or f"Hosted by {organizer_name}",
            category=category,
            description=description,
            event_date=event_date,
            location=location,
            price=price_str,
            status=status_str,
            image=image_rel,
            is_featured=False,
        )
        db.session.add(new_ev)
        db.session.add(
            ServiceInquiry(
                division="Community Event Listing",
                full_name=organizer_name,
                email=organizer_email,
                phone=organizer_phone,
                organization=organizer_name,
                topic=f"{category}: {title} ({event_date})",
                details=f"Location: {location} | Price: {price_str} | {description}",
            )
        )
        db.session.commit()
        flash(f"Your event '{title}' is now live on PodEvents.", "success")
        return redirect(url_for("views.podevents_detail", event_id=new_ev.id))

    return render_template(
        "podevents.create.html",
        categories=DEFAULT_EVENT_CATEGORIES,
    )


@views.route("/podevents/event/<int:event_id>")
def podevents_detail(event_id):
    from .models import Event, EventRegistration, TicketBooking

    event = Event.query.get(event_id)
    if not event:
        flash("Event not found.", "error")
        return redirect(url_for("views.podevents"))

    base_price = _parse_base_price(event.price)
    tiers = _build_event_tiers(base_price)
    from_price = tiers[0]["price"] if tiers else base_price
    cal_info = _parse_event_calendar_info(event)

    rsvp_count = EventRegistration.query.filter_by(event_id=event.id).count()
    ticket_qty = (
        db.session.query(func.sum(TicketBooking.quantity))
        .filter_by(event_id=event.id)
        .scalar()
        or 0
    )
    booked_passes = rsvp_count + int(ticket_qty)
    other_events = (
        Event.query.filter(Event.id != event.id)
        .order_by(Event.is_featured.desc(), Event.id.asc())
        .limit(3)
        .all()
    )

    return render_template(
        "podevents.detail.html",
        event=event,
        tiers=tiers,
        base_price=base_price,
        from_price=from_price,
        cal_info=cal_info,
        booked_passes=booked_passes,
        other_events=other_events,
    )


def _podev_settings_path():
    return os.path.join(current_app.root_path, "..", "instance", "podev_settings.json")


def _load_podev_settings():
    import json

    p = _podev_settings_path()
    try:
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
    except Exception:
        pass
    return {}


def _save_podev_settings(data):
    import json

    p = _podev_settings_path()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    return data


def get_ecocash_merchant():
    data = _load_podev_settings()
    return {
        "merchant_code": (data.get("merchant_code") or "028776").strip(),
        "merchant_name": (data.get("merchant_name") or "PodMyth Group").strip(),
    }


def set_ecocash_merchant(code, name):
    data = _load_podev_settings()
    data["merchant_code"] = (code or "028776").strip()
    data["merchant_name"] = (name or "PodMyth Group").strip()
    return _save_podev_settings(data)


def get_gsheet_sync_settings():
    import secrets

    data = _load_podev_settings()
    secret = (os.environ.get("PODMYTH_GSHEET_WEBHOOK_SECRET") or data.get("gsheet_webhook_secret") or "").strip()
    if not secret:
        secret = secrets.token_hex(16)
        data["gsheet_webhook_secret"] = secret
        _save_podev_settings(data)
    webapp_url = (os.environ.get("PODMYTH_GSHEET_WEBAPP_URL") or data.get("gsheet_webapp_url") or "").strip()
    return {
        "webapp_url": webapp_url,
        "webhook_secret": secret,
    }


def set_gsheet_sync_settings(webapp_url, webhook_secret=None):
    data = _load_podev_settings()
    data["gsheet_webapp_url"] = (webapp_url or "").strip()
    if webhook_secret is not None and webhook_secret.strip():
        data["gsheet_webhook_secret"] = webhook_secret.strip()
    return _save_podev_settings(data)


def _is_zse_investment_event_title(title):
    t = (title or "").lower()
    return any(k in t for k in ("zimbabwe stock exchange", "investing", "capital markets", "zse", "coffee date"))


def _push_to_gsheet(event_title, booking, ticket_meta=None, delivery=None, survey=None):
    import json
    import threading
    import urllib.request

    if not _is_zse_investment_event_title(event_title):
        return

    cfg = get_gsheet_sync_settings()
    url = cfg.get("webapp_url") or ""
    if not url or not url.startswith(("https://", "http://")):
        return

    payload = {
        "secret": cfg.get("webhook_secret", ""),
        "source": "podmyth-website",
        "ticket_code": booking.ticket_code,
        "booking_no": f"PM-{booking.id:04d}",
        "event_title": event_title or "",
        "full_name": booking.full_name or "",
        "phone": booking.phone or "",
        "email": booking.email or "",
        "tier": booking.tier or "Early Bird",
        "quantity": booking.quantity or 1,
        "total_price": float(booking.total_price or 0.0),
        "status": booking.status or "Pending Verification",
        "payment_method": ticket_meta.payment_method if ticket_meta else "",
        "payment_ref": ticket_meta.payment_ref if ticket_meta else "",
        "delivery_channel": (delivery or {}).get("channel", ""),
        "delivery_target": (delivery or {}).get("target", ""),
        "survey": survey or {},
    }
    raw = json.dumps(payload).encode("utf-8")

    def _send():
        try:
            req = urllib.request.Request(
                url,
                data=raw,
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            urllib.request.urlopen(req, timeout=4).read()
        except Exception:
            pass

    threading.Thread(target=_send, daemon=True).start()


def _upsert_zse_booking_from_payload(data):
    import secrets
    from .models import Event, TicketBooking, TicketMeta

    if not isinstance(data, dict):
        return {"ok": False, "error": "Invalid row payload", "status_code": 400}
    if data.get("source") == "podmyth-website":
        return {"ok": True, "ignored": "echo", "created": False, "status_code": 200}

    norm = {(str(k) or "").strip().lower(): (str(v) if v is not None else "").strip() for k, v in data.items()}
    full_name = data.get("full_name") or next((v for k, v in norm.items() if ("full name" in k or (k.startswith("name") and "payment" not in k)) and v), "")
    email = data.get("email") or next((v for k, v in norm.items() if "email" in k and v), "")
    phone = data.get("phone") or next((v for k, v in norm.items() if ("whatsapp" in k or "phone" in k) and v), "N/A")
    if not full_name or not email:
        return {"ok": False, "error": "Missing full_name or email", "status_code": 400}

    event_id = data.get("event_id")
    ev = Event.query.get(int(event_id)) if event_id else None
    if not ev:
        ev = (
            Event.query.filter(
                db.or_(
                    Event.title.ilike("%zimbabwe stock exchange%"),
                    Event.title.ilike("%investing%"),
                    Event.title.ilike("%capital markets%"),
                    Event.title.ilike("%coffee date%"),
                )
            )
            .order_by(Event.id.desc())
            .first()
        )
    if not ev:
        return {"ok": False, "error": "Investment/ZSE event not found", "status_code": 404}

    tier = (data.get("tier") or "Early Bird").strip()
    pop_url = data.get("pop_url") or next((v for k, v in norm.items() if "proof of payment" in k and v), "")
    payer_name = data.get("payer_name") or next((v for k, v in norm.items() if "name used to make payment" in k and v), "")
    pay_ref = (data.get("payment_ref") or payer_name or pop_url or "").strip()

    existing = TicketBooking.query.filter(
        TicketBooking.event_id == ev.id,
        db.func.lower(TicketBooking.email) == email.lower(),
    ).first()
    created = False
    if existing:
        booking = existing
        code = booking.ticket_code
    else:
        base_price = _parse_base_price(ev.price)
        unit_price = _compute_tier_price(base_price, tier)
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
            quantity=1,
            unit_price=unit_price,
            total_price=unit_price,
            status="Pending Verification",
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
        db.session.commit()
        created = True

    deliv_raw = data.get("delivery_channel") or next((v for k, v in norm.items() if "receive your ticket" in k and v), "")
    if deliv_raw:
        deliv_map = _load_instance_json("ticket_delivery.json")
        chan = "Email" if "email" in deliv_raw.lower() else "WhatsApp"
        deliv_map[code] = {"channel": chan, "target": email if chan == "Email" else phone}
        _save_instance_json("ticket_delivery.json", deliv_map)

    surv_entry = {
        "age_group": data.get("age_group") or next((v for k, v in norm.items() if "age group" in k and v), ""),
        "organization": data.get("organization") or next((v for k, v in norm.items() if ("organization" in k or "institution" in k) and v), ""),
        "gender": data.get("gender") or next((v for k, v in norm.items() if k.startswith("gender") and v), ""),
        "occupation": data.get("occupation") or next((v for k, v in norm.items() if "occupation" in k and v), ""),
        "experience": data.get("experience") or next((v for k, v in norm.items() if "understanding" in k and v), ""),
        "invested_before": data.get("invested_before") or next((v for k, v in norm.items() if "ever invested" in k and v), ""),
        "topic": data.get("topic") or next((v for k, v in norm.items() if "which areas" in k and v), ""),
        "misconception": data.get("misconception") or next((v for k, v in norm.items() if "misconception" in k and v), ""),
        "preference": data.get("preference") or next((v for k, v in norm.items() if "valuable" in k and v), ""),
        "heard_from": data.get("heard_from") or next((v for k, v in norm.items() if "hear about" in k and v), ""),
    }
    if any(surv_entry.values()):
        surv_map = _load_instance_json("event_surveys.json")
        surv_map[code] = surv_entry
        _save_instance_json("event_surveys.json", surv_map)

    return {"ok": True, "created": created, "ticket_code": code, "status": booking.status, "status_code": 201 if created else 200}


def sync_from_gsheet():
    import json
    import urllib.request
    from urllib.parse import quote

    cfg = get_gsheet_sync_settings()
    url = cfg.get("webapp_url") or ""
    secret = cfg.get("webhook_secret") or ""
    if not url or not url.startswith(("https://", "http://")):
        return {"ok": False, "imported": 0, "reason": "not_configured"}

    sep = "&" if "?" in url else "?"
    full_url = f"{url}{sep}secret={quote(secret)}"
    try:
        req = urllib.request.Request(full_url, method="GET")
        raw = urllib.request.urlopen(req, timeout=12).read().decode("utf-8", errors="replace")
        if raw.lstrip().startswith("<"):
            return {
                "ok": False,
                "imported": 0,
                "reason": "Google Apps Script returned a webpage instead of JSON. Redeploy Code.gs as a New version (with doGet and Who has access: Anyone).",
            }
        payload = json.loads(raw)
        if isinstance(payload, dict) and payload.get("ok") is False:
            return {"ok": False, "imported": 0, "reason": payload.get("error") or "Apps Script rejected sync request (check Webhook Secret)."}
        rows = payload.get("rows") if isinstance(payload, dict) else None
        if not isinstance(rows, list):
            return {"ok": False, "imported": 0, "reason": "no_rows"}
        imported = 0
        for row in rows:
            res = _upsert_zse_booking_from_payload(row)
            if res.get("created"):
                imported += 1
        return {"ok": True, "imported": imported, "total_rows": len(rows)}
    except Exception as exc:
        return {"ok": False, "imported": 0, "reason": str(exc)}


def _announcements_path():
    return os.path.join(current_app.root_path, "..", "instance", "podev_announcements.json")


def get_top_announcements():
    import json

    defaults = [
        {
            "badge": "PodEvents",
            "text": "Soup Kitchen Outreach (Jan 2) & ZSE Investing Coffee Date (Jan 16) now open for registration",
            "href": "/podevents",
            "external": False,
        },
        {
            "badge": "Med Store",
            "text": "Use code STUDENT10 or PODMYTH10 for 10% off clinical scrubs & event tickets",
            "href": "/podmerch",
            "external": False,
        },
        {
            "badge": "PodGuide",
            "text": "Access 10,000+ medical MCQs, Brainstorm cases & OSCE prep free",
            "href": "https://www.podguide.org.zw/",
            "external": True,
        },
    ]
    p = _announcements_path()
    try:
        if os.path.exists(p):
            with open(p, encoding="utf-8") as f:
                items = json.load(f)
            if isinstance(items, list) and items:
                return items
    except Exception:
        pass
    return defaults


def save_top_announcements(items):
    import json

    p = _announcements_path()
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(items, f, indent=2)
    return items


@views.route("/podevents/checkout/<int:event_id>")
def podevents_checkout(event_id):
    from .models import Event

    event = Event.query.get(event_id)
    if not event:
        flash("Event not found.", "error")
        return redirect(url_for("views.podevents"))

    selected_tier = (request.args.get("tier") or "General").strip()
    try:
        quantity = max(1, min(20, int(request.args.get("quantity") or 1)))
    except ValueError:
        quantity = 1

    base_price = _parse_base_price(event.price)
    tiers = _build_event_tiers(base_price)
    valid_keys = [t["key"] for t in tiers]
    if selected_tier not in valid_keys:
        selected_tier = valid_keys[0] if valid_keys else "Early Bird"

    unit_price = _compute_tier_price(base_price, selected_tier)
    subtotal = round(unit_price * quantity, 2)
    cal_info = _parse_event_calendar_info(event)

    payment_methods = [
        {"name": "EcoCash", "note": "Instant mobile money prompt or manual pay reference"},
        {"name": "InnBucks", "note": "Fast USD local wallet checkout"},
        {"name": "OneMoney", "note": "NetOne mobile money settlement"},
        {"name": "VISA / Mastercard", "note": "Encrypted local or international card"},
        {"name": "Pay at Venue", "note": "Reserve your gate pass and settle at check-in"},
    ]

    return render_template(
        "podevents.checkout.html",
        event=event,
        tiers=tiers,
        selected_tier=selected_tier,
        quantity=quantity,
        base_price=base_price,
        unit_price=unit_price,
        subtotal=subtotal,
        cal_info=cal_info,
        payment_methods=payment_methods,
        merchant_settings=get_ecocash_merchant(),
    )


@views.route("/podevents/lookup", methods=["GET", "POST"])
def podevents_lookup():
    from .models import Event, TicketBooking, TicketMeta

    active_tab = (request.values.get("tab") or "recover").strip().lower()
    if active_tab not in ("recover", "verify"):
        active_tab = "recover"

    code_param = (request.values.get("code") or "").strip()
    query_val = (request.values.get("query") or code_param).strip()
    results = []
    searched = False

    if query_val:
        searched = True
        q_low = query_val.lower()
        q_upper = query_val.upper()
        matches = TicketBooking.query.filter(
            or_(
                func.upper(TicketBooking.ticket_code) == q_upper,
                func.lower(TicketBooking.email) == q_low,
                TicketBooking.phone.ilike(f"%{query_val}%"),
            )
        ).order_by(TicketBooking.id.desc()).all()

        for b in matches:
            ev = Event.query.get(b.event_id)
            meta = TicketMeta.query.filter_by(booking_id=b.id).first()
            results.append({"booking": b, "event": ev, "meta": meta})

    return render_template(
        "podevents.lookup.html",
        active_tab=active_tab,
        query_val=query_val,
        results=results,
        searched=searched,
    )


@views.route("/podevents/event/<int:event_id>/calendar.ics")
def podevents_ics(event_id):
    from .models import Event

    event = Event.query.get(event_id)
    if not event:
        flash("Event not found.", "error")
        return redirect(url_for("views.podevents"))

    cal = _parse_event_calendar_info(event)
    summary = (event.title or "PodMyth Event").replace("\n", " ").replace(",", " ")
    location = (event.location or "Harare, Zimbabwe").replace("\n", " ").replace(",", " ")
    desc = (event.subtitle or event.description or "").replace("\n", " ")

    ics_lines = [
        "BEGIN:VCALENDAR",
        "VERSION:2.0",
        "PRODID:-//PodMyth//PodEvents//EN",
        "BEGIN:VEVENT",
        f"UID:podevents-{event.id}@podmyth.co.zw",
        f"DTSTAMP:{cal['ics_start']}",
        f"DTSTART:{cal['ics_start']}",
        f"DTEND:{cal['ics_end']}",
        f"SUMMARY:{summary}",
        f"LOCATION:{location}",
        f"DESCRIPTION:{desc}",
        "END:VEVENT",
        "END:VCALENDAR",
        "",
    ]
    return Response(
        "\r\n".join(ics_lines),
        mimetype="text/calendar",
        headers={"Content-Disposition": f'attachment; filename="podmyth-event-{event.id}.ics"'},
    )


@views.route("/podevents/register/<int:event_id>", methods=["POST"])
def register_event(event_id):
    from .models import Event, EventRegistration

    event = Event.query.get(event_id)
    if not event:
        flash("Event not found.", "error")
        return redirect(url_for("views.podevents"))

    full_name = (request.form.get("full_name") or "").strip()
    email = (request.form.get("email") or "").strip()
    phone = (request.form.get("phone") or "").strip()
    organization = (request.form.get("organization") or "").strip()

    if not full_name:
        flash("Please provide your full name.", "error")
        return redirect(url_for("views.podevents"))
    if not email or not re.match(EMAIL_REGEX, email):
        flash("Please provide a valid email address.", "error")
        return redirect(url_for("views.podevents"))

    reg = EventRegistration(
        event_id=event.id,
        full_name=full_name,
        email=email,
        phone=phone,
        organization=organization,
    )
    db.session.add(reg)
    db.session.commit()
    flash(f"Your seat for '{event.title}' is reserved. Check your email at {email}.", "success")
    return redirect(url_for("views.podevents"))


def _load_instance_json(filename):
    import json
    p = os.path.join(current_app.instance_path, filename)
    if not os.path.exists(p):
        return {}
    try:
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_instance_json(filename, data):
    import json
    os.makedirs(current_app.instance_path, exist_ok=True)
    p = os.path.join(current_app.instance_path, filename)
    with open(p, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


@views.route("/podevents/book/<int:event_id>", methods=["POST"])
def book_event_ticket(event_id):
    from .models import Event, TicketBooking, TicketMeta

    event = Event.query.get(event_id)
    if not event:
        flash("Event not found.", "error")
        return redirect(url_for("views.podevents"))

    full_name = (request.form.get("full_name") or "").strip()
    email = (request.form.get("email") or "").strip()
    phone = (request.form.get("phone") or "").strip()
    tier = (request.form.get("tier") or "General").strip()
    payment_method = (request.form.get("payment_method") or "EcoCash").strip()
    payment_ref = (request.form.get("payment_ref") or "").strip()
    raw_promo = (request.form.get("promo_code") or "").strip()
    raw_qty = (request.form.get("quantity") or "1").strip()

    try:
        quantity = max(1, min(20, int(raw_qty)))
    except ValueError:
        quantity = 1

    if not full_name:
        flash("Please provide your full name for the ticket.", "error")
        return redirect(url_for("views.podevents"))
    if not email or not re.match(EMAIL_REGEX, email):
        flash("Please provide a valid email address.", "error")
        return redirect(url_for("views.podevents"))
    if not phone:
        flash("Please provide a phone or WhatsApp number.", "error")
        return redirect(url_for("views.podevents"))

    base_price = _parse_base_price(event.price)
    unit_price = _compute_tier_price(base_price, tier)
    subtotal = round(unit_price * quantity, 2)
    promo_code, discount_amount = ("", 0.0)
    total_price = max(0.0, round(subtotal, 2))

    ticket_code = f"PM-2026-{secrets.token_hex(3).upper()}"
    while TicketBooking.query.filter_by(ticket_code=ticket_code).first():
        ticket_code = f"PM-2026-{secrets.token_hex(3).upper()}"

    pop_rel_path = None
    pop_file = request.files.get("pop_file")
    if pop_file and pop_file.filename:
        ext = os.path.splitext(pop_file.filename)[1].lower()
        if ext in {".png", ".jpg", ".jpeg", ".webp", ".pdf"}:
            pop_dir = os.path.join(current_app.root_path, "static", "uploads", "pop")
            os.makedirs(pop_dir, exist_ok=True)
            safe_name = f"{ticket_code}_{secure_filename(pop_file.filename)}"
            pop_file.save(os.path.join(pop_dir, safe_name))
            pop_rel_path = f"uploads/pop/{safe_name}"

    if total_price == 0:
        status_label = "Confirmed"
    elif payment_method == "Pay at Venue":
        status_label = "Reserved"
    else:
        status_label = "Pending Verification"

    booking = TicketBooking(
        ticket_code=ticket_code,
        event_id=event.id,
        full_name=full_name,
        email=email,
        phone=phone,
        tier=tier,
        quantity=quantity,
        unit_price=unit_price,
        total_price=total_price,
        status=status_label,
    )
    db.session.add(booking)
    db.session.flush()

    meta = TicketMeta(
        booking_id=booking.id,
        payment_method=payment_method,
        promo_code=promo_code or None,
        discount_amount=discount_amount,
        payment_ref=payment_ref or None,
        pop_image=pop_rel_path,
    )
    db.session.add(meta)
    db.session.commit()

    delivery_channel = (request.form.get("delivery_channel") or "WhatsApp & Email").strip()
    delivery_target = (request.form.get("delivery_target") or "").strip() or f"{phone} / {email}"
    deliv_map = _load_instance_json("ticket_delivery.json")
    deliv_map[ticket_code] = {"channel": delivery_channel, "target": delivery_target}
    _save_instance_json("ticket_delivery.json", deliv_map)

    if not request.form.get("skip_survey"):
        s_topic = (request.form.get("survey_topic") or "").strip()
        s_level = (request.form.get("survey_experience") or "").strip()
        s_pref = (request.form.get("survey_preference") or "").strip()
        if s_topic or s_level or s_pref:
            surv_map = _load_instance_json("event_surveys.json")
            surv_map[ticket_code] = {
                "topic": s_topic,
                "experience": s_level,
                "preference": s_pref,
            }
            _save_instance_json("event_surveys.json", surv_map)

    _push_to_gsheet(event.title, booking, ticket_meta=meta, delivery=deliv_map.get(ticket_code))
    flash(f"Ticket {ticket_code} issued for {event.title}.", "success")
    return redirect(url_for("views.view_ticket", ticket_code=ticket_code))


@views.route("/podevents/ticket/<ticket_code>/delivery", methods=["POST"])
def update_ticket_delivery(ticket_code):
    from .models import TicketBooking

    booking = TicketBooking.query.filter_by(ticket_code=ticket_code).first()
    if not booking:
        flash("Ticket pass not found.", "error")
        return redirect(url_for("views.podevents"))

    channel = (request.form.get("delivery_channel") or "WhatsApp").strip()
    target = (request.form.get("delivery_target") or "").strip()
    if target:
        if "@" in target:
            booking.email = target
        else:
            booking.phone = target
        db.session.commit()
        deliv_map = _load_instance_json("ticket_delivery.json")
        deliv_map[ticket_code] = {"channel": channel, "target": target}
        _save_instance_json("ticket_delivery.json", deliv_map)
        from .models import Event, TicketMeta
        ev = Event.query.get(booking.event_id)
        meta = TicketMeta.query.filter_by(booking_id=booking.id).first()
        _push_to_gsheet(ev.title if ev else "", booking, ticket_meta=meta, delivery=deliv_map[ticket_code])
        flash("Delivery contact saved. The PodEvents admin will approve and send your ticket there.", "success")
    return redirect(url_for("views.view_ticket", ticket_code=ticket_code))


@views.route("/podevents/ticket/<ticket_code>/survey", methods=["POST"])
def update_ticket_survey(ticket_code):
    from .models import TicketBooking

    booking = TicketBooking.query.filter_by(ticket_code=ticket_code).first()
    if not booking:
        flash("Ticket pass not found.", "error")
        return redirect(url_for("views.podevents"))

    s_age = (request.form.get("survey_age_group") or "").strip()
    s_org = (request.form.get("survey_organization") or "").strip()
    s_gender = (request.form.get("survey_gender") or "").strip()
    s_occ = (request.form.get("survey_occupation") or "").strip()
    s_level = (request.form.get("survey_experience") or "").strip()
    s_invested = "; ".join(v.strip() for v in request.form.getlist("survey_invested") if v.strip())
    s_topic = "; ".join(v.strip() for v in request.form.getlist("survey_areas") if v.strip()) or (request.form.get("survey_topic") or "").strip()
    s_misc = (request.form.get("survey_misconception") or "").strip()
    s_pref = (request.form.get("survey_preference") or "").strip()
    s_heard = (request.form.get("survey_heard_from") or "").strip()

    if any([s_age, s_org, s_gender, s_occ, s_level, s_invested, s_topic, s_misc, s_pref, s_heard]):
        surv_map = _load_instance_json("event_surveys.json")
        surv_map[ticket_code] = {
            "age_group": s_age,
            "organization": s_org,
            "gender": s_gender,
            "occupation": s_occ,
            "experience": s_level,
            "invested_before": s_invested,
            "topic": s_topic,
            "misconception": s_misc,
            "preference": s_pref,
            "heard_from": s_heard,
        }
        _save_instance_json("event_surveys.json", surv_map)
        from .models import Event, TicketMeta
        ev = Event.query.get(booking.event_id)
        meta = TicketMeta.query.filter_by(booking_id=booking.id).first()
        deliv = _load_instance_json("ticket_delivery.json").get(ticket_code)
        _push_to_gsheet(ev.title if ev else "", booking, ticket_meta=meta, delivery=deliv, survey=surv_map[ticket_code])
        flash("Pre-event survey saved. Thank you!", "success")
    else:
        flash("Please answer at least one survey question before saving, or skip for now.", "error")
    return redirect(url_for("views.view_ticket", ticket_code=ticket_code))


@views.route("/api/podevents/gform-webhook", methods=["POST"])
def gform_webhook():
    import hmac

    cfg = get_gsheet_sync_settings()
    expected = cfg.get("webhook_secret") or ""
    data = request.get_json(silent=True) or {}
    provided = (request.headers.get("X-PodMyth-Webhook-Secret") or data.get("secret") or "").strip()
    if not expected or not provided or not hmac.compare_digest(expected, provided):
        return jsonify({"ok": False, "error": "Unauthorized"}), 401

    res = _upsert_zse_booking_from_payload(data)
    sc = res.pop("status_code", 200)
    return jsonify(res), sc


@views.route("/podevents/ticket/<ticket_code>")
def view_ticket(ticket_code):
    from .models import Event, TicketBooking, TicketMeta

    booking = TicketBooking.query.filter_by(ticket_code=ticket_code).first()
    if not booking:
        flash("Ticket pass not found.", "error")
        return redirect(url_for("views.podevents"))

    event = Event.query.get(booking.event_id)
    ticket_meta = TicketMeta.query.filter_by(booking_id=booking.id).first()
    pay_label = ticket_meta.payment_method if ticket_meta else "EcoCash"
    barcode = _build_ticket_barcode_bars(booking.ticket_code)

    pass_url = url_for("views.view_ticket", ticket_code=booking.ticket_code, _external=True)
    ev_title = event.title if event else "PodMyth Event"
    ev_date = event.event_date if event else ""
    ev_loc = event.location if event else ""
    wa_text = (
        f"PodEvents Verified Gate Pass\n"
        f"Event: {ev_title}\n"
        f"Date: {ev_date} | Venue: {ev_loc}\n"
        f"Attendee: {booking.full_name}\n"
        f"Ticket Code: {booking.ticket_code} (#PM-{booking.id:04d})\n"
        f"Tier: {booking.tier} x {booking.quantity} ({pay_label})\n"
        f"View Pass: {pass_url}"
    )
    whatsapp_link = f"https://wa.me/?text={quote(wa_text)}"
    email_subject = quote(f"PodEvents Ticket ({booking.ticket_code}) - {ev_title}")
    email_share_link = f"mailto:{quote(booking.email or '')}?subject={email_subject}&body={quote(wa_text)}"

    delivery_info = _load_instance_json("ticket_delivery.json").get(booking.ticket_code)
    survey_info = _load_instance_json("event_surveys.json").get(booking.ticket_code)

    return render_template(
        "ticket.confirmation.html",
        booking=booking,
        event=event,
        ticket_meta=ticket_meta,
        barcode=barcode,
        whatsapp_link=whatsapp_link,
        email_share_link=email_share_link,
        delivery_info=delivery_info,
        survey_info=survey_info,
    )


# ---------------- SERVICE & PARTNERSHIP INQUIRIES ----------------
@views.route("/inquire", methods=["POST"])
def submit_inquiry():
    from .models import ServiceInquiry

    division = (request.form.get("division") or "General").strip()
    full_name = (request.form.get("full_name") or "").strip()
    email = (request.form.get("email") or "").strip()
    phone = (request.form.get("phone") or "").strip()
    organization = (request.form.get("organization") or "").strip()
    topic = (request.form.get("topic") or "").strip()
    details = (request.form.get("details") or "").strip()
    redirect_to = (request.form.get("redirect_to") or "/").strip()
    if not redirect_to.startswith("/") or redirect_to.startswith("//"):
        redirect_to = "/"

    if not full_name:
        flash("Please enter your full name.", "error")
        return redirect(redirect_to)
    if not email or not re.match(EMAIL_REGEX, email):
        flash("Please enter a valid email address.", "error")
        return redirect(redirect_to)
    if not details:
        flash("Please include brief details for your request.", "error")
        return redirect(redirect_to)

    inquiry = ServiceInquiry(
        division=division,
        full_name=full_name,
        email=email,
        phone=phone,
        organization=organization,
        topic=topic,
        details=details,
    )
    db.session.add(inquiry)
    db.session.commit()

    flash(f"Thank you, {full_name}. Your {division} request has been received.", "success")
    return redirect(redirect_to)


# ---------------- PODAI / CHENGETO ----------------
@views.route("/podai")
def podai():
    from .models import PodAIWaitlist

    waitlist_count = PodAIWaitlist.query.count()
    return render_template("podai.html", waitlist_count=waitlist_count)


# ---------------- PODGUIDE ----------------
@views.route("/podguide")
def podguide():
    return render_template("podguide.html")


@views.route("/podai/waitlist", methods=["POST"])
def podai_waitlist():
    from .models import PodAIWaitlist

    full_name = (request.form.get("full_name") or "").strip()
    email = (request.form.get("email") or "").strip().lower()
    role = (request.form.get("role") or "Medical Student").strip()
    interest = (request.form.get("interest") or "").strip()

    if not full_name:
        flash("Please enter your full name.", "error")
        return redirect(url_for("views.podai"))
    if not email or not re.match(EMAIL_REGEX, email):
        flash("Please enter a valid email address.", "error")
        return redirect(url_for("views.podai"))

    existing = PodAIWaitlist.query.filter_by(email=email).first()
    if existing:
        flash("You are already on the Chengeto early access waitlist.", "success")
        return redirect(url_for("views.podai"))

    entry = PodAIWaitlist(
        full_name=full_name,
        email=email,
        role=role,
        interest=interest,
    )
    db.session.add(entry)
    db.session.commit()
    flash("Welcome to Chengeto Early Access. You are on the list.", "success")
    return redirect(url_for("views.podai"))


# ---------------- GLOBAL SEARCH ----------------
@views.route("/search", methods=["GET", "POST"])
def search():
    from .models import Episodes, Podmerch, Event, Article

    q = (request.values.get("q") or "").strip()
    episodes = []
    products = []
    events = []
    articles = []

    if q:
        episodes = Episodes.query.filter(
            or_(Episodes.title.ilike(f"%{q}%"), Episodes.description.ilike(f"%{q}%"))
        ).all()
        merch_rows = Podmerch.query.filter(
            or_(Podmerch.name.ilike(f"%{q}%"), Podmerch.description.ilike(f"%{q}%"))
        ).all()
        products = _build_merch_list(merch_rows)
        events = Event.query.filter(
            or_(
                Event.title.ilike(f"%{q}%"),
                Event.subtitle.ilike(f"%{q}%"),
                Event.description.ilike(f"%{q}%"),
                Event.category.ilike(f"%{q}%"),
            )
        ).all()
        articles = Article.query.filter(
            or_(
                Article.title.ilike(f"%{q}%"),
                Article.sub_title.ilike(f"%{q}%"),
                Article.content.ilike(f"%{q}%"),
            )
        ).all()

    return render_template(
        "search.html",
        q=q,
        episodes=episodes,
        products=products,
        events=events,
        articles=articles,
    )


def _episode_likes_path():
    return os.path.join(current_app.instance_path, "episode_likes.json")


def _load_episode_likes():
    import json
    p = _episode_likes_path()
    if not os.path.exists(p):
        return {}
    try:
        with open(p, "r", encoding="utf-8") as f:
            data = json.load(f)
            return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def _save_episode_likes(data):
    import json
    os.makedirs(current_app.instance_path, exist_ok=True)
    with open(_episode_likes_path(), "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


# ---------------- PODCAST ----------------
@views.route("/podcast")
def podcast():
    from .models import Episodes

    latest_episodes = Episodes.query.order_by(Episodes.id.desc()).all()
    episodes = {"latest": []}
    for i, episode in enumerate(latest_episodes[:4], start=1):
        row = [episode.title, episode.description, episode.image, episode.link, episode.id]
        if i == 1:
            episodes["latest"] = row
        else:
            episodes[f"episode {i - 1}"] = row
    episode_likes = _load_episode_likes()
    return render_template(
        "podcast.html",
        episodes=episodes,
        latest=episodes["latest"],
        latest_episodes=latest_episodes,
        episode_likes=episode_likes,
    )


@views.route("/podcast/episode/<int:ep_id>/like", methods=["POST"])
def like_episode(ep_id):
    data = request.get_json(silent=True) or {}
    delta = -1 if data.get("action") == "unlike" else 1
    likes = _load_episode_likes()
    key = str(ep_id)
    current = int(likes.get(key, 0))
    updated = max(0, current + delta)
    likes[key] = updated
    _save_episode_likes(likes)
    return jsonify({"id": ep_id, "likes": updated})


@views.route("/podcast/episodes")
def viewAll():
    from .models import Episodes

    page = request.args.get("page", 1, type=int)
    per_page = 9
    episodes = Episodes.query.order_by(Episodes.id.desc()).paginate(
        page=page, per_page=per_page, error_out=False
    )
    wherefrom = "views.viewAll"
    return render_template("podcast.episodes.html", episodes=episodes, wherefrom=wherefrom)


@views.route("/podcast/episodes/find", methods=["GET", "POST"])
def findEpisode():
    from .models import Episodes

    title = (request.values.get("title") or "").strip()
    page = request.args.get("page", 1, type=int)
    per_page = 9
    if not title:
        return redirect(url_for("views.viewAll"))

    episodes = Episodes.query.filter(
        or_(Episodes.title.ilike(f"%{title}%"), Episodes.description.ilike(f"%{title}%"))
    ).paginate(page=page, per_page=per_page, error_out=False)
    wherefrom = "views.findEpisode"
    if not episodes.items:
        flash(f"No episodes matched '{title}'.", "error")
    return render_template(
        "podcast.episodes.html", episodes=episodes, wherefrom=wherefrom, title=title
    )


@views.route("/review/addcomment/<id>")
def commentMenu(id):
    from .models import Episodes, Comments, Account
    from .controller.comment import Comment

    episode = Episodes.query.filter_by(id=id).first()
    if not episode:
        flash("Episode not found.", "error")
        return redirect(url_for("views.podcast"))

    page = request.args.get("page", 1, type=int)
    per_page = 6
    pages = Comments.query.filter(Comments.episode_id == id).order_by(
        Comments.date_added.desc()
    ).paginate(page=page, per_page=per_page, error_out=False)

    comments = []
    for comment in pages.items:
        account = Account.query.filter_by(id=comment.user_id).first()
        img = "default.png"
        name = "Community Member"
        if account:
            img = account.image or "default.png"
            name = account.username or "Community Member"
        comments.append(
            Comment(image=img, name=name, comment=comment.content, date=comment.date_added)
        )

    embed_url = _get_youtube_embed_url(episode.embed_link or episode.link)
    return render_template(
        "review.comment.html",
        episode=episode,
        comments=comments,
        pages=pages,
        embed_url=embed_url,
    )


@views.route("/review/addcomment/new/<id>", methods=["GET", "POST"])
def addcomment(id):
    if request.method in ("POST", "GET"):
        email = (request.form.get("email") or "").strip()
        comment_message = (request.form.get("comment") or "").strip()
        if not email:
            flash("Please provide your email.", "error")
            return redirect(f"/review/addcomment/{id}")

        if not re.match(EMAIL_REGEX, email):
            flash("Invalid email address.", "error")
            return redirect(f"/review/addcomment/{id}")

        if not comment_message:
            flash("Comment cannot be empty.", "error")
            return redirect(f"/review/addcomment/{id}")

        from .models import Account, Comments

        account = Account.query.filter_by(email=email).first()
        user_id = account.id if account else 0
        db.session.add(Comments(user_id=user_id, episode_id=id, content=comment_message))
        db.session.commit()
        flash("Comment submitted successfully.", "success")
        return redirect(f"/review/addcomment/{id}")


# ---------------- PODMERCH / TANC STORE ----------------
_WOMEN_URL_RE = re.compile(r"(?:^|[_/-])women(?:[_/.-]|$)", re.I)
_MEN_URL_RE = re.compile(r"(?:^|[_/-])mens?(?:[_/.-]|$)", re.I)


def _pick_gender_front_url(gallery_urls, gender_tag):
    """Return the first front-facing gallery URL strictly matching Women or Men when available."""
    if not gallery_urls:
        return None
    pattern = _MEN_URL_RE if gender_tag.lower() in ("men", "mens") else _WOMEN_URL_RE
    matches = [u for u in gallery_urls if pattern.search(u)]
    for marker in ("_01.", "_01-", "_02.", "_02-", "_03."):
        for u in matches:
            if marker in u:
                return u
    return matches[0] if matches else gallery_urls[0]


def _build_interleaved_frames(primary_product, partner_product=None, preferred_slugs=None):
    """Build interleaved female and male colour rotation frames plus deduplicated colour swatches."""
    meta_a = _get_product_meta(primary_product["name"])
    meta_b = _get_product_meta(partner_product["name"]) if partner_product else None

    colors_a = meta_a.get("colors") or []
    colors_b = (meta_b.get("colors") or []) if meta_b else []

    by_slug_a = {c["slug"]: c for c in colors_a}
    by_slug_b = {c["slug"]: c for c in colors_b}

    slugs = []
    for s in (preferred_slugs or []):
        if s in by_slug_a and s not in slugs:
            slugs.append(s)
    for c in colors_a:
        if c["slug"] not in slugs:
            slugs.append(c["slug"])

    frames = []
    seen_urls = set()
    for idx, slug in enumerate(slugs[:12]):
        ca = by_slug_a.get(slug)
        if not ca:
            continue
        if meta_b and slug in by_slug_b:
            use_men = idx % 2 == 1
            chosen = by_slug_b[slug] if use_men else ca
            gals = chosen.get("gallery_urls") or ([chosen["image_url"]] if chosen.get("image_url") else [])
            url = _pick_gender_front_url(gals, "men" if use_men else "women") or chosen.get("image_url")
            label = f"{chosen['name']} ({'Men' if use_men else 'Women'})"
        else:
            gals = ca.get("gallery_urls") or ([ca["image_url"]] if ca.get("image_url") else [])
            use_men = idx % 2 == 1
            url = _pick_gender_front_url(gals, "men" if use_men else "women") or ca.get("image_url")
            has_gender_variant = any(_MEN_URL_RE.search(g) for g in gals) and any(_WOMEN_URL_RE.search(g) for g in gals)
            if has_gender_variant:
                actual_men = bool(url and _MEN_URL_RE.search(url))
                label = f"{ca['name']} ({'Men' if actual_men else 'Women'})"
            else:
                label = ca["name"]

        if url and url not in seen_urls:
            seen_urls.add(url)
            frames.append({
                "name": label,
                "slug": ca["slug"],
                "hex": ca["hex"],
                "url": url,
            })

    if len(frames) <= 1 and colors_a:
        ca = colors_a[0]
        gals = ca.get("gallery_urls") or []
        women_g = [g for g in gals if _WOMEN_URL_RE.search(g) and g not in seen_urls]
        men_g = [g for g in gals if _MEN_URL_RE.search(g) and g not in seen_urls]
        interleaved = []
        for idx_g in range(max(len(women_g), len(men_g))):
            if idx_g < len(men_g):
                interleaved.append((men_g[idx_g], True))
            if idx_g < len(women_g):
                interleaved.append((women_g[idx_g], False))
        for g, is_men in interleaved:
            if g not in seen_urls:
                seen_urls.add(g)
                label = f"{ca['name']} ({'Men' if is_men else 'Women'})"
                frames.append({
                    "name": label,
                    "slug": ca["slug"],
                    "hex": ca["hex"],
                    "url": g,
                })

    unique_swatches = []
    seen_slugs = set()
    for c in colors_a:
        if (c.get("gallery_urls") or c.get("image_url")) and c["slug"] not in seen_slugs:
            seen_slugs.add(c["slug"])
            unique_swatches.append({"name": c["name"], "slug": c["slug"], "hex": c["hex"]})

    return frames, unique_swatches


def _build_best_sellers(products):
    """Build the 6 Best Sellers with balanced female/male rotation across colours."""
    by_name = {p["name"].lower(): p for p in products}
    specs = [
        {
            "primary": "TANC Core Scrub Set",
            "partner": None,
            "display_name": "TANC Core Scrub Set",
            "preferred": [
                "navy-blue", "bottle-green", "maroon", "royal-blue",
                "mint", "black", "raspberry", "powder-blue",
                "bright-yellow", "teal", "coral", "airforce-bluegrey",
            ],
        },
        {
            "primary": "TANC LITE Scrub Set",
            "partner": None,
            "display_name": "TANC LITE Scrub Set",
            "preferred": [
                "mint", "navy-blue", "raspberry", "royal-blue",
                "black", "bottle-green", "maroon", "powder-blue",
                "teal", "charcoal", "petrol", "slate",
            ],
        },
        {
            "primary": "TANC Tailored Clinical Lab Coat",
            "partner": None,
            "display_name": "TANC Tailored Clinical Lab Coat",
            "preferred": ["white"],
        },
        {
            "primary": "TANC Women's Soft Shell Jacket",
            "partner": "TANC Men's Soft Shell Jacket",
            "display_name": "TANC Soft Shell Jackets",
            "preferred": ["navy-blue", "black", "charcoal"],
        },
        {
            "primary": "TANC Supersoft Underscrub",
            "partner": "TANC Men's Supersoft Underscrub",
            "display_name": "TANC Supersoft Underscrubs",
            "preferred": [
                "coral", "black", "mint", "navy-blue",
                "maroon", "powder-blue", "olive-green", "white",
                "cerise", "petrol",
            ],
        },
        {
            "primary": "Littmann Classic III Stethoscope",
            "partner": None,
            "display_name": "Littmann Classic III Stethoscope",
            "preferred": [
                "navy-blue", "caribbean-blue", "burgundy", "black",
                "raspberry", "ceil-blue", "lavender",
            ],
        },
    ]

    out = []
    for spec in specs:
        item = by_name.get(spec["primary"].lower())
        if not item:
            continue
        partner = by_name.get(spec["partner"].lower()) if spec["partner"] else None
        frames, unique_swatches = _build_interleaved_frames(item, partner, spec["preferred"])
        if partner and spec["partner"].lower().startswith("tanc men's soft shell"):
            # Add extra alternating pass for 3-colour jackets so all Men/Women shades rotate cleanly
            meta_w = _get_product_meta(item["name"])
            meta_m = _get_product_meta(partner["name"])
            cw = {c["slug"]: c for c in meta_w.get("colors") or []}
            cm = {c["slug"]: c for c in meta_m.get("colors") or []}
            extra = [
                ("navy-blue", cw, "Women"),
                ("black", cm, "Men"),
                ("charcoal", cw, "Women"),
                ("navy-blue", cm, "Men"),
                ("black", cw, "Women"),
                ("charcoal", cm, "Men"),
            ]
            new_frames = []
            seen = set()
            for slug, mp, glabel in extra:
                c = mp.get(slug)
                if c and c.get("image_url") and c["image_url"] not in seen:
                    seen.add(c["image_url"])
                    new_frames.append({"name": f"{c['name']} ({glabel})", "slug": slug, "hex": c["hex"], "url": c["image_url"]})
            if new_frames:
                frames = new_frames

        copy_item = dict(item)
        copy_item["display_name"] = spec["display_name"]
        copy_item["rotation_frames"] = frames
        copy_item["unique_swatches"] = unique_swatches
        if frames:
            copy_item["image_src"] = frames[0]["url"]
        out.append(copy_item)
    return out


@views.route("/podmerch")
def podmerch():
    from .models import Podmerch

    merchandise = Podmerch.query.filter_by(is_active=True).order_by(Podmerch.id.asc()).all()
    products = _build_merch_list(merchandise)
    best_sellers = _build_best_sellers(products)
    min_price = int(min((p["price"] for p in products), default=8))
    max_price = int(-(-max((p["price"] for p in products), default=320) // 1))
    return render_template(
        "podmerch.html",
        products=products,
        best_sellers=best_sellers,
        min_price=min_price,
        max_price=max_price,
        departments=STORE_DEPARTMENTS,
        colour_guide=COLOUR_GUIDE_COLLECTIONS,
        core_colors=TANC_CORE_COLORS,
        hero_slides=STORE_HERO_SLIDES,
        comparative_sizes=TANC_COMPARATIVE_SIZE_TABLE,
        confidence_cards=TANC_CONFIDENCE_CARDS,
        guide_banners=TANC_GUIDE_BANNERS,
        size_chart_groups=TANC_SIZE_CHART_GROUPS,
        pricing_guide=TANC_PRICING_GUIDE,
        store_faqs=TANC_FAQS,
    )


@views.route("/podmerch/colour-guide")
def podmerch_colour_guide():
    return render_template(
        "podmerch.guide.colour.html",
        colour_guide=COLOUR_GUIDE_COLLECTIONS,
        core_colors=TANC_CORE_COLORS,
        guide_banners=TANC_GUIDE_BANNERS,
        confidence_cards=TANC_CONFIDENCE_CARDS,
    )


@views.route("/podmerch/size-guide")
def podmerch_size_guide():
    return render_template(
        "podmerch.guide.size.html",
        comparative_sizes=TANC_COMPARATIVE_SIZE_TABLE,
        size_chart_groups=TANC_SIZE_CHART_GROUPS,
        guide_banners=TANC_GUIDE_BANNERS,
        confidence_cards=TANC_CONFIDENCE_CARDS,
    )


@views.route("/podmerch/pricing-guide")
def podmerch_pricing_guide():
    from .models import Podmerch

    merchandise = Podmerch.query.filter_by(is_active=True).order_by(Podmerch.id.asc()).all()
    products = _build_merch_list(merchandise)
    return render_template(
        "podmerch.guide.pricing.html",
        pricing_guide=TANC_PRICING_GUIDE,
        guide_banners=TANC_GUIDE_BANNERS,
        confidence_cards=TANC_CONFIDENCE_CARDS,
        store_items=products,
    )


@views.route("/podmerch/faqs")
def podmerch_faqs():
    return render_template(
        "podmerch.guide.faqs.html",
        store_faqs=TANC_FAQS,
        guide_banners=TANC_GUIDE_BANNERS,
        confidence_cards=TANC_CONFIDENCE_CARDS,
    )


@views.route("/podmerch/api/product/<int:id>")
def podmerch_product_api(id):
    from .models import Podmerch, image

    merch = Podmerch.query.get(id)
    if not merch or not merch.is_active:
        return jsonify(success=False, error="Product not found"), 404

    imgs = image.query.filter_by(podmerch_Id=merch.id).all()
    fallback_src = (
        _resolve_merch_image_src(imgs[0].foldername, imgs[0].name)
        if imgs
        else "/static/img/default.png"
    )
    meta = _get_product_meta(merch.name)
    sizes = [s.strip() for s in (merch.sizes or "").split(",") if s.strip()] or ["One Size"]

    return jsonify(
        success=True,
        product={
            "id": merch.id,
            "name": merch.name,
            "price": float(merch.price),
            "sizes": sizes,
            "description": merch.description or "",
            "care_label": merch.care_label or "",
            "fallback_img": fallback_src,
            "department": meta["department"],
            "department_label": meta["department_label"],
            "subcategory": meta["subcategory"],
            "fabric_badge": meta["fabric_badge"],
            "gender_fit": meta["gender_fit"],
            "is_scrub_set": meta["is_scrub_set"],
            "sizing_note": meta["sizing_note"],
            "supports_embroidery": meta["supports_embroidery"],
            "default_color": meta["default_color"],
            "colors": meta["colors"],
            "gallery_urls": meta.get("gallery_urls") or [],
            "url": f"/podmerch/product/{merch.id}",
        },
    )


@views.route("/podmerch/product/<id>")
def podmerchProduct(id):
    from .models import Podmerch, image
    from .controller.podmerch import Product

    merch = Podmerch.query.filter_by(id=id).first()
    if not merch:
        flash("Product not found.", "error")
        return redirect(url_for("views.podmerch"))

    images = image.query.filter_by(podmerch_Id=merch.id).all()
    foldername = ""
    imglist = ["default.png"]
    for idx, img in enumerate(images):
        if idx == 0:
            foldername = str(img.foldername) if img.foldername else ""
            imglist[0] = img.name
        else:
            imglist.append(img.name)

    prod = Product(
        merch.id,
        merch.name,
        merch.price,
        merch.sizes,
        merch.description,
        merch.care_label,
        imglist[0],
        imglist,
        foldername,
    )
    primary_src = _resolve_merch_image_src(foldername, imglist[0])
    gallery_srcs = [_resolve_merch_image_src(foldername, im) for im in imglist]

    product_meta = _get_product_meta(merch.name)
    requested_color = (request.args.get("color") or "").strip().lower()
    selected_color = product_meta["colors"][0] if product_meta["colors"] else {"name": "Standard", "slug": "standard", "hex": "#1d1d1f", "image_url": primary_src}
    for col in product_meta["colors"]:
        if requested_color and (col["slug"].lower() == requested_color or col["name"].lower() == requested_color):
            selected_color = col
            break
        if not requested_color and col["name"].lower() == (product_meta.get("default_color") or "").lower():
            selected_color = col
            break

    default_color_img = selected_color.get("image_url") or primary_src
    selected_gallery = selected_color.get("gallery_urls") or product_meta.get("gallery_urls") or gallery_srcs

    all_active = Podmerch.query.filter(Podmerch.is_active == True, Podmerch.id != merch.id).order_by(Podmerch.id.asc()).all()
    all_built = _build_merch_list(all_active)
    same_sub = [p for p in all_built if p["subcategory_slug"] == product_meta["subcategory_slug"]]
    same_dept = [p for p in all_built if p["department"] == product_meta["department"] and p not in same_sub]
    related = (same_sub + same_dept)[:4]
    if len(related) < 4:
        for p in all_built:
            if p not in related:
                related.append(p)
            if len(related) >= 4:
                break

    return render_template(
        "podmerch.product.html",
        merchandise=prod,
        primary_src=default_color_img,
        gallery_srcs=selected_gallery,
        product_meta=product_meta,
        selected_color=selected_color,
        comparative_sizes=TANC_COMPARATIVE_SIZE_TABLE,
        products=related,
    )


@views.route("/podtech")
def podtech():
    return render_template("podtech.html")


@views.route("/podmercht/product/find", methods=["GET", "POST"])
@views.route("/podmerch/find", methods=["GET", "POST"])
def findProduct():
    from .models import Podmerch

    name = (request.values.get("title") or "").strip()
    if not name:
        return redirect(url_for("views.podmerch"))

    merchandise = Podmerch.query.filter(
        Podmerch.is_active == True,
        or_(Podmerch.name.ilike(f"%{name}%"), Podmerch.description.ilike(f"%{name}%")),
    ).order_by(Podmerch.id.asc()).all()
    wherefrom = "views.findProduct"
    if merchandise:
        products = _build_merch_list(merchandise)
        return render_template(
            "podmerch.html",
            products=products,
            wherefrom=wherefrom,
            search_query=name,
            departments=STORE_DEPARTMENTS,
            colour_guide=COLOUR_GUIDE_COLLECTIONS,
            core_colors=TANC_CORE_COLORS,
            hero_slides=STORE_HERO_SLIDES,
            comparative_sizes=TANC_COMPARATIVE_SIZE_TABLE,
            confidence_cards=TANC_CONFIDENCE_CARDS,
            guide_banners=TANC_GUIDE_BANNERS,
            size_chart_groups=TANC_SIZE_CHART_GROUPS,
            pricing_guide=TANC_PRICING_GUIDE,
            store_faqs=TANC_FAQS,
        )

    flash(f"No products found matching '{name}'.", "error")
    return render_template(
        "podmerch.html",
        products=[],
        wherefrom=wherefrom,
        search_query=name,
        departments=STORE_DEPARTMENTS,
        colour_guide=COLOUR_GUIDE_COLLECTIONS,
        core_colors=TANC_CORE_COLORS,
        hero_slides=STORE_HERO_SLIDES,
        comparative_sizes=TANC_COMPARATIVE_SIZE_TABLE,
        confidence_cards=TANC_CONFIDENCE_CARDS,
        guide_banners=TANC_GUIDE_BANNERS,
        size_chart_groups=TANC_SIZE_CHART_GROUPS,
        pricing_guide=TANC_PRICING_GUIDE,
        store_faqs=TANC_FAQS,
    )


@views.route("/podmerch/add_to_cart/<id>", methods=["POST"])
def add_to_cart(id):
    from .models import Podmerch, image

    merch = Podmerch.query.get(id)
    if not merch:
        flash("Product not found.", "error")
        return redirect(url_for("views.podmerch"))

    meta = _get_product_meta(merch.name)
    default_size = (merch.sizes.split(",")[0].strip() if merch.sizes else "One Size")
    top_size = (request.form.get("top_size") or "").strip()
    pants_size = (request.form.get("pants_size") or "").strip()
    if meta.get("is_scrub_set") and top_size and pants_size:
        sizes = f"Top {top_size} / Pants {pants_size}"
    else:
        sizes = (request.form.get("size") or default_size).strip() or default_size

    default_color = meta["colors"][0]["name"] if meta["colors"] else "Standard"
    color = (request.form.get("color") or default_color).strip() or default_color

    raw_qty = (request.form.get("quantity") or "1").strip()
    try:
        quantity = max(1, int(raw_qty))
    except ValueError:
        quantity = 1

    emb_enabled = bool(request.form.get("embroidery_enabled"))
    emb_text = (request.form.get("embroidery_text") or "").strip()[:40]
    embroidery = emb_text if (meta["supports_embroidery"] and emb_enabled and emb_text) else ""

    unit_price = round(float(merch.price) + (3.0 if embroidery else 0.0), 2)

    first_img = image.query.filter_by(podmerch_Id=merch.id).first()
    if first_img:
        fallback_src = _resolve_merch_image_src(first_img.foldername, first_img.name)
    else:
        fallback_src = "/static/img/default.png"
    image_src = resolve_color_image(merch.name, color, fallback_src)

    cart = session.get("cart")
    if not isinstance(cart, dict) or "Products" not in cart:
        cart = {"Products": [], "total": 0.0}

    products = list(cart.get("Products", []))
    merged = False
    for existing in products:
        if (
            str(existing.get("id")) == str(id)
            and existing.get("sizes") == sizes
            and existing.get("color", "") == color
            and existing.get("embroidery", "") == embroidery
        ):
            existing["qnty"] = int(existing.get("qnty", 1)) + quantity
            merged = True
            break

    if not merged:
        products.append(
            {
                "id": str(id),
                "name": merch.name,
                "sizes": sizes,
                "color": color,
                "embroidery": embroidery,
                "qnty": quantity,
                "price": unit_price,
                "image": image_src,
            }
        )

    total = round(sum(float(p["price"]) * int(p["qnty"]) for p in products), 2)
    session["cart"] = {"Products": products, "total": total}
    session.modified = True

    if request.is_json or request.headers.get("X-Requested-With") == "fetch":
        cart_count = sum(int(p.get("qnty", 1)) for p in products)
        return jsonify(
            success=True,
            cart=session["cart"],
            cart_count=cart_count,
            message=f"Added {merch.name} ({sizes}, {color}) to your Bag.",
        )

    flash(f"Added {merch.name} ({sizes}, {color}) to your Bag.", "success")
    return redirect(request.referrer or f"/podmerch/product/{id}")


@views.route("/podmerch/update_cart/<int:item_index>", methods=["GET", "POST"])
def update_cart(item_index):
    delta_raw = request.values.get("delta")
    if delta_raw is None and request.is_json:
        delta_raw = (request.get_json(silent=True) or {}).get("delta")
    try:
        delta = int(delta_raw or 0)
    except (TypeError, ValueError):
        delta = 0

    cart = session.get("cart")
    if isinstance(cart, dict) and "Products" in cart:
        products = list(cart["Products"])
        if 0 <= item_index < len(products):
            new_qty = int(products[item_index].get("qnty", 1)) + delta
            if new_qty <= 0:
                products.pop(item_index)
            else:
                products[item_index]["qnty"] = new_qty

            if products:
                total = round(sum(float(p["price"]) * int(p["qnty"]) for p in products), 2)
                session["cart"] = {"Products": products, "total": total}
            else:
                session.pop("cart", None)
            session.modified = True

    if request.is_json or request.headers.get("X-Requested-With") == "fetch":
        updated_cart = session.get("cart") or {"Products": [], "total": 0.0}
        return jsonify(success=True, cart=updated_cart)

    return redirect(request.referrer or url_for("views.podmerchOrder"))


@views.route("/podmerch/remove_from_cart/<int:item_index>", methods=["GET", "POST"])
def remove_from_cart(item_index):
    cart = session.get("cart")
    if isinstance(cart, dict) and "Products" in cart:
        products = list(cart["Products"])
        if 0 <= item_index < len(products):
            removed = products.pop(item_index)
            if products:
                total = round(sum(float(p["price"]) * int(p["qnty"]) for p in products), 2)
                session["cart"] = {"Products": products, "total": total}
            else:
                session.pop("cart", None)
            session.modified = True
            flash(f"Removed {removed.get('name', 'item')} from your Bag.", "success")
    return redirect(request.referrer or url_for("views.podmerchOrder"))


@views.route("/podmerch/clear_cart")
def clearPodmerchCart():
    session.pop("cart", None)
    session.modified = True
    return redirect(request.referrer or "/podmerch")


@views.route("/podmerch/order")
def podmerchOrder():
    return render_template("podmerch.order.html")


@views.route("/podmerch/order/submit", methods=["POST"])
def customer_info():
    cart = session.get("cart")
    if not cart or not cart.get("Products"):
        flash("Your Store Bag is empty. Add an item before checking out.", "error")
        return redirect(url_for("views.podmerch"))

    name = (request.form.get("name") or "").strip()
    email = (request.form.get("email") or "").strip().lower()
    phone = (request.form.get("phone") or "").strip()
    delivery_method = (request.form.get("delivery_method") or "Harare Pickup").strip()
    delivery_address = (request.form.get("delivery_address") or "").strip()
    notes = (request.form.get("notes") or "").strip()

    if not name or not email or not re.match(EMAIL_REGEX, email) or not phone:
        flash("Please provide your full name, valid email, and phone number.", "error")
        return redirect(url_for("views.podmerchOrder"))

    delivery_fees = {
        "Harare Pickup": 0.0,
        "Harare Delivery": 3.0,
        "Zimbabwe Courier": 7.0,
    }
    delivery_fee = delivery_fees.get(delivery_method, 0.0)
    items_subtotal = round(float(cart.get("total", 0.0)), 2)
    grand_total = round(items_subtotal + delivery_fee, 2)

    from .models import Account, Order, Cart_item, OrderDetail
    from werkzeug.security import generate_password_hash

    user = Account.query.filter(Account.email == email).first()
    if not user:
        guest_pw = generate_password_hash(
            secrets.token_hex(16), method="pbkdf2:sha256", salt_length=16
        )
        user = Account(username=name, email=email, password=guest_pw, phone=phone)
        db.session.add(user)
        db.session.flush()

    newOrder = Order(user_id=user.id, total_price=grand_total)
    db.session.add(newOrder)
    db.session.flush()

    for product in cart["Products"]:
        spec_parts = [str(product.get("sizes") or "One Size")]
        if product.get("color"):
            spec_parts.append(str(product["color"]))
        if product.get("embroidery"):
            spec_parts.append(f"Emb: {product['embroidery']}")
        spec_str = " | ".join(spec_parts)

        newitem = Cart_item(
            order_id=newOrder.id,
            product_id=product["id"],
            quantity=product["qnty"],
            size=spec_str,
        )
        db.session.add(newitem)

    order_ref = f"PM-ORD-{secrets.token_hex(3).upper()}"
    while OrderDetail.query.filter_by(order_ref=order_ref).first():
        order_ref = f"PM-ORD-{secrets.token_hex(3).upper()}"

    detail = OrderDetail(
        order_id=newOrder.id,
        order_ref=order_ref,
        customer_name=name,
        customer_email=email,
        customer_phone=phone,
        delivery_method=delivery_method,
        delivery_address=delivery_address,
        notes=notes,
    )
    db.session.add(detail)
    db.session.commit()

    session.pop("cart", None)
    session.pop("link", None)
    session.modified = True

    flash(f"Order {order_ref} confirmed.", "success")
    return redirect(url_for("views.order_receipt", order_ref=order_ref))


@views.route("/podmerch/order/receipt/<order_ref>")
def order_receipt(order_ref):
    from .models import Order, Cart_item, Podmerch, OrderDetail

    detail = OrderDetail.query.filter_by(order_ref=order_ref).first()
    if not detail:
        flash("Order receipt not found.", "error")
        return redirect(url_for("views.podmerch"))

    order = Order.query.get(detail.order_id)
    cart_rows = Cart_item.query.filter_by(order_id=detail.order_id).all()
    items = []
    wa_lines = []
    for row in cart_rows:
        prod = Podmerch.query.get(row.product_id)
        name = prod.name if prod else f"Product #{row.product_id}"
        unit_price = prod.price if prod else 0.0
        items.append(
            {
                "name": name,
                "spec": row.size,
                "quantity": row.quantity,
                "unit_price": unit_price,
            }
        )
        wa_lines.append(f"- {name} ({row.size}) x{row.quantity}")

    delivery_fees = {
        "Harare Pickup": 0.0,
        "Harare Delivery": 3.0,
        "Zimbabwe Courier": 7.0,
    }
    delivery_fee = delivery_fees.get(detail.delivery_method, 0.0)
    wa_message = (
        f"Hello PodMyth Store, confirming Order {detail.order_ref}:\n"
        f"Customer: {detail.customer_name} ({detail.customer_phone})\n"
        f"Delivery: {detail.delivery_method} {detail.delivery_address or ''}\n"
        + "\n".join(wa_lines)
        + f"\nTotal: ${order.total_price:.2f}"
    )
    whatsapp_link = f"https://wa.me/263784881010?text={quote(wa_message)}"

    return render_template(
        "podmerch.receipt.html",
        detail=detail,
        order=order,
        items=items,
        delivery_fee=delivery_fee,
        whatsapp_link=whatsapp_link,
    )


@views.route("/podmerch/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        from .models import Account
        from werkzeug.security import generate_password_hash

        username = (request.form.get("username") or "").strip()
        email = (request.form.get("email") or "").strip()
        phone = (request.form.get("phone") or "").strip()
        password = (request.form.get("password") or "").strip()
        confirm_password = (request.form.get("confirm_password") or "").strip()

        phone_regex = r"^0\d{9}$"
        pattern = r"^\+?\d{1,3}\d{9}$"
        if not re.match(EMAIL_REGEX, email):
            flash("Invalid email address.", "error")
        elif len(password) < 6:
            flash("Password must be at least 6 characters long.", "error")
        elif password != confirm_password:
            flash("Passwords do not match.", "error")
        elif not re.match(phone_regex, phone) and not re.match(pattern, phone):
            flash("Invalid phone number.", "error")
        else:
            existing_user = Account.query.filter(Account.email == email).first()
            if existing_user:
                flash("Email already exists.", "error")
            else:
                hashed_password = generate_password_hash(
                    password, method="pbkdf2:sha256", salt_length=16
                )
                new_user = Account(
                    username=username, email=email, password=hashed_password, phone=phone
                )
                db.session.add(new_user)
                db.session.commit()
                flash(
                    "Account created. You can now confirm your order using this email.",
                    "success",
                )

    return render_template("podmerch.order.html", whatsapp_link=None)


@views.route("/podmerch/order/complete")
def completeOrder():
    session.pop("cart", None)
    session.pop("link", None)
    return redirect("/podmerch")


# ---------------- PODARTICLES ----------------
@views.route("/podarticles")
def podarticles():
    from .models import Article
    from .controller.article import ArticlePatch

    raw_articles = Article.query.order_by(Article.date_published.desc()).limit(4).all()
    recent_articles = [
        ArticlePatch(a.id, a.title, a.content, a.image, a.date_published, a.category, a.author_name)
        for a in raw_articles
    ]
    return render_template("podarticles.html", recent_articles=recent_articles)


@views.route("/podarticles/<category>")
def podarticles_category(category):
    from .models import Article
    from .controller.article import ArticlePatch

    page = request.args.get("page", 1, type=int)
    per_page = 8
    articles_prev = (
        Article.query.filter(Article.category.ilike(f"{category}%"))
        .order_by(Article.date_published.desc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )
    wherefrom = "views.podarticles_category"
    articles = [
        ArticlePatch(
            article.id,
            article.title,
            article.content,
            article.image,
            article.date_published,
            article.category or category,
            article.author_name,
        )
        for article in articles_prev.items
    ]

    return render_template(
        "podarticles.category.html",
        articles=articles,
        wherefrom=wherefrom,
        pages=articles_prev,
        category=category,
    )


@views.route("/podarticles/<category>/<id>")
def podarticles_article(category, id):
    from .models import Article, ArticleComments, ArticleLikes, Account
    from .controller.comment import Comment

    article = Article.query.filter_by(id=id).first()
    if not article:
        flash("Article not found.", "error")
        return redirect(url_for("views.podarticles"))

    comments_prev = ArticleComments.query.filter_by(article_id=id).all()
    writer_account = Account.query.filter_by(id=article.author_id).first()
    writer = writer_account.username if writer_account else "PodMyth Editorial"

    comments = []
    for comment in comments_prev:
        account = Account.query.filter_by(id=comment.user_id).first()
        img = "default.png"
        name = "Reader"
        if account:
            img = account.image or "default.png"
            name = account.username or "Reader"
        comments.append(
            Comment(image=img, name=name, comment=comment.content, date=comment.date_added)
        )
    comments = sorted(comments, key=lambda x: str(x.date), reverse=True)
    like_count = ArticleLikes.query.filter_by(article_id=id).count()

    return render_template(
        "podarticles.article.html",
        article=article,
        comments=comments,
        category=category,
        writer=writer,
        like_count=like_count,
    )


@views.route("/podarticles/find/article", methods=["GET", "POST"])
def findArticle():
    from .models import Article
    from .controller.article import ArticlePatch

    search_term = (request.values.get("search") or "").strip()
    if not search_term:
        flash("Search term cannot be empty.", "error")
        return redirect("/podarticles")

    page = request.args.get("page", 1, type=int)
    per_page = 8
    all_articles = (
        Article.query.filter(
            or_(
                Article.title.ilike(f"%{search_term}%"),
                Article.sub_title.ilike(f"%{search_term}%"),
                Article.content.ilike(f"%{search_term}%"),
            )
        )
        .order_by(Article.date_published.desc())
        .paginate(page=page, per_page=per_page, error_out=False)
    )
    wherefrom = "views.findArticle"
    articles = [
        ArticlePatch(
            article.id,
            article.title,
            article.content,
            article.image,
            article.date_published,
            article.category or search_term,
            article.author_name,
        )
        for article in all_articles.items
    ]

    return render_template(
        "podarticles.category.html",
        articles=articles,
        wherefrom=wherefrom,
        pages=all_articles,
        category=f"Search: {search_term}",
        search_term=search_term,
    )


@views.route("/podarticles/<category>/<id>/addcomment", methods=["POST"])
def podarticles_addcomment(category, id):
    from .models import ArticleComments, Account

    email = (request.form.get("email") or "").strip()
    comment = (request.form.get("comment") or "").strip()
    if not comment:
        flash("Comment cannot be empty.", "error")
        return redirect(f"/podarticles/{category}/{id}")
    if not email or not re.match(EMAIL_REGEX, email):
        flash("Please provide a valid email address.", "error")
        return redirect(f"/podarticles/{category}/{id}")

    user = Account.query.filter_by(email=email).first()
    user_id = user.id if user else 0

    new_comment = ArticleComments(article_id=id, user_id=user_id, content=comment)
    db.session.add(new_comment)
    db.session.commit()
    flash("Thank you for your comment.", "success")
    return redirect(f"/podarticles/{category}/{id}")


@views.route("/like", methods=["POST"])
def like_post():
    from .models import ArticleLikes

    data = request.get_json(silent=True) or {}
    post_id = data.get("post_id")
    if not post_id:
        return jsonify(success=False, error="Missing post_id"), 400

    try:
        article_id = int(post_id)
    except (TypeError, ValueError):
        return jsonify(success=False, error="Invalid post_id"), 400

    user_id = current_user.id if current_user.is_authenticated else 0
    new_like = ArticleLikes(article_id=article_id, user_id=user_id)
    db.session.add(new_like)
    db.session.commit()

    total_likes = ArticleLikes.query.filter_by(article_id=article_id).count()
    return jsonify(success=True, likes=total_likes)


# ---------------- JSON HELPERS ----------------
@views.route("/getImages")
def getImages():
    image_list = []
    web_root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    folder_path = os.path.join(web_root_dir, "podmyth", "static", "slides")
    try:
        if os.path.exists(folder_path):
            files = [
                f for f in os.listdir(folder_path) if os.path.isfile(os.path.join(folder_path, f))
            ]
            image_list = [
                f for f in files if f.lower().endswith((".png", ".jpg", ".jpeg", ".gif"))
            ]
    except Exception as e:
        print(f"Error accessing folder: {e}")

    return jsonify(images=image_list)


@views.route("/getTrends")
def get_latest_episodes():
    from .models import Episodes, Podmerch, image, Cart_item

    latest_episodes = Episodes.query.order_by(Episodes.date_added.desc()).limit(3).all()
    episodes = [
        {
            "title": ep.title,
            "description": ep.description,
            "image": ep.image,
            "link": ep.link,
            "id": ep.id,
        }
        for ep in latest_episodes
    ]

    top_products = (
        Cart_item.query.with_entities(
            Cart_item.product_id, func.count(Cart_item.id).label("order_count")
        )
        .group_by(Cart_item.product_id)
        .order_by(desc("order_count"))
        .limit(4)
        .all()
    )
    top_product_ids = [prod.product_id for prod in top_products]
    merchandise = (
        Podmerch.query.filter(Podmerch.id.in_(top_product_ids)).all()
        if top_product_ids
        else []
    )
    products = []
    for merch in merchandise:
        images = image.query.filter_by(podmerch_Id=merch.id).all()
        foldername = ""
        imglist = ["default.png"]
        for idx, img in enumerate(images):
            if idx == 0:
                foldername = str(img.foldername) if img.foldername else ""
                imglist[0] = img.name
            else:
                imglist.append(img.name)
        products.append(
            {
                "description": merch.description,
                "name": merch.name,
                "price": merch.price,
                "image": imglist[0],
                "id": merch.id,
                "folder": f"{foldername}/" if foldername else "",
            }
        )

    return jsonify(episodes=episodes, products=products)
