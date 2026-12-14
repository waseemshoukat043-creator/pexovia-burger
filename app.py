from datetime import datetime, timezone
from functools import wraps
import hmac
import json
import os
import secrets

from flask import Flask, abort, flash, g, redirect, render_template, request, session, url_for
import psycopg

from dsa import Queue, Stack, build_category_tree, linear_search, merge_sort

def load_env_file():
    env_path = os.path.join(os.path.dirname(__file__), ".env")
    if not os.path.isfile(env_path):
        return
    with open(env_path, "r", encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip(chr(34)).strip(chr(39))
            if key:
                os.environ.setdefault(key, value)


load_env_file()


app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["DATABASE_URL"] = os.environ.get("DATABASE_URL") or os.environ.get("SUPABASE_DB_URL")
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["SESSION_COOKIE_SECURE"] = os.environ.get(
    "SESSION_COOKIE_SECURE", "true" if os.environ.get("VERCEL") else "false"
).lower() == "true"

CATEGORIES = ("Burgers", "Fries", "Pasta", "Appetizers", "Meals", "Milkshakes", "Beverages")
IMAGE_ROOT = "https://images.unsplash.com/"
PRODUCTS = [
    {"id": 1, "name": "Bunora Signature Smash", "description": "Two smashed beef patties, cheddar, pickles and our signature sauce.", "price": 899, "category": "Burgers", "image": IMAGE_ROOT + "photo-1568901346375-23c9450c58cd?auto=format&fit=crop&w=900&q=85"},
    {"id": 2, "name": "Smoky BBQ Melt", "description": "Grilled beef, smoky barbecue glaze, cheddar and crispy onions.", "price": 1099, "category": "Burgers", "image": IMAGE_ROOT + "photo-1553979459-d2229ba7433a?auto=format&fit=crop&w=900&q=85"},
    {"id": 3, "name": "Crispy Chicken Club", "description": "Crunchy chicken, crisp lettuce, tomato and pepper mayo.", "price": 849, "category": "Burgers", "image": IMAGE_ROOT + "photo-1606755962773-d324e0a13086?auto=format&fit=crop&w=900&q=85"},
    {"id": 4, "name": "Garden Stack", "description": "A hearty plant-based patty with avocado, greens and herb sauce.", "price": 799, "category": "Burgers", "image": IMAGE_ROOT + "photo-1520072959219-c595dc870360?auto=format&fit=crop&w=900&q=85"},
    {"id": 5, "name": "Golden Sea Salt Fries", "description": "Crisp-cut potatoes tossed with sea salt and fresh herbs.", "price": 349, "category": "Fries", "image": IMAGE_ROOT + "photo-1573080496219-bb080dd4f877?auto=format&fit=crop&w=900&q=85"},
    {"id": 6, "name": "Loaded Truffle Fries", "description": "Golden fries with parmesan, truffle sauce and chives.", "price": 549, "category": "Fries", "image": IMAGE_ROOT + "photo-1630384060421-cb20d0e0649d?auto=format&fit=crop&w=900&q=85"},
    {"id": 7, "name": "Creamy Alfredo Pasta", "description": "Silky parmesan cream, mushrooms and ribbons of fettuccine.", "price": 899, "category": "Pasta", "image": IMAGE_ROOT + "photo-1473093295043-cdd812d0e601?auto=format&fit=crop&w=900&q=85"},
    {"id": 8, "name": "Spicy Tomato Arrabbiata", "description": "Slow-simmered tomato, garlic, chili and fresh basil.", "price": 799, "category": "Pasta", "image": IMAGE_ROOT + "photo-1551183053-bf91a1d81141?auto=format&fit=crop&w=900&q=85"},
    {"id": 9, "name": "Crispy Onion Rings", "description": "Golden battered onion rings served with house dipping sauce.", "price": 399, "category": "Appetizers", "image": IMAGE_ROOT + "photo-1639024471283-03518883512d?auto=format&fit=crop&w=900&q=85"},
    {"id": 10, "name": "Loaded Nachos", "description": "Crunchy corn chips, melted cheese, salsa and jalapeños.", "price": 599, "category": "Appetizers", "image": IMAGE_ROOT + "photo-1513456852971-30c0b8199d4d?auto=format&fit=crop&w=900&q=85"},
    {"id": 11, "name": "The Bunora Meal", "description": "Signature smash burger, golden fries and a chilled drink.", "price": 1299, "category": "Meals", "image": IMAGE_ROOT + "photo-1550547660-d9450f859349?auto=format&fit=crop&w=900&q=85"},
    {"id": 12, "name": "Crispy Chicken Meal", "description": "Crispy chicken burger with fries and a refreshing drink.", "price": 1199, "category": "Meals", "image": IMAGE_ROOT + "photo-1561758033-d89a9ad46330?auto=format&fit=crop&w=900&q=85"},
    {"id": 13, "name": "Classic Vanilla Shake", "description": "Thick vanilla bean milkshake finished with whipped cream.", "price": 499, "category": "Milkshakes", "image": IMAGE_ROOT + "photo-1572490122747-3968b75cc699?auto=format&fit=crop&w=900&q=85"},
    {"id": 14, "name": "Strawberry Cream Shake", "description": "Real strawberry, creamy milk and a little pink happiness.", "price": 549, "category": "Milkshakes", "image": IMAGE_ROOT + "photo-1553787499-6f9133860278?auto=format&fit=crop&w=900&q=85"},
    {"id": 15, "name": "Orange Fizz", "description": "A bright, sparkling orange cooler served ice cold.", "price": 249, "category": "Beverages", "image": IMAGE_ROOT + "photo-1513556754674-bebce9306f13?auto=format&fit=crop&w=900&q=85"},
    {"id": 16, "name": "Fresh Lemon Iced Tea", "description": "Brewed black tea, fresh lemon and a touch of sweetness.", "price": 249, "category": "Beverages", "image": IMAGE_ROOT + "photo-1499638309848-e9968540da83?auto=format&fit=crop&w=900&q=85"},
]

ADDONS = {
    "cheese": {"name": "Extra cheese", "price": 100},
    "mushrooms": {"name": "Sauteed mushrooms", "price": 120},
    "patty": {"name": "Extra patty", "price": 300},
    "sauce": {"name": "Signature sauce", "price": 50},
    "jalapenos": {"name": "Jalapenos", "price": 60},
    "onions": {"name": "Crispy onions", "price": 70},
}
ORDER_STATUSES = ("Received", "Preparing", "Ready", "Completed", "Cancelled")


def _database_enabled():
    return bool(app.config.get("DATABASE_URL"))


def _connect_database():
    return psycopg.connect(
        app.config["DATABASE_URL"],
        sslmode=os.environ.get("DB_SSLMODE", "require"),
        row_factory=psycopg.rows.dict_row,
    )


def get_products(include_inactive=False):
    if "products" not in g:
        if _database_enabled():
            with _connect_database() as connection:
                rows = connection.execute(
                    "SELECT id, name, description, price, category, image_url AS image, active "
                    "FROM menu_products ORDER BY id"
                ).fetchall()
            catalog = []
            for row in rows:
                price = int(row["price"])
                if price != row["price"] or not 1 <= price <= 100000:
                    raise ValueError("The menu contains an invalid server-side price.")
                catalog.append({**dict(row), "price": price})
            g.products = catalog
        else:
            g.products = [dict(product, active=True) for product in PRODUCTS]
    return g.products if include_inactive else [product for product in g.products if product["active"]]


def get_product(product_id):
    return next((product for product in get_products() if product["id"] == product_id), None)


def _normalized_cart():
    cart = session.get("cart", [])
    if isinstance(cart, dict):
        lines = []
        for product_id, quantity in cart.items():
            try:
                product_id, quantity = int(product_id), min(max(int(quantity), 0), 20)
            except (TypeError, ValueError):
                continue
            if quantity and get_product(product_id):
                lines.append({
                    "line_id": (1 << 60) + secrets.randbelow(1 << 60),
                    "product_id": product_id,
                    "qty": quantity,
                    "addon_ids": [],
                })
        session["cart"] = lines
        cart = lines
    if not isinstance(cart, list):
        session["cart"] = []
        return []
    return cart


def cart_items():
    products = {product["id"]: product for product in get_products()}
    items = []
    for line in _normalized_cart():
        try:
            product_id = int(line.get("product_id"))
            quantity = min(max(int(line.get("qty", 0)), 0), 20)
            line_id = int(line.get("line_id"))
        except (AttributeError, TypeError, ValueError):
            continue
        product = products.get(product_id)
        if not product or not quantity:
            continue
        raw_addons = line.get("addon_ids", [])
        if not isinstance(raw_addons, list):
            raw_addons = []
        addon_ids = list(dict.fromkeys(addon_id for addon_id in raw_addons if addon_id in ADDONS))
        addons = [{"id": addon_id, **ADDONS[addon_id]} for addon_id in addon_ids]
        unit_price = int(product["price"]) + sum(addon["price"] for addon in addons)
        items.append({
            **product,
            "line_id": line_id,
            "product_id": product_id,
            "qty": quantity,
            "addons": addons,
            "unit_price": unit_price,
            "subtotal": unit_price * quantity,
        })
    return items


def cart_total():
    return sum(item["subtotal"] for item in cart_items())


def _require_admin(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get("is_admin"):
            return redirect(url_for("admin_login", next=request.path))
        return view(*args, **kwargs)
    return wrapped


def _valid_admin_csrf():
    expected = session.get("admin_csrf_token", "")
    if not expected:
        return False
    return hmac.compare_digest(
        str(request.form.get("csrf_token", "")).encode("utf-8"),
        str(expected).encode("utf-8"),
    )


def _order_from_row(row, items):
    return {
        "number": row["order_number"],
        "customer": row["customer_name"],
        "email": row["customer_email"] or "",
        "phone": row["phone"],
        "address": row["address"],
        "items": items,
        "total": int(row["total"]),
        "status": row["status"],
        "created_at": row["created_at"],
    }


def _save_order(order):
    if not _database_enabled():
        return order
    with _connect_database() as connection:
        row = connection.execute(
            "INSERT INTO bunora_orders (order_number, customer_name, customer_email, phone, address, total, status) "
            "VALUES (%s, %s, %s, %s, %s, %s, 'Received') RETURNING id, created_at",
            (order["number"], order["customer"], order["email"], order["phone"], order["address"], order["total"]),
        ).fetchone()
        for item in order["items"]:
            connection.execute(
                "INSERT INTO bunora_order_items (order_id, product_id, item_name, quantity, unit_price, addons, line_total) "
                "VALUES (%s, %s, %s, %s, %s, %s::jsonb, %s)",
                (
                    row["id"], item["product_id"], item["name"], item["qty"], item["unit_price"],
                    json.dumps(item["addons"]), item["subtotal"],
                ),
            )
        connection.execute(
            "INSERT INTO bunora_order_status_history (order_id, status) VALUES (%s, 'Received')",
            (row["id"],),
        )
    order["created_at"] = row["created_at"].isoformat()
    order["status"] = "Received"
    return order


def _get_order(order_number):
    if _database_enabled():
        with _connect_database() as connection:
            order_row = connection.execute(
                "SELECT id, order_number, customer_name, customer_email, phone, address, total, status, created_at "
                "FROM bunora_orders WHERE order_number = %s",
                (order_number,),
            ).fetchone()
            if not order_row:
                return None
            item_rows = connection.execute(
                "SELECT item_name, quantity, unit_price, addons, line_total FROM bunora_order_items "
                "WHERE order_id = (SELECT id FROM bunora_orders WHERE order_number = %s) ORDER BY id",
                (order_number,),
            ).fetchall()
            history_rows = connection.execute(
                "SELECT status, created_at FROM bunora_order_status_history WHERE order_id = %s "
                "ORDER BY created_at ASC, id ASC",
                (order_row["id"],),
            ).fetchall()
        items = [{
            "name": item["item_name"], "qty": item["quantity"], "unit_price": int(item["unit_price"]),
            "addons": item["addons"], "subtotal": int(item["line_total"]),
        } for item in item_rows]
        history_stack = Stack()
        for history in history_rows:
            history_stack.push({"status": history["status"], "created_at": history["created_at"].isoformat()})
        history = []
        while history_stack:
            history.append(history_stack.pop())
        order = _order_from_row(order_row, items)
        order["status_history"] = history
        return order
    order = session.get("last_order")
    if order and hmac.compare_digest(order["number"].encode("utf-8"), order_number.encode("utf-8")):
        order.setdefault("status_history", [{"status": order.get("status", "Received"), "created_at": order.get("created_at", "")}])
        return order
    return None


@app.context_processor
def inject_globals():
    if getattr(g, "database_unavailable", False):
        cart = session.get("cart", [])
        if isinstance(cart, dict):
            raw_quantities = list(cart.values())
        elif isinstance(cart, list):
            raw_quantities = [line.get("qty", 0) for line in cart if isinstance(line, dict)]
        else:
            raw_quantities = []
        cart_count = sum(
            max(int(quantity), 0)
            for quantity in raw_quantities
            if str(quantity).isdigit()
        )
        items = []
    else:
        items = cart_items()
        cart_count = sum(item["qty"] for item in items)
    if "admin_csrf_token" not in session:
        session["admin_csrf_token"] = secrets.token_urlsafe(32)
    return {
        "cart_count": cart_count,
        "cart_total": sum(item["subtotal"] for item in items),
        "categories": CATEGORIES,
        "admin_csrf_token": session["admin_csrf_token"],
    }


@app.route("/")
def home():
    products = get_products()
    burgers = [product for product in products if product["category"] == "Burgers"]
    fries = next((product for product in products if product["category"] == "Fries"), None)
    drink = next(
        (product for product in reversed(products) if product["category"] == "Beverages"),
        None,
    )
    return render_template(
        "index.html",
        burgers=burgers,
        featured_products=[product for product in products if product["category"] != "Burgers"][:4],
        hero_fries=fries,
        hero_drink=drink,
    )


@app.route("/location", methods=["GET", "POST"])
def location():
    if request.method == "POST":
        address = request.form.get("address", "").strip()
        if not address:
            flash("Please enter your delivery location.", "error")
        else:
            session["location"] = address
            return redirect(url_for("menu"))
    return render_template("location.html")


@app.route("/menu")
def menu():
    if not session.get("location"):
        return redirect(url_for("location"))
    products = get_products()
    query = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    sort = request.args.get("sort", "featured")
    if category in CATEGORIES:
        products = linear_search(products, lambda product: product["category"] == category)
    if query:
        needle = query.casefold()
        products = linear_search(
            products,
            lambda product: needle in product["name"].casefold()
            or needle in product["description"].casefold()
            or needle in product["category"].casefold(),
        )
    if sort == "price-low":
        products = merge_sort(products, key=lambda product: product["price"])
    elif sort == "price-high":
        products = merge_sort(products, key=lambda product: product["price"], reverse=True)
    elif sort == "name":
        products = merge_sort(products, key=lambda product: product["name"].casefold())
    return render_template(
        "menu.html",
        products=products,
        query=query,
        selected_category=category,
        selected_sort=sort,
        category_tree=build_category_tree(get_products(), CATEGORIES),
    )


@app.route("/cart")
def cart():
    return render_template("cart.html", items=cart_items(), total=cart_total())


@app.route("/cart/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):
    if not session.get("location"):
        return redirect(url_for("location"))
    if not get_product(product_id):
        abort(404)
    addon_ids = list(dict.fromkeys(
        addon_id for addon_id in request.form.getlist("addons") if addon_id in ADDONS
    ))
    lines = _normalized_cart()
    matching_line = next(
        (
            line for line in lines
            if line.get("product_id") == product_id
            and line.get("addon_ids", []) == addon_ids
            and line.get("qty", 0) < 20
        ),
        None,
    )
    if matching_line:
        matching_line["qty"] += 1
    else:
        next_id = max(
            [int(line.get("line_id", 0)) for line in lines if isinstance(line, dict)] + [(1 << 60) - 1]
        ) + 1
        lines.append({"line_id": next_id, "product_id": product_id, "qty": 1, "addon_ids": addon_ids})
    session["cart"] = lines
    flash("Item added to your cart.", "success")
    return redirect(request.referrer or url_for("menu"))


@app.route("/cart/update/<int:product_id>", methods=["POST"])
def update_cart(product_id):
    cart = _normalized_cart()
    try:
        quantity = int(request.form.get("qty", 1))
    except (TypeError, ValueError):
        quantity = 1
    line = next((entry for entry in cart if entry.get("line_id") == product_id), None)
    if line is None:
        line = next((entry for entry in cart if entry.get("product_id") == product_id), None)
    if line:
        if quantity <= 0:
            cart.remove(line)
        else:
            line["qty"] = min(quantity, 20)
    session["cart"] = cart
    return redirect(url_for("cart"))


@app.route("/cart/remove/<int:product_id>", methods=["POST"])
def remove_from_cart(product_id):
    cart = _normalized_cart()
    updated = [entry for entry in cart if entry.get("line_id") != product_id]
    if len(updated) == len(cart):
        updated = [entry for entry in cart if entry.get("product_id") != product_id]
    session["cart"] = updated
    return redirect(url_for("cart"))


@app.route("/login", methods=["GET", "POST"])
def login():
    if not cart_items():
        flash("Add items to your cart before continuing.", "error")
        return redirect(url_for("menu") if session.get("location") else url_for("location"))
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        if not name or not email:
            flash("Please enter your name and email address.", "error")
        else:
            session["customer"] = {"name": name, "email": email}
            return redirect(url_for("checkout"))
    return render_template("login.html")


@app.route("/checkout", methods=["GET", "POST"])
def checkout():
    items = cart_items()
    if not items:
        return redirect(url_for("menu") if session.get("location") else url_for("location"))
    total = sum(item["subtotal"] for item in items)
    customer = session.get("customer", {})
    if request.method == "POST":
        name = request.form.get("name", "").strip() or customer.get("name", "")
        email = request.form.get("email", "").strip() or customer.get("email", "")
        phone = request.form.get("phone", "").strip()
        address = request.form.get("address", "").strip() or session.get("location", "")
        if not name or not phone or not address:
            flash("Please enter your name, phone number and delivery address.", "error")
        elif len(name) > 120 or len(phone) > 40 or len(address) > 500 or len(email) > 254:
            flash("Please check the length of your delivery details.", "error")
        else:
            order = {
                "number": "BN" + secrets.token_hex(8).upper(),
                "customer": name,
                "email": email,
                "phone": phone,
                "address": address,
                "items": items,
                "total": total,
                "status": "Received",
                "created_at": datetime.now(timezone.utc).isoformat(),
            }
            try:
                order = _save_order(order)
            except psycopg.Error:
                app.logger.exception("Unable to persist order %s.", order["number"])
                flash("We couldn't save your order right now. Please try again; your cart is unchanged.", "error")
                return render_template("checkout.html", items=items, total=total, customer=customer)
            session["last_order"] = order
            session["cart"] = []
            return redirect(url_for("confirmation"))
    return render_template("checkout.html", items=items, total=total, customer=customer)


@app.route("/confirmation")
def confirmation():
    order = session.get("last_order")
    if not order:
        return redirect(url_for("home"))
    return render_template("confirmation.html", order=order)


@app.route("/track", methods=["GET", "POST"])
def track_order():
    order = None
    if request.method == "POST":
        order_number = request.form.get("order_number", "").strip().upper()
        if not order_number or len(order_number) > 32:
            flash("Enter a valid order number.", "error")
        else:
            try:
                order = _get_order(order_number)
            except psycopg.Error:
                app.logger.exception("Unable to retrieve order status.")
                flash("Order tracking is temporarily unavailable. Please try again.", "error")
            else:
                if not order:
                    flash("We couldn't find an order with that number.", "error")
    return render_template("track.html", order=order)


@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "POST":
        if not _valid_admin_csrf():
            abort(400)
        password = request.form.get("password", "")
        admin_password = os.environ.get("ADMIN_PASSWORD", "")
        if not admin_password:
            flash("Admin access is not configured. Set ADMIN_PASSWORD in the environment.", "error")
        elif hmac.compare_digest(password.encode("utf-8"), admin_password.encode("utf-8")):
            session["is_admin"] = True
            target = request.args.get("next", "")
            return redirect(target if target.startswith("/admin") else url_for("admin_dashboard"))
        else:
            flash("Invalid admin password.", "error")
    return render_template("admin_login.html")


@app.route("/admin/logout", methods=["POST"])
@_require_admin
def admin_logout():
    if not _valid_admin_csrf():
        abort(400)
    session.pop("is_admin", None)
    return redirect(url_for("home"))


@app.route("/admin")
@_require_admin
def admin_dashboard():
    if not _database_enabled():
        flash("Admin data management requires Supabase PostgreSQL configuration.", "error")
        return render_template("admin.html", products=[], orders=[], stats=None)
    with _connect_database() as connection:
        stats_row = connection.execute(
            "SELECT COUNT(*) AS order_count, "
            "COALESCE(SUM(total) FILTER (WHERE status != 'Cancelled'), 0) AS revenue, "
            "COUNT(*) FILTER (WHERE status IN ('Received', 'Preparing')) AS open_orders "
            "FROM bunora_orders"
        ).fetchone()
        product_count = connection.execute("SELECT COUNT(*) AS product_count FROM menu_products WHERE active").fetchone()["product_count"]
        rows = connection.execute(
            "SELECT order_number, customer_name, phone, total, status, created_at FROM bunora_orders "
            "WHERE id IN (SELECT id FROM bunora_orders ORDER BY created_at DESC, id DESC LIMIT 50) "
            "ORDER BY created_at ASC, id ASC"
        ).fetchall()
    order_queue = Queue()
    for row in rows:
        order_queue.enqueue(row)
    queued_orders = []
    while order_queue:
        queued_orders.append(order_queue.dequeue())
    stats = {**dict(stats_row), "product_count": product_count}
    return render_template("admin.html", products=get_products(include_inactive=True), orders=queued_orders, stats=stats)


@app.route("/admin/menu", methods=["POST"])
@_require_admin
def admin_save_product():
    if not _valid_admin_csrf():
        abort(400)
    if not _database_enabled():
        abort(503)
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    category = request.form.get("category", "").strip()
    image = request.form.get("image", "").strip()
    try:
        price = int(request.form.get("price", ""))
    except ValueError:
        price = -1
    if not name or len(name) > 120 or len(description) > 500 or category not in CATEGORIES or not image or len(image) > 1000 or not 1 <= price <= 100000:
        flash("Enter a valid name, description, category, image URL and price (Rs. 1–100,000).", "error")
        return redirect(url_for("admin_dashboard"))
    product_id = request.form.get("product_id", "").strip()
    with _connect_database() as connection:
        if product_id:
            try:
                product_id = int(product_id)
            except ValueError:
                abort(400)
            connection.execute(
                "UPDATE menu_products SET name = %s, description = %s, category = %s, price = %s, image_url = %s "
                "WHERE id = %s",
                (name, description, category, price, image, product_id),
            )
        else:
            connection.execute(
                "INSERT INTO menu_products (name, description, category, price, image_url) VALUES (%s, %s, %s, %s, %s)",
                (name, description, category, price, image),
            )
    flash("Menu item saved.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/menu/<int:product_id>/toggle", methods=["POST"])
@_require_admin
def admin_toggle_product(product_id):
    if not _valid_admin_csrf():
        abort(400)
    if not _database_enabled():
        abort(503)
    with _connect_database() as connection:
        connection.execute("UPDATE menu_products SET active = NOT active WHERE id = %s", (product_id,))
    flash("Menu availability updated.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/orders/<order_number>/status", methods=["POST"])
@_require_admin
def admin_update_order(order_number):
    if not _valid_admin_csrf():
        abort(400)
    if not _database_enabled():
        abort(503)
    status = request.form.get("status", "")
    if status not in ORDER_STATUSES:
        abort(400)
    with _connect_database() as connection:
        row = connection.execute("UPDATE bunora_orders SET status = %s, updated_at = NOW() WHERE order_number = %s RETURNING id", (status, order_number)).fetchone()
        if not row:
            abort(404)
        connection.execute("INSERT INTO bunora_order_status_history (order_id, status) VALUES (%s, %s)", (row["id"], status))
    flash("Order status updated.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/logout", methods=["POST"])
def logout():
    session.pop("customer", None)
    return redirect(url_for("home"))


@app.errorhandler(404)
def not_found(_error):
    return render_template("404.html"), 404


@app.errorhandler(psycopg.Error)
def database_unavailable(_error):
    app.logger.exception("A PostgreSQL operation failed.")
    g.database_unavailable = True
    return render_template("service_unavailable.html"), 503


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)), debug=os.environ.get("FLASK_DEBUG") == "1")
