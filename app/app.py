import os
from flask import (
    Flask, render_template, redirect,
    url_for, session, flash
)
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

app = Flask(__name__)

app.config["SECRET_KEY"] = os.environ.get(
    "CARTIFY_SECRET_KEY", "development-only-change-me"
)

app.config["SQLALCHEMY_DATABASE_URI"] = (
    f"mysql+pymysql://{os.environ.get('DB_USER', 'cartify_user')}:"
    f"{os.environ.get('DB_PASSWORD', '')}@"
    f"{os.environ.get('DB_HOST', 'db')}:"
    f"{os.environ.get('DB_PORT', '3306')}/"
    f"{os.environ.get('DB_NAME', 'cartify_db')}"
)

app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    price = db.Column(db.Integer, nullable=False)
    description = db.Column(db.String(500), nullable=False)
    emoji = db.Column(db.String(20), nullable=False)


def initialize_database():
    with app.app_context():
        db.create_all()

        if Product.query.count() == 0:
            products = [
                Product(
                    name="Wireless Headphones",
                    price=1999,
                    description="Premium wireless headphones with clear sound.",
                    emoji="🎧"
                ),
                Product(
                    name="Smart Watch",
                    price=2499,
                    description="A stylish smartwatch for everyday use.",
                    emoji="⌚"
                ),
                Product(
                    name="Laptop Backpack",
                    price=999,
                    description="Durable backpack for work and travel.",
                    emoji="🎒"
                ),
                Product(
                    name="Bluetooth Speaker",
                    price=1499,
                    description="Portable speaker with powerful sound.",
                    emoji="🔊"
                ),
                Product(
                    name="Mechanical Keyboard",
                    price=2999,
                    description="Comfortable mechanical keyboard.",
                    emoji="⌨️"
                ),
                Product(
                    name="Gaming Mouse",
                    price=799,
                    description="Responsive mouse for gaming and work.",
                    emoji="🖱️"
                )
            ]

            db.session.add_all(products)
            db.session.commit()


@app.route("/")
def home():
    products = Product.query.order_by(Product.id).all()
    return render_template("index.html", products=products)


@app.route("/product/<int:product_id>")
def product(product_id):
    item = db.session.get(Product, product_id)

    if item is None:
        return "Product not found", 404

    return render_template("product.html", product=item)


@app.route("/add-to-cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    item = db.session.get(Product, product_id)

    if item is None:
        flash("Product not found.", "error")
        return redirect(url_for("home"))

    cart = session.get("cart", {})
    key = str(product_id)
    cart[key] = cart.get(key, 0) + 1

    session["cart"] = cart
    flash("Product added to your cart!", "success")

    return redirect(url_for("cart"))


@app.route("/cart")
def cart():
    cart_items = []
    total = 0

    for product_id, quantity in session.get("cart", {}).items():
        item = db.session.get(Product, int(product_id))

        if item:
            subtotal = item.price * quantity

            cart_items.append({
                "id": item.id,
                "name": item.name,
                "price": item.price,
                "emoji": item.emoji,
                "quantity": quantity,
                "subtotal": subtotal
            })

            total += subtotal

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total
    )


@app.route("/remove-from-cart/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart = session.get("cart", {})
    cart.pop(str(product_id), None)
    session["cart"] = cart

    flash("Product removed from cart.", "success")
    return redirect(url_for("cart"))


@app.route("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
        return {
            "application": "Cartify",
            "status": "healthy",
            "database": "connected"
        }, 200
    except SQLAlchemyError:
        db.session.rollback()
        return {
            "application": "Cartify",
            "status": "unhealthy",
            "database": "disconnected"
        }, 503


# Initialize the database when the application starts.
initialize_database()
