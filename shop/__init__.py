import json
import secrets
import sqlite3
from pathlib import Path

from flask import (
    Flask,
    abort,
    flash,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

from . import rules


def create_app(database=None):
    app = Flask(__name__)
    app.config.update(
        SECRET_KEY=secrets.token_hex(32),
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=16384,
    )
    if database is None:
        Path(app.instance_path).mkdir(exist_ok=True)
        database = Path(app.instance_path) / "store.sqlite"

    def db():
        if "db" not in g:
            g.db = sqlite3.connect(database)
        return g.db

    @app.teardown_appcontext
    def close(error):
        if "db" in g:
            g.db.close()

    with app.app_context():
        db().executescript("""
        CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, email TEXT UNIQUE, password TEXT);
        CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, owner INTEGER, address TEXT, items TEXT, amount INTEGER);
        """)

    @app.before_request
    def prepare():
        if "csrf" not in session:
            session["csrf"] = secrets.token_urlsafe(24)
        if request.method == "POST" and request.form.get("csrf") != session["csrf"]:
            abort(400)
        if request.endpoint in {
            "basket",
            "change",
            "checkout",
            "receipt",
        } and not session.get("uid"):
            return redirect(url_for("login"))

    app.jinja_env.filters["money"] = rules.money

    def page(view, **kwargs):
        cart = session.get("cart", {})
        return render_template(
            "store.html",
            view=view,
            cart=cart,
            amount=rules.total(cart),
            catalog=rules.CATALOG,
            **kwargs,
        )

    @app.get("/")
    def index():
        term = request.args.get("q", "")
        return page("catalog", products=rules.search(term), q=term)

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if request.method == "POST":
            email = rules.email(request.form.get("email", ""))
            password = request.form.get("password", "")
            if not email or not rules.valid_password(password):
                flash("Проверьте почту и пароль")
            else:
                try:
                    with db():
                        db().execute(
                            "INSERT INTO users(email,password) VALUES (?,?)",
                            (email, generate_password_hash(password)),
                        )
                except sqlite3.IntegrityError:
                    flash("Такая почта уже зарегистрирована")
                else:
                    flash("Аккаунт создан")
                    return redirect(url_for("login"))
        return page("register")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            row = (
                db()
                .execute(
                    "SELECT id,password FROM users WHERE email=?",
                    (rules.email(request.form.get("email", "")),),
                )
                .fetchone()
            )
            if row and check_password_hash(row[1], request.form.get("password", "")):
                session.clear()
                session["uid"] = row[0]
                return redirect(url_for("index"))
            flash("Неверная почта или пароль")
        return page("login")

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.get("/cart")
    def basket():
        return page("cart")

    @app.post("/cart/<sku>")
    def change(sku):
        if sku not in rules.CATALOG:
            abort(404)
        cart = session.get("cart", {})
        count = (
            rules.quantity(request.form["quantity"])
            if "quantity" in request.form
            else cart.get(sku, 0) + 1
        )
        if count is None or count > 9:
            flash("Доступно до 9 штук")
        elif count:
            cart[sku] = count
        else:
            cart.pop(sku, None)
        session["cart"] = cart
        return redirect(url_for("basket"))

    @app.post("/checkout")
    def checkout():
        cart = session.get("cart", {})
        address = request.form.get("address", "").strip()
        if not cart or not rules.valid_address(address):
            flash("Проверьте корзину и адрес")
            return redirect(url_for("basket"))
        with db():
            order = (
                db()
                .execute(
                    "INSERT INTO orders(owner,address,items,amount) VALUES (?,?,?,?)",
                    (session["uid"], address, json.dumps(cart), rules.total(cart)),
                )
                .lastrowid
            )
        session.pop("cart")
        return redirect(url_for("receipt", order=order))

    @app.get("/orders/<int:order>")
    def receipt(order):
        row = (
            db()
            .execute(
                "SELECT amount,address,items FROM orders WHERE id=? AND owner=?",
                (order, session["uid"]),
            )
            .fetchone()
        )
        if not row:
            abort(404)
        return page(
            "receipt",
            order=order,
            paid=row[0],
            address=row[1],
            items=json.loads(row[2]),
        )

    return app
