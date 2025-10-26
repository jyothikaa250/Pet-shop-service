from pet_models import db, User, Pet, Service, Product
from flask import Flask
from werkzeug.security import generate_password_hash

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///petshop.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    db.drop_all()
    db.create_all()

    # ----- Admin user -----
    admin = User(
        username="admin",
        email="admin@petshop.com",
        password=generate_password_hash("admin123"),
        role="admin"
    )
    db.session.add(admin)

    # ----- Pets -----
    pets = [
        Pet(name="Buddy", pet_type="Dog", age=2, price=4500,
            image_url="https://images.unsplash.com/photo-1635088278032-8ff6d918cc49?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MzF8fGRvZyUyMDIlMjB5ZWFycyUyMG9sZHxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500"),
        Pet(name="Mittens", pet_type="Cat", age=3, price=2500,
            image_url="https://images.unsplash.com/photo-1548546738-8509cb246ed3?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTF8fGNhdHN8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500"),
        Pet(name="Goldie", pet_type="Fish", age=1, price=150,
            image_url="https://images.unsplash.com/photo-1674966545541-01716e9bd88b?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTk0fHxmaXNoZXN8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500"),
        Pet(name="Max", pet_type="Dog", age=4, price=5000,
            image_url="https://images.unsplash.com/photo-1555711123-e079203c8359?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mnx8bWF4JTIwZG9nfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500"),
        Pet(name="Luna", pet_type="Cat", age=1, price=2000,
            image_url="https://images.unsplash.com/photo-1702798834504-1e82ef4a6750?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MjZ8fHBlcmNpYW4lMjBjYXR8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500"),
        Pet(name="Bubbles", pet_type="Fish", age=2, price=100,
            image_url="https://plus.unsplash.com/premium_photo-1673515785730-67054ee2962c?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NjV8fGZpc2hlc3xlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500")
    ]
    db.session.add_all(pets)

    # ----- Services -----
    services = [
        Service(name="Pet Grooming", description="Professional grooming for your pets.",
                price=500, image_url="https://plus.unsplash.com/premium_photo-1663036401821-d60fe33f066f?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8NXx8cGV0JTIwZ3Jvb21pbmd8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500"),
        Service(name="Pet Boarding", description="Safe and comfortable boarding while you’re away.",
                price=1000, image_url="https://images.unsplash.com/photo-1715082762766-b543787acf9d?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTV8fHBldCUyMGJvYXJkaW5nfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500"),
        Service(name="Pet Taxi", description="Reliable transportation for your pets.",
                price=300, image_url="https://images.unsplash.com/photo-1690728577803-c80e79613822?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTV8fHBldCUyMHRheGl8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500"),
        Service(name="Pet Training", description="Expert training sessions for your pets.",
                price=800, image_url="https://images.unsplash.com/photo-1755259995123-8750240b866e?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTJ8fHBldCUyMHRyYWluaW5nfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500"),
        Service(name="Pet Sitting", description="We take care of your pets when you are busy.",
                price=400, image_url="https://images.unsplash.com/photo-1651491537646-5ac5c8a97139?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTF8fHBldCUyMHNpdHRpbmd8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500"),
        Service(name="Pet Supplies Delivery", description="Delivery of pet food, toys, and essentials.",
                price=150, image_url="https://images.unsplash.com/photo-1615678815958-5910c6811c25?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Mjd8fHBldCUyMHN1cHBsaWVzJTIwZGVsaXZlcnl8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500")
    ]
    db.session.add_all(services)

    # ----- Products -----
    products = [
        Product(name="Dog Toy", category="Toy", price=10, stock=50,
                image_url="https://images.unsplash.com/photo-1598628461950-268968751a2e?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTR8fGRvZyUyMHRveXxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500"),
        Product(name="Cat Food", category="Food", price=15, stock=30,
                image_url="https://images.unsplash.com/photo-1558993457-4bc6ec2c3734?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MzF8fGNhdCUyMGZvb2R8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500"),
        Product(name="Fish Tank", category="Accessories", price=50, stock=10,
                image_url="https://images.unsplash.com/photo-1578313097818-dfe8d38aa758?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTF8fGZpc2glMjB0YW5rfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500"),
        Product(name="Leash", category="Accessories", price=20, stock=40,
                image_url="https://images.unsplash.com/photo-1731277404831-8a2c13cc0d81?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8N3x8bGVhc2h8ZW58MHx8MHx8fDA%3D&auto=format&fit=crop&q=60&w=500"),
        Product(name="Cat Scratcher", category="Toy", price=25, stock=20,
                image_url="https://images.unsplash.com/photo-1636543459633-53c7216fee3c?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8MTJ8fGNhdCUyMHNjcmF0Y2hlcnxlbnwwfHwwfHx8MA%3D%3D&auto=format&fit=crop&q=60&w=500"),
        Product(name="Dog Bed", category="Accessories", price=100, stock=15,
                image_url="https://images.unsplash.com/photo-1492748046438-4b6d9ebe0c11?ixlib=rb-4.1.0&ixid=M3wxMjA3fDB8MHxzZWFyY2h8Nnx8ZG9nJTIwYmVkfGVufDB8fDB8fHww&auto=format&fit=crop&q=60&w=500")
    ]
    db.session.add_all(products)

    db.session.commit()
    print("🎉 Database seeded with pets, services, and products!")
