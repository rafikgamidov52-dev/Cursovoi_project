import sqlite3
import os
from functools import wraps
from pathlib import Path

from flask import (
    Flask,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash


BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "site.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-secret-in-production")


TRANSLATIONS = {
    "ru": {
        "nav_home": "Главная",
        "nav_catalog": "Каталог",
        "nav_create": "Подать объявление",
        "nav_admin": "Админ",
        "nav_login": "Вход",
        "nav_register": "Регистрация",
        "nav_logout": "Выйти",
        "hero_title": "Аренда жилья по Казахстану",
        "hero_text": "Рабочий сервис аренды: регистрация, каталог, фильтры, объявления и связь с хозяином.",
        "hero_btn_catalog": "Открыть каталог",
        "hero_btn_create": "Разместить объявление",
        "filters_title": "Фильтры",
        "filter_city": "Город",
        "filter_rooms": "Комнат",
        "filter_max_price": "Макс. цена",
        "filter_apply": "Применить",
        "catalog_title": "Каталог аренды",
        "catalog_empty": "Объявления не найдены.",
        "details_btn": "Подробнее",
        "details_title": "Характеристики",
        "owner_title": "Связь с хозяином",
        "owner_phone": "Телефон",
        "owner_email": "Email",
        "owner_name": "Имя",
        "message_label": "Ваше сообщение",
        "send_btn": "Отправить сообщение",
        "register_title": "Регистрация",
        "login_title": "Вход",
        "email": "Email",
        "password": "Пароль",
        "submit": "Отправить",
        "create_title": "Новое объявление",
        "desc": "Описание",
        "image_url": "Ссылка на картинку",
        "area": "Площадь (м²)",
        "floor": "Этаж",
        "term": "Срок аренды",
        "contacts": "Контакты владельца",
        "admin_title": "Панель администратора",
        "admin_users": "Пользователи",
        "admin_messages": "Сообщения по объявлениям",
        "lang": "Язык",
    },
    "kz": {
        "nav_home": "Басты бет",
        "nav_catalog": "Каталог",
        "nav_create": "Жарнама беру",
        "nav_admin": "Әкімші",
        "nav_login": "Кіру",
        "nav_register": "Тіркелу",
        "nav_logout": "Шығу",
        "hero_title": "Қазақстан бойынша үй жалдау",
        "hero_text": "Тіркелу, каталог, сүзгі, хабарландыру және иесімен байланыс - бәрі жұмыс істейді.",
        "hero_btn_catalog": "Каталогты ашу",
        "hero_btn_create": "Жарнама қосу",
        "filters_title": "Сүзгілер",
        "filter_city": "Қала",
        "filter_rooms": "Бөлме",
        "filter_max_price": "Макс. баға",
        "filter_apply": "Қолдану",
        "catalog_title": "Жалдау каталогы",
        "catalog_empty": "Хабарландыру табылмады.",
        "details_btn": "Толығырақ",
        "details_title": "Сипаттамалар",
        "owner_title": "Иесімен байланыс",
        "owner_phone": "Телефон",
        "owner_email": "Email",
        "owner_name": "Аты",
        "message_label": "Сіздің хабарламаңыз",
        "send_btn": "Хабарлама жіберу",
        "register_title": "Тіркелу",
        "login_title": "Кіру",
        "email": "Email",
        "password": "Құпия сөз",
        "submit": "Жіберу",
        "create_title": "Жаңа хабарландыру",
        "desc": "Сипаттама",
        "image_url": "Сурет сілтемесі",
        "area": "Ауданы (м²)",
        "floor": "Қабат",
        "term": "Жалдау мерзімі",
        "contacts": "Ие байланысы",
        "admin_title": "Әкімші панелі",
        "admin_users": "Пайдаланушылар",
        "admin_messages": "Хабарландыру хабарламалары",
        "lang": "Тіл",
    },
    "en": {
        "nav_home": "Home",
        "nav_catalog": "Catalog",
        "nav_create": "Post listing",
        "nav_admin": "Admin",
        "nav_login": "Login",
        "nav_register": "Register",
        "nav_logout": "Logout",
        "hero_title": "Rent housing across Kazakhstan",
        "hero_text": "Working rental platform with registration, listings, images, and owner contact.",
        "hero_btn_catalog": "Open catalog",
        "hero_btn_create": "Post listing",
        "filters_title": "Filters",
        "filter_city": "City",
        "filter_rooms": "Rooms",
        "filter_max_price": "Max price",
        "filter_apply": "Apply",
        "catalog_title": "Rental catalog",
        "catalog_empty": "No listings found.",
        "details_btn": "Details",
        "details_title": "Characteristics",
        "owner_title": "Contact owner",
        "owner_phone": "Phone",
        "owner_email": "Email",
        "owner_name": "Name",
        "message_label": "Your message",
        "send_btn": "Send message",
        "register_title": "Register",
        "login_title": "Login",
        "email": "Email",
        "password": "Password",
        "submit": "Submit",
        "create_title": "New listing",
        "desc": "Description",
        "image_url": "Image URL",
        "area": "Area (m²)",
        "floor": "Floor",
        "term": "Rental term",
        "contacts": "Owner contacts",
        "admin_title": "Admin panel",
        "admin_users": "Users",
        "admin_messages": "Listing messages",
        "lang": "Language",
    },
}


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_error):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if session.get("user_id") is None:
            flash("Сначала войдите в аккаунт.")
            return redirect(url_for("login"))
        return view(*args, **kwargs)

    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            flash("Доступ только для администратора.")
            return redirect(url_for("index"))
        return view(*args, **kwargs)

    return wrapped


