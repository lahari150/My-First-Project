import os
from datetime import datetime
from functools import wraps

from flask import Flask, render_template, request, redirect, url_for, flash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("SECRET_KEY", "change-this-development-secret")
db_url = os.getenv("DATABASE_URL", "mysql+pymysql://root:password@localhost/ecommerce_tracking")
app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = "login"

ORDER_STATUSES = ["Order Placed", "Order Confirmed", "Packed", "Shipped", "Out for Delivery", "Delivered"]


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="customer", nullable=False)


class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Numeric(10, 2), nullable=False)
    stock = db.Column(db.Integer, default=0, nullable=False)


class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_code = db.Column(db.String(30), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Numeric(10, 2), nullable=False)
    payment_status = db.Column(db.String(30), default="Pending")
    status = db.Column(db.String(40), default="Order Placed")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    customer = db.relationship("User", backref="orders")
    product = db.relationship("Product")


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


def admin_required(view):
    @wraps(view)
    @login_required
    def wrapped(*args, **kwargs):
        if current_user.role != "admin":
            flash("Administrator access is required.", "danger")
            return redirect(url_for("index"))
        return view(*args, **kwargs)
    return wrapped


@app.route("/")
def index():
    products = Product.query.order_by(Product.name).all()
    return render_template("index.html", products=products)


@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name and email. Password must contain at least 8 characters.", "danger")
        elif User.query.filter_by(email=email).first():
            flash("An account with that email already exists.", "danger")
        else:
            user = User(name=name, email=email, password_hash=generate_password_hash(password))
            db.session.add(user)
            db.session.commit()
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login"))
    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash("Welcome back!", "success")
            return redirect(url_for("admin_dashboard" if user.role == "admin" else "index"))
        flash("Invalid email or password.", "danger")
    return render_template("login.html")


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("You have been logged out.", "info")
    return redirect(url_for("index"))


@app.route("/order/<int:product_id>", methods=["POST"])
@login_required
def place_order(product_id):
    product = db.session.get(Product, product_id)
    try:
        quantity = int(request.form.get("quantity", "1"))
    except ValueError:
        quantity = 0
    if not product or quantity < 1:
        flash("Please select a valid product quantity.", "danger")
    elif product.stock < quantity:
        flash("There is not enough stock for that quantity.", "danger")
    else:
        product.stock -= quantity
        order = Order(
            order_code=f"ORD-{datetime.utcnow().strftime('%y%m%d%H%M%S')}-{current_user.id}",
            user_id=current_user.id,
            product_id=product.id,
            quantity=quantity,
            total=product.price * quantity,
            status="Order Placed",
            payment_status="Pending"
        )
        db.session.add(order)
        db.session.commit()
        flash(f"Order placed. Your tracking ID is {order.order_code}.", "success")
        return redirect(url_for("my_orders"))
    return redirect(url_for("index"))


@app.route("/my-orders")
@login_required
def my_orders():
    orders = Order.query.filter_by(user_id=current_user.id).order_by(Order.created_at.desc()).all()
    return render_template("my_orders.html", orders=orders)


@app.route("/track", methods=["GET", "POST"])
def track_order():
    order = None
    if request.method == "POST":
        code = request.form.get("order_code", "").strip()
        order = Order.query.filter_by(order_code=code).first()
        if not order:
            flash("No order was found with that tracking ID.", "danger")
    return render_template("track.html", order=order, statuses=ORDER_STATUSES)


@app.route("/admin")
@admin_required
def admin_dashboard():
    orders = Order.query.order_by(Order.created_at.desc()).all()
    products = Product.query.order_by(Product.name).all()
    users = User.query.order_by(User.name).all()
    return render_template("admin.html", orders=orders, products=products, users=users, statuses=ORDER_STATUSES)


@app.route("/admin/products", methods=["POST"])
@admin_required
def add_product():
    name = request.form.get("name", "").strip()
    description = request.form.get("description", "").strip()
    try:
        price = float(request.form.get("price", "0"))
        stock = int(request.form.get("stock", "0"))
    except ValueError:
        price, stock = 0, -1
    if not name or not description or price <= 0 or stock < 0:
        flash("Enter valid product details, price and stock.", "danger")
    else:
        db.session.add(Product(name=name, description=description, price=price, stock=stock))
        db.session.commit()
        flash("Product added successfully.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/order/<int:order_id>", methods=["POST"])
@admin_required
def update_order(order_id):
    order = db.session.get(Order, order_id)
    new_status = request.form.get("status")
    payment_status = request.form.get("payment_status")
    if not order:
        flash("Order not found.", "danger")
    else:
        if new_status in ORDER_STATUSES:
            order.status = new_status
        if payment_status in ["Pending", "Paid", "Failed", "Refunded"]:
            order.payment_status = payment_status
        db.session.commit()
        flash("Order information updated.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/health")
def health():
    return {"status": "ok", "application": "E-Commerce Order Tracking System"}


if __name__ == "__main__":
    app.run(debug=True)
