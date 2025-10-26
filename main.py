from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from pet_models import db, User, Pet, Service, Product, Feedback, Booking, Billing
from functools import wraps
from datetime import datetime

app = Flask(__name__)
app.secret_key = "your_secret_key_here"

# ----------------------
# Database config
# ----------------------
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///petshop.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    db.create_all()
    # Create default admin if not exists
    if not User.query.filter_by(email="admin@petshop.com").first():
        admin_user = User(
            username="Admin",
            email="admin@petshop.com",
            password=generate_password_hash("admin123"),
            role="admin"
        )
        db.session.add(admin_user)
        db.session.commit()

# ----------------------
# Access Helpers
# ----------------------
def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        user = User.query.get(user_id) if user_id else None
        if not user or user.role != 'admin':
            flash("Access denied! Admins only.", "danger")
            return redirect(url_for('login_page'))
        return f(*args, **kwargs)
    return decorated_function

def user_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = session.get('user_id')
        user = User.query.get(user_id) if user_id else None
        if not user or user.role != 'user':
            flash("Access denied! Users only.", "danger")
            return redirect(url_for('login_page', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

# ----------------------
# Authentication
# ----------------------
@app.route("/register", methods=['GET','POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])
        if User.query.filter_by(username=username).first():
            flash("Username already exists!", "danger")
            return redirect(url_for('register'))
        if User.query.filter_by(email=email).first():
            flash("Email already exists!", "danger")
            return redirect(url_for('register'))
        user = User(username=username, email=email, password=password, role='user')
        db.session.add(user)
        db.session.commit()
        flash("Account created! Please login.", "success")
        return redirect(url_for('login_page'))
    return render_template("register.html")

@app.route("/login", methods=['GET','POST'])
def login_page():
    next_page = request.args.get('next')
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['username'] = user.username
            flash("Login successful!", "success")
            return redirect(next_page or (url_for('admin_dashboard') if user.role == 'admin' else url_for('user_dashboard')))
        else:
            flash("Invalid email or password", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop('user_id', None)
    session.pop('username', None)
    flash("Logged out successfully", "success")
    return redirect(url_for('home'))

# ----------------------
# Home & Pages
# ----------------------
@app.route("/")
def home():
    pets = Pet.query.all()
    services = Service.query.all()
    products = Product.query.all()
    return render_template("home.html", pets=pets, services=services, products=products, datetime=datetime)

@app.route("/search")
def search():
    query = request.args.get('query', '').strip()
    if not query:
        flash("Please enter something to search!", "warning")
        return redirect(url_for('home'))

    # Only get items where query matches the name (or description if exists)
    pets = Pet.query.filter(Pet.name.ilike(f"%{query}%")).all()
    services = Service.query.filter(Service.name.ilike(f"%{query}%")).all()
    products = Product.query.filter(Product.name.ilike(f"%{query}%")).all()

    # Only pass non-empty lists to template
    results = {
        "pets": pets if pets else [],
        "services": services if services else [],
        "products": products if products else []
    }

    return render_template("search_results.html", query=query, results=results)

    



    
 


    

       


@app.route("/pets")
def pets_page():
    pets_list = Pet.query.all()
    
    # Check if pet is already booked and add a temporary attribute
    for pet in pets_list:
        booked = Booking.query.filter_by(pet_id=pet.id, payment_status="Paid").first()
        pet.is_sold = bool(booked)  # True if booked and paid, else False

    return render_template("pets.html", pets=pets_list)


@app.route("/services")
def services_page():
    services = Service.query.all()
    return render_template("services.html", services=services)

@app.route("/products")
def products_page():
    products = Product.query.all()
    return render_template("products.html", products=products)

@app.route("/contact")
def contact_page():
    return render_template("contact.html")

# ----------------------
# User Dashboard
# ----------------------
@app.route("/user/dashboard")
@user_required
def user_dashboard():
    user_id = session.get('user_id')
    user = User.query.get(user_id)
    bookings = Booking.query.filter_by(user_id=user_id).all()
    return render_template("user_dashboard.html", user=user, bookings=bookings)

# ----------------------
# Admin Dashboard
# ----------------------
@app.route("/admin/dashboard")
@admin_required
def admin_dashboard():
    pets = Pet.query.all()
    services = Service.query.all()
    products = Product.query.all()
    feedbacks = Feedback.query.all()
    bookings = Booking.query.all()
    return render_template("admin_dashboard.html", pets=pets, services=services,
                           products=products, feedbacks=feedbacks, bookings=bookings)

# ----------------------
# Admin CRUD for Pets
# ----------------------
@app.route("/admin/add_pet", methods=["GET", "POST"])
@admin_required
def add_pet():
    if request.method == "POST":
        name = request.form.get("name")
        pet_type = request.form.get("pet_type")
        age = request.form.get("age")
        price = request.form.get("price")
        image_url = request.form.get("image_url")

        new_pet = Pet(name=name, pet_type=pet_type, age=int(age), price=float(price), image_url=image_url)
        db.session.add(new_pet)
        db.session.commit()
        flash(f"{name} added successfully!", "success")
        return redirect(url_for("admin_dashboard"))
    return render_template("add_pet.html")

@app.route("/admin/edit_pet/<int:id>", methods=["GET", "POST"])
@admin_required
def edit_pet(id):
    pet = Pet.query.get_or_404(id)
    if request.method == "POST":
        pet.name = request.form.get("name")
        pet.pet_type = request.form.get("pet_type")
        pet.age = int(request.form.get("age"))
        pet.price = float(request.form.get("price"))
        pet.image_url = request.form.get("image_url")
        db.session.commit()
        flash(f"{pet.name} updated successfully!", "success")
        return redirect(url_for("admin_dashboard"))
    return render_template("edit_pet.html", pet=pet)

@app.route("/admin/delete_pet/<int:id>", methods=["POST"])
@admin_required
def delete_pet(id):
    pet = Pet.query.get_or_404(id)
    db.session.delete(pet)
    db.session.commit()
    flash(f"{pet.name} has been deleted.", "success")
    return redirect(url_for("admin_dashboard"))

# ----------------------
# Admin CRUD for Services
# ----------------------
@app.route("/admin/service/edit/<int:id>", methods=["GET","POST"])
@admin_required
def edit_service(id):
    service = Service.query.get_or_404(id)
    if request.method == 'POST':
        service.name = request.form['name']
        service.description = request.form['description']
        service.price = request.form['price']
        db.session.commit()
        return redirect(url_for('admin_dashboard'))
    return render_template('edit_service.html', service=service)

@app.route("/admin/service/delete/<int:id>", methods=['POST'])
@admin_required
def delete_service(id):
    service = Service.query.get_or_404(id)
    db.session.delete(service)
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

# ----------------------
# Admin CRUD for Products
# ----------------------
@app.route('/admin/product/add', methods=['GET','POST'])
@admin_required
def add_product():
    if request.method == 'POST':
        name = request.form['name']
        category = request.form['category']
        price = request.form['price']
        stock = request.form['stock']
        new_product = Product(name=name, category=category, price=price, stock=stock)
        db.session.add(new_product)
        db.session.commit()
        return redirect(url_for('admin_dashboard'))
    return render_template('add_product.html')

@app.route('/admin/product/edit/<int:id>', methods=['GET','POST'])
@admin_required
def edit_product(id):
    product = Product.query.get_or_404(id)
    if request.method == 'POST':
        product.name = request.form['name']
        product.category = request.form['category']
        product.price = request.form['price']
        product.stock = request.form['stock']
        db.session.commit()
        return redirect(url_for('admin_dashboard'))
    return render_template('edit_product.html', product=product)

@app.route('/admin/product/delete/<int:id>', methods=['POST'])
@admin_required
def delete_product(id):
    product = Product.query.get_or_404(id)
    db.session.delete(product)
    db.session.commit()
    return redirect(url_for('admin_dashboard'))

# ----------------------
# Feedback
# ----------------------
@app.route("/feedback", methods=['GET','POST'])
@user_required
def feedback_page():
    if request.method == 'POST':
        message = request.form['message']
        user_id = session.get('user_id')
        feedback = Feedback(user_id=user_id, message=message)
        db.session.add(feedback)
        db.session.commit()
        flash("Thank you for your feedback!", "success")
        return redirect(url_for('user_dashboard'))
    return render_template("feedback.html")

# ----------------------
# Booking & Billing
# ----------------------
@app.route("/book/<string:item_type>/<int:item_id>")
@user_required
def book_item(item_type, item_id):
    user_id = session.get('user_id')

    if item_type == "pet":
        pet = Pet.query.get_or_404(item_id)
        # Check if pet is already booked and paid
        if Booking.query.filter_by(pet_id=pet.id, payment_status="Paid").first():
            flash("Sorry, this pet is already booked!", "warning")
            return redirect(url_for('pets_page'))
        amount = pet.price
        booking = Booking(user_id=user_id, pet_id=pet.id, payment_status="Pending")
        db.session.add(booking)
        db.session.commit()
        # Optional: immediately mark pet as sold
        pet.is_sold = True
        db.session.commit()

    elif item_type == "service":
        service = Service.query.get_or_404(item_id)
        amount = service.price
        booking = Booking(user_id=user_id, service_id=service.id, payment_status="Pending")
        db.session.add(booking)
        db.session.commit()

    elif item_type == "product":
        product = Product.query.get_or_404(item_id)
        amount = product.price
        booking = Booking(user_id=user_id, product_id=product.id, payment_status="Pending")
        db.session.add(booking)
        db.session.commit()

    else:
        flash("Invalid item type!", "danger")
        return redirect(url_for('home'))

    # Create billing
    billing = Billing(booking_id=booking.id, amount=amount, payment_status="Pending")
    db.session.add(billing)
    db.session.commit()

    flash(f"{item_type.capitalize()} booked successfully! Amount: ₹{amount}", "success")
    return redirect(url_for('user_dashboard'))

        

    # Save booking
    db.session.add(booking)
    db.session.commit()

    # Create billing
    billing = Billing(booking_id=booking.id, amount=amount, payment_status="Pending")
    db.session.add(billing)
    db.session.commit()

    flash(f"{item_type.capitalize()} booked successfully! Amount: ₹{amount}", "success")
    return redirect(url_for('user_dashboard'))

@app.route("/admin/mark_paid/<int:booking_id>", methods=["POST"])
@admin_required
def mark_as_paid(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    booking.payment_status = "Paid"
    if booking.billing:
        booking.billing.payment_status = "Paid"
    db.session.commit()

    if request.headers.get("X-Requested-With") == "XMLHttpRequest":
        return jsonify({"success": True})

    flash(f"Payment for Booking #{booking_id} marked as Paid ✅", "success")
    return redirect(url_for('admin_dashboard'))

@app.route("/billing/<int:booking_id>")
@user_required
def billing_details(booking_id):
    billing = Billing.query.filter_by(booking_id=booking_id).first()
    if not billing:
        flash("No bill found for this booking!", "warning")
        return redirect(url_for("user_dashboard"))
    return render_template("billing_detail.html", billing=billing)

# ----------------------
# AI Chatbot
# ----------------------
# ----------------------
# AI Chatbot (Dynamic with Database)
# ----------------------
@app.route("/chat", methods=['POST'])
def chat():
    user_msg = request.json.get("message", "").lower().strip()
    reply = "I’m not sure about that. You can check our Help Center 🐾"

    # Greeting
    if any(greet in user_msg for greet in ["hello", "hi", "hey"]):
        reply = "Hello there! 🐾 How can I make your pet’s day better?"

    # Check for pets
    else:
        pet = Pet.query.filter(Pet.name.ilike(f"%{user_msg}%")).first()
        if pet:
            reply = (
                f"We have a pet called '{pet.name}' ({pet.pet_type}) "
                f"available for ₹{pet.price}. Check the Pets page to book! 🐶🐱"
            )

        # Check for services
        service = Service.query.filter(Service.name.ilike(f"%{user_msg}%")).first()
        if service:
            reply = (
                f"We offer '{service.name}' service! Price: ₹{service.price}. "
                "You can book it from the Services page 💇‍♂️🐾"
            )

        # Check for products
        product = Product.query.filter(Product.name.ilike(f"%{user_msg}%")).first()
        if product:
            reply = (
                f"We have '{product.name}' in stock for ₹{product.price}. "
                "Visit Products page to order 🍖🐾"
            )

        # Optional keyword-based hints
        if "groom" in user_msg and not service:
            reply = "We offer pet grooming! Check the Services page to book 💇🐶"
        elif "food" in user_msg and not product:
            reply = "Find tasty and healthy pet food in our Products section 🍖"

    return jsonify({"reply": reply})


# ----------------------
# Run App
# ----------------------
if __name__ == "__main__":
    app.run(debug=True)