@app.context_processor
def inject_helpers():
    def t(key):
        lang = session.get("lang", "ru")
        return TRANSLATIONS.get(lang, TRANSLATIONS["ru"]).get(key, key)

    return {"t": t, "current_lang": session.get("lang", "ru")}


def init_db():
    db = sqlite3.connect(DATABASE)
    db.row_factory = sqlite3.Row
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            is_admin INTEGER NOT NULL DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            city TEXT NOT NULL,
            price INTEGER NOT NULL,
            rooms TEXT NOT NULL,
            area INTEGER NOT NULL,
            floor TEXT NOT NULL,
            term TEXT NOT NULL,
            description TEXT NOT NULL,
            image_url TEXT NOT NULL,
            owner_name TEXT NOT NULL,
            owner_phone TEXT NOT NULL,
            owner_email TEXT NOT NULL,
            created_by INTEGER,
            FOREIGN KEY(created_by) REFERENCES users(id)
        );

        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id INTEGER NOT NULL,
            sender_name TEXT NOT NULL,
            sender_email TEXT NOT NULL,
            message_text TEXT NOT NULL,
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(listing_id) REFERENCES listings(id)
        );

        CREATE TABLE IF NOT EXISTS listing_photos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            listing_id INTEGER NOT NULL,
            image_url TEXT NOT NULL,
            sort_order INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY(listing_id) REFERENCES listings(id)
        );
        """
    )

    admin = db.execute("SELECT id FROM users WHERE email = ?", ("admin@domklyuch.kz",)).fetchone()
    if admin is None:
        db.execute(
            "INSERT INTO users (email, password_hash, is_admin) VALUES (?, ?, 1)",
            ("admin@domklyuch.kz", generate_password_hash("admin123")),
        )

    seed_data = [
        {
            "title": "2-комнатная у Ботанического",
            "city": "Алматы",
            "price": 420000,
            "rooms": "2",
            "area": 56,
            "floor": "7/9",
            "term": "11+ месяцев",
            "description": "Светлая квартира с мебелью и техникой, рядом парк и остановки.",
            "image_url": "https://images.unsplash.com/photo-1560185007-cde436f6a4d0?q=80&w=1200&auto=format&fit=crop",
            "owner_name": "Алия",
            "owner_phone": "+7 701 123 45 67",
            "owner_email": "aliya.owner@mail.kz",
            "photos": [
                "https://images.unsplash.com/photo-1560185007-cde436f6a4d0?q=80&w=1200&auto=format&fit=crop",
            ],
        },
        {
            "title": "Студия в ЖК Highvill",
            "city": "Астана",
            "price": 310000,
            "rooms": "Студия",
            "area": 32,
            "floor": "14",
            "term": "долгосрок",
            "description": "Новый ЖК, охрана, подземный паркинг, быстрый интернет.",
            "image_url": "https://images.unsplash.com/photo-1484154218962-a197022b5858?q=80&w=1200&auto=format&fit=crop",
            "owner_name": "Марат",
            "owner_phone": "+7 700 888 11 22",
            "owner_email": "marat.owner@mail.kz",
            "photos": [
                "https://images.unsplash.com/photo-1484154218962-a197022b5858?q=80&w=1200&auto=format&fit=crop",
            ],
        },
        {
            "title": "1-комнатная возле ТРЦ",
            "city": "Шымкент",
            "price": 185000,
            "rooms": "1",
            "area": 38,
            "floor": "3",
            "term": "6+ месяцев",
            "description": "Чистая квартира, рядом школы и магазины, удобная развязка.",
            "image_url": "https://images.unsplash.com/photo-1484154218962-a197022b5858?q=80&w=1200&auto=format&fit=crop",
            "owner_name": "Нуржан",
            "owner_phone": "+7 702 555 44 33",
            "owner_email": "nurzhan.owner@mail.kz",
            "photos": [
                "https://images.unsplash.com/photo-1484154218962-a197022b5858?q=80&w=1200&auto=format&fit=crop",
            ],
        },
        {
            "title": "3-комнатная в ЖК Expo Boulevard",
            "city": "Астана",
            "price": 690000,
            "rooms": "3",
            "area": 102,
            "floor": "10/16",
            "term": "12+ месяцев",
            "description": "Просторная квартира в современном ЖК рядом с Expo, закрытый двор и охрана.",
            "image_url": "https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?q=80&w=1200&auto=format&fit=crop",
            "owner_name": "Руслан",
            "owner_phone": "+7 775 333 22 11",
            "owner_email": "ruslan.owner@mail.kz",
            "photos": [
                "https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?q=80&w=1200&auto=format&fit=crop",
                "https://images.unsplash.com/photo-1484154218962-a197022b5858?q=80&w=1200&auto=format&fit=crop",
                "https://images.unsplash.com/photo-1493809842364-78817add7ffb?q=80&w=1200&auto=format&fit=crop",
            ],
        },
        {
            "title": "3-комнатная в ЖК Самал Residence",
            "city": "Алматы",
            "price": 780000,
            "rooms": "3",
            "area": 118,
            "floor": "6/12",
            "term": "долгосрок",
            "description": "Евроремонт, большая кухня, паркинг, рядом школа и метро.",
            "image_url": "https://images.unsplash.com/photo-1616594039964-3a35d5f8f90b?q=80&w=1200&auto=format&fit=crop",
            "owner_name": "Динара",
            "owner_phone": "+7 701 555 98 76",
            "owner_email": "dinara.owner@mail.kz",
            "photos": [
                "https://images.unsplash.com/photo-1616594039964-3a35d5f8f90b?q=80&w=1200&auto=format&fit=crop",
                "https://images.unsplash.com/photo-1560185008-b033106af5c3?q=80&w=1200&auto=format&fit=crop",
                "https://images.unsplash.com/photo-1484154218962-a197022b5858?q=80&w=1200&auto=format&fit=crop",
            ],
        },
        {
            "title": "2-комнатная в ЖК GreenLine",
            "city": "Астана",
            "price": 470000,
            "rooms": "2",
            "area": 64,
            "floor": "8/14",
            "term": "11+ месяцев",
            "description": "Новая квартира с техникой, тихий двор, рядом школы и супермаркет.",
            "image_url": "https://images.unsplash.com/photo-1560184897-ae75f418493e?q=80&w=1200&auto=format&fit=crop",
            "owner_name": "Арман",
            "owner_phone": "+7 702 101 22 33",
            "owner_email": "arman.owner@mail.kz",
            "photos": [
                "https://images.unsplash.com/photo-1560184897-ae75f418493e?q=80&w=1200&auto=format&fit=crop",
                "https://images.unsplash.com/photo-1560185007-5f0bb1866cab?q=80&w=1200&auto=format&fit=crop",
                "https://images.unsplash.com/photo-1560185009-5bf9f2849488?q=80&w=1200&auto=format&fit=crop",
            ],
        },
        {
            "title": "1-комнатная в ЖК Arman Kala",
            "city": "Караганда",
            "price": 230000,
            "rooms": "1",
            "area": 41,
            "floor": "5/10",
            "term": "от 6 месяцев",
            "description": "Уютная квартира после ремонта, рядом остановка и торговый центр.",
            "image_url": "https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?q=80&w=1200&auto=format&fit=crop",
            "owner_name": "Серик",
            "owner_phone": "+7 701 765 43 21",
            "owner_email": "serik.owner@mail.kz",
            "photos": [
                "https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?q=80&w=1200&auto=format&fit=crop",
                "https://images.unsplash.com/photo-1484154218962-a197022b5858?q=80&w=1200&auto=format&fit=crop",
                "https://images.unsplash.com/photo-1560185007-50a6f91f6f2c?q=80&w=1200&auto=format&fit=crop",
            ],
        },
        {
            "title": "2-комнатная в ЖК Aqkent Towers",
            "city": "Шымкент",
            "price": 355000,
            "rooms": "2",
            "area": 59,
            "floor": "4/12",
            "term": "от 11 месяцев",
            "description": "С мебелью и всей техникой, детская площадка и закрытый двор.",
            "image_url": "https://images.unsplash.com/photo-1560448204-603b3fc33ddc?q=80&w=1200&auto=format&fit=crop",
            "owner_name": "Ербол",
            "owner_phone": "+7 747 222 33 44",
            "owner_email": "erbol.owner@mail.kz",
            "photos": [
                "https://images.unsplash.com/photo-1560448204-603b3fc33ddc?q=80&w=1200&auto=format&fit=crop",
                "https://images.unsplash.com/photo-1560185007-5f0bb1866cab?q=80&w=1200&auto=format&fit=crop",
                "https://images.unsplash.com/photo-1560448204-e02f11c3d0e2?q=80&w=1200&auto=format&fit=crop",
            ],
        },
        {
            "title": "1-комнатная в ЖК City Lake",
            "city": "Павлодар",
            "price": 210000,
            "rooms": "1",
            "area": 39,
            "floor": "7/10",
            "term": "от 6 месяцев",
            "description": "Светлая квартира рядом с набережной, новый ремонт и техника.",
            "image_url": "https://images.unsplash.com/photo-1494526585095-c41746248156?q=80&w=1200&auto=format&fit=crop",
            "owner_name": "Ильяс",
            "owner_phone": "+7 702 444 88 11",
            "owner_email": "ilyas.owner@mail.kz",
            "photos": [
                "https://images.unsplash.com/photo-1494526585095-c41746248156?q=80&w=1200&auto=format&fit=crop",
                "https://images.unsplash.com/photo-1484154218962-a197022b5858?q=80&w=1200&auto=format&fit=crop",
                "https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?q=80&w=1200&auto=format&fit=crop",
            ],
        },
        {
            "title": "2-комнатная в ЖК Tau City",
            "city": "Атырау",
            "price": 390000,
            "rooms": "2",
            "area": 62,
            "floor": "9/13",
            "term": "11+ месяцев",
            "description": "Тёплая квартира, закрытый двор, рядом бизнес-центр и школы.",
            "image_url": "https://images.unsplash.com/photo-1560185007-cde436f6a4d0?q=80&w=1200&auto=format&fit=crop",
            "owner_name": "Бекзат",
            "owner_phone": "+7 700 321 45 67",
            "owner_email": "bekzat.owner@mail.kz",
            "photos": [
                "https://images.unsplash.com/photo-1560185007-cde436f6a4d0?q=80&w=1200&auto=format&fit=crop",
                "https://images.unsplash.com/photo-1493809842364-78817add7ffb?q=80&w=1200&auto=format&fit=crop",
                "https://images.unsplash.com/photo-1560448204-603b3fc33ddc?q=80&w=1200&auto=format&fit=crop",
            ],
        },
    ]

    for listing in seed_data:
        existing = db.execute("SELECT id FROM listings WHERE title = ?", (listing["title"],)).fetchone()
        if existing is None:
            cursor = db.execute(
                """
                INSERT INTO listings (
                    title, city, price, rooms, area, floor, term, description, image_url,
                    owner_name, owner_phone, owner_email
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    listing["title"],
                    listing["city"],
                    listing["price"],
                    listing["rooms"],
                    listing["area"],
                    listing["floor"],
                    listing["term"],
                    listing["description"],
                    listing["image_url"],
                    listing["owner_name"],
                    listing["owner_phone"],
                    listing["owner_email"],
                ),
            )
            listing_id = cursor.lastrowid
        else:
            listing_id = existing["id"]
            db.execute(
                """
                UPDATE listings
                SET image_url = ?, city = ?, price = ?, rooms = ?, area = ?, floor = ?, term = ?, description = ?,
                    owner_name = ?, owner_phone = ?, owner_email = ?
                WHERE id = ?
                """,
                (
                    listing["image_url"],
                    listing["city"],
                    listing["price"],
                    listing["rooms"],
                    listing["area"],
                    listing["floor"],
                    listing["term"],
                    listing["description"],
                    listing["owner_name"],
                    listing["owner_phone"],
                    listing["owner_email"],
                    listing_id,
                ),
            )

        db.execute("DELETE FROM listing_photos WHERE listing_id = ?", (listing_id,))
        for index, image_url in enumerate(listing["photos"]):
            db.execute(
                "INSERT INTO listing_photos (listing_id, image_url, sort_order) VALUES (?, ?, ?)",
                (listing_id, image_url, index),
            )

    db.commit()
    db.close()


