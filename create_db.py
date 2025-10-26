# create_db.py
from sqlalchemy import create_engine
from models import Base

engine = create_engine('sqlite:///petshop.db')

# Create all tables
Base.metadata.create_all(engine)

print("✅ Database created with all tables!")
