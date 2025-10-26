from flask import Flask
from flask_sqlalchemy import SQLAlchemy

# ----- Flask app setup -----
app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///petshop.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# ----- Models -----
class Pet(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    pet_type = db.Column(db.String(20))
    age = db.Column(db.Integer)
    price = db.Column(db.Float)
    image = db.Column(db.String(500))

class Service(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    price = db.Column(db.Float)
    description = db.Column(db.String(200))

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    category = db.Column(db.String(50))
    price = db.Column(db.Float)
    stock = db.Column(db.Integer)

# ----- Reset & seed database -----
with app.app_context():
    db.drop_all()
    db.create_all()
    print("✅ Database reset!")

    # Seed pets
    pets = [
        Pet(name="Buddy", pet_type="Dog", age=2, price=100,
            image="https://plus.unsplash.com/premium_photo-1668606717900-0ecf91e55655?w=500&auto=format&fit=crop&q=60"),
        Pet(name="Mittens", pet_type="Cat", age=3, price=80,
            image="https://images.unsplash.com/photo-1592194996308-7b43878e84a6?w=500&auto=format&fit=crop&q=60"),
        Pet(name="Charlie", pet_type="Dog", age=1, price=120,
            image="https://plus.unsplash.com/premium_photo-1694819488591-a43907d1c5cc?w=500&auto=format&fit=crop&q=60"),
        Pet(name="Luna", pet_type="Cat", age=2, price=90,
            image="https://images.unsplash.com/photo-1455970022149-a8f26b6902dd?w=500&auto=format&fit=crop&q=60")
    ]
    db.session.add_all(pets)

    # Seed services
    services = [
        Service(name="Grooming", price=20, description="Professional grooming for your pet"),
        Service(name="Vaccination", price=15, description="Keep your pet healthy and safe")
    ]
    db.session.add_all(services)

    # Seed products
    products = [
        Product(name="Dog Toy", category="Toy", price=10, stock=50),
        Product(name="Cat Food", category="Food", price=15, stock=30)
    ]
    db.session.add_all(products)

    db.session.commit()
    print("🎉 Database seeded successfully!\n")

    # Print all pets
    print("🐾 Pets in database:")
    for pet in Pet.query.all():
        print(f"{pet.id}: {pet.name} | {pet.pet_type} | ${pet.price} | {pet.image}")