# Ensure database exists when app is loaded by WSGI (e.g., gunicorn on Render).
init_db()


@app.route("/set-language/<lang>")
def set_language(lang):
    if lang in TRANSLATIONS:
        session["lang"] = lang
    return redirect(request.referrer or url_for("index"))


@app.route("/")
def index():
    db = get_db()
    listings = db.execute("SELECT * FROM listings ORDER BY id DESC LIMIT 6").fetchall()
    return render_template("index.html", listings=listings)


@app.route("/catalog")
def catalog():
    city = request.args.get("city", "").strip()
    rooms = request.args.get("rooms", "").strip()
    max_price = request.args.get("max_price", "").strip()

    query = "SELECT * FROM listings WHERE 1=1"
    params = []
    if city:
        query += " AND city = ?"
        params.append(city)
    if rooms:
        query += " AND rooms = ?"
        params.append(rooms)
    if max_price.isdigit():
        query += " AND price <= ?"
        params.append(int(max_price))

    query += " ORDER BY id DESC"
    db = get_db()
    listings = db.execute(query, params).fetchall()
    cities = [row["city"] for row in db.execute("SELECT DISTINCT city FROM listings ORDER BY city").fetchall()]
    return render_template("catalog.html", listings=listings, cities=cities)


@app.route("/listing/<int:listing_id>", methods=["GET", "POST"])
def listing_detail(listing_id):
    db = get_db()
    listing = db.execute("SELECT * FROM listings WHERE id = ?", (listing_id,)).fetchone()
    if listing is None:
        flash("Объявление не найдено.")
        return redirect(url_for("catalog"))

    if request.method == "POST":
        sender_name = request.form.get("sender_name", "").strip()
        sender_email = request.form.get("sender_email", "").strip()
        message_text = request.form.get("message_text", "").strip()
        if not sender_name or not sender_email or not message_text:
            flash("Заполните все поля формы.")
        else:
            db.execute(
                """
                INSERT INTO messages (listing_id, sender_name, sender_email, message_text)
                VALUES (?, ?, ?, ?)
                """,
                (listing_id, sender_name, sender_email, message_text),
            )
            db.commit()
            flash("Сообщение отправлено владельцу.")
            return redirect(url_for("listing_detail", listing_id=listing_id))

    photos = db.execute(
        "SELECT image_url FROM listing_photos WHERE listing_id = ? ORDER BY sort_order, id",
        (listing_id,),
    ).fetchall()
    gallery = [photo["image_url"] for photo in photos] or [listing["image_url"]]
    return render_template("listing_detail.html", listing=listing, gallery=gallery)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not email or not password:
            flash("Введите email и пароль.")
            return render_template("register.html")

        db = get_db()
        exists = db.execute("SELECT id FROM users WHERE email = ?", (email,)).fetchone()
        if exists:
            flash("Пользователь с таким email уже существует.")
            return render_template("register.html")

        db.execute(
            "INSERT INTO users (email, password_hash, is_admin) VALUES (?, ?, 0)",
            (email, generate_password_hash(password)),
        )
        db.commit()
        flash("Регистрация успешна. Теперь войдите в систему.")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        db = get_db()
        user = db.execute("SELECT * FROM users WHERE email = ?", (email,)).fetchone()
        if user is None or not check_password_hash(user["password_hash"], password):
            flash("Неверный email или пароль.")
            return render_template("login.html")

        session["user_id"] = user["id"]
        session["user_email"] = user["email"]
        session["is_admin"] = bool(user["is_admin"])
        flash("Вы вошли в аккаунт.")
        return redirect(url_for("index"))

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("Вы вышли из аккаунта.")
    return redirect(url_for("index"))


