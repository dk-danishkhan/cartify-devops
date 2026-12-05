from flask import (
    Flask, render_template, redirect,
    url_for, session, request, flash
)

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-development-key"

# Sample product catalogue
PRODUCTS = [
    {
        "id": 1,
        "name": "Wireless Headphones",
        "price": 1999,
        "description": "Premium wireless headphones with clear sound.",
        "emoji": "🎧"
    },
    {
        "id": 2,
        "name": "Smart Watch",
        "price": 2499,
        "description": "A stylish smartwatch for everyday use.",
        "emoji": "⌚"
    },
    {
        "id": 3,
        "name": "Laptop Backpack",
        "price": 999,
        "description": "Durable backpack for work and travel.",
        "emoji": "🎒"
    },
    {
        "id": 4,
        "name": "Bluetooth Speaker",
        "price": 1499,
        "description": "Portable speaker with powerful sound.",
        "emoji": "🔊"
    },
    {
        "id": 5,
        "name": "Mechanical Keyboard",
        "price": 2999,
        "description": "Comfortable mechanical keyboard.",
        "emoji": "⌨️"
    },
    {
        "id": 6,
        "name": "Gaming Mouse",
        "price": 799,
        "description": "Responsive mouse for gaming and work.",
        "emoji": "🖱️"
    }
]


@app.route("/")
def home():
    return render_template("index.html", products=PRODUCTS)


@app.route("/product/<int:product_id>")
def product(product_id):
    item = next(
        (p for p in PRODUCTS if p["id"] == product_id),
        None
    )

    if item is None:
        return "Product not found", 404

    return render_template("product.html", product=item)


@app.route("/add-to-cart/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    item = next(
        (p for p in PRODUCTS if p["id"] == product_id),
        None
    )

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
        item = next(
            (p for p in PRODUCTS if p["id"] == int(product_id)),
            None
        )

        if item:
            subtotal = item["price"] * quantity
            cart_items.append({
                **item,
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
    return {"status": "healthy", "application": "Cartify"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
