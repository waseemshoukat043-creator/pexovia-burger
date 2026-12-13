from flask import Flask, render_template, request, redirect, url_for, session, flash
from functools import wraps
import os

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'pexovia-demo-change-this-secret-key')

PRODUCTS = [
    {'id': 1, 'name': 'Classic Smash', 'description': 'Double smashed beef, cheddar, lettuce and house sauce.', 'price': 899, 'category': 'Beef', 'emoji': '🍔'},
    {'id': 2, 'name': 'BBQ Blaze', 'description': 'Smoky BBQ beef, crispy onion and melted cheese.', 'price': 1099, 'category': 'Beef', 'emoji': '🍔'},
    {'id': 3, 'name': 'Crispy Chicken', 'description': 'Golden crispy chicken, fresh lettuce and mayo.', 'price': 799, 'category': 'Chicken', 'emoji': '🍔'},
    {'id': 4, 'name': 'Firehouse Beef', 'description': 'Juicy beef patty with spicy sauce and jalapeños.', 'price': 1199, 'category': 'Beef', 'emoji': '🍔'},
    {'id': 5, 'name': 'Loaded Fries', 'description': 'Crispy fries topped with cheese and house seasoning.', 'price': 499, 'category': 'Sides', 'emoji': '🍟'},
    {'id': 6, 'name': 'Chilled Drink', 'description': 'A refreshing chilled drink.', 'price': 199, 'category': 'Drinks', 'emoji': '🥤'},
]


def cart_items():
    cart = session.get('cart', {})
    items = []
    for product in PRODUCTS:
        qty = int(cart.get(str(product['id']), 0))
        if qty:
            items.append({**product, 'qty': qty, 'subtotal': qty * product['price']})
    return items


def cart_total():
    return sum(item['subtotal'] for item in cart_items())


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if not session.get('customer'):
            session['next_after_login'] = url_for('checkout')
            return redirect(url_for('login'))
        return view(*args, **kwargs)
    return wrapped


@app.context_processor
def inject_globals():
    return {'cart_count': sum(int(v) for v in session.get('cart', {}).values()), 'cart_total': cart_total}


@app.route('/')
def home():
    return render_template('index.html')

@app.route('/location', methods=['GET', 'POST'])
def location():
    if request.method == 'POST':
        address = request.form.get('address', '').strip()
        if not address:
            flash('Please enter your delivery location.', 'error')
        else:
            session['location'] = address
            return redirect(url_for('menu'))
    return render_template('location.html')


@app.route('/menu')
def menu():
    if not session.get('location'):
        return redirect(url_for('location'))
    return render_template('menu.html', products=PRODUCTS)


@app.route('/cart')
def cart():
    if not session.get('location'):
        return redirect(url_for('location'))
    return render_template('cart.html', items=cart_items(), total=cart_total())

@app.route('/cart/add/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    if not session.get('location'):
        return redirect(url_for('location'))
    if not any(p['id'] == product_id for p in PRODUCTS):
        return redirect(url_for('menu'))
    cart = session.get('cart', {})
    key = str(product_id)
    cart[key] = int(cart.get(key, 0)) + 1
    session['cart'] = cart
    flash('Item added to your cart.', 'success')
    return redirect(request.referrer or url_for('menu'))


@app.route('/cart/update/<int:product_id>', methods=['POST'])
def update_cart(product_id):
    cart = session.get('cart', {})
    key = str(product_id)
    try:
        qty = int(request.form.get('qty', 1))
    except ValueError:
        qty = 1
    if qty <= 0:
        cart.pop(key, None)
    elif any(p['id'] == product_id for p in PRODUCTS):
        cart[key] = min(qty, 20)
    session['cart'] = cart
    return redirect(url_for('cart'))


@app.route('/cart/remove/<int:product_id>', methods=['POST'])
def remove_from_cart(product_id):
    cart = session.get('cart', {})
    cart.pop(str(product_id), None)
    session['cart'] = cart
    return redirect(url_for('cart'))


@app.route('/login', methods=['GET', 'POST'])
def login():
    if not cart_items():
        flash('Add items to your cart before login.', 'error')
        return redirect(url_for('menu') if session.get('location') else url_for('location'))
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        if not name or not email or not password:
            flash('Please complete all fields.', 'error')
        else:
            # Demo-only session login. No real account or password is stored.
            session['customer'] = {'name': name, 'email': email}
            return redirect(url_for('checkout'))
    return render_template('login.html')


@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    items = cart_items()
    if not items:
        return redirect(url_for('menu') if session.get('location') else url_for('location'))
    total = cart_total()
    if request.method == 'POST':
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip() or session.get('location', '')
        if not phone or not address:
            flash('Please enter phone number and delivery address.', 'error')
        else:
            order = {'number': 'PX' + str(10000 + (sum(items[i]['qty'] for i in range(len(items))) * 37) + total % 8999),
                     'customer': session['customer']['name'], 'phone': phone, 'address': address,
                     'items': items, 'total': total}
            session['last_order'] = order
            session['cart'] = {}
            return redirect(url_for('confirmation'))
    return render_template('checkout.html', items=items, total=total)


@app.route('/confirmation')
def confirmation():
    order = session.get('last_order')
    if not order:
        return redirect(url_for('home'))
    return render_template('confirmation.html', order=order)


@app.route('/logout', methods=['POST'])
def logout():
    session.pop('customer', None)
    return redirect(url_for('home'))


@app.errorhandler(404)
def not_found(_):
    return render_template('404.html'), 404


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=int(os.environ.get('PORT', 5000)), debug=True)