@app.route("/create-listing", methods=["GET", "POST"])
@login_required
def create_listing():
    if request.method == "POST":
        form = {k: request.form.get(k, "").strip() for k in [
            "title", "city", "price", "rooms", "area", "floor", "term", "description",
            "image_url", "owner_name", "owner_phone", "owner_email"
        ]}
        if any(not value for value in form.values()):
            flash("Заполните все поля объявления.")
            return render_template("create_listing.html")
        if not form["price"].isdigit() or not form["area"].isdigit():
            flash("Цена и площадь должны быть числами.")
            return render_template("create_listing.html")

        db = get_db()
        db.execute(
            """
            INSERT INTO listings (
                title, city, price, rooms, area, floor, term, description, image_url,
                owner_name, owner_phone, owner_email, created_by
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                form["title"],
                form["city"],
                int(form["price"]),
                form["rooms"],
                int(form["area"]),
                form["floor"],
                form["term"],
                form["description"],
                form["image_url"],
                form["owner_name"],
                form["owner_phone"],
                form["owner_email"],
                session.get("user_id"),
            ),
        )
        db.commit()
        flash("Объявление создано.")
        return redirect(url_for("catalog"))

    return render_template("create_listing.html")


@app.route("/admin")
@admin_required
def admin_panel():
    db = get_db()
    users = db.execute("SELECT id, email, is_admin FROM users ORDER BY id DESC").fetchall()
    messages = db.execute(
        """
        SELECT m.id, m.sender_name, m.sender_email, m.message_text, m.created_at, l.title AS listing_title
        FROM messages m
        JOIN listings l ON l.id = m.listing_id
        ORDER BY m.id DESC
        """
    ).fetchall()
    return render_template("admin.html", users=users, messages=messages)


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000)),
        debug=os.environ.get("FLASK_DEBUG", "1") == "1",
    )
