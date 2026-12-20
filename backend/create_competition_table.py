from app.database.connection import engine
from app.database.models import base

base.metadata.create_all(bind=engine)        # create_all() checks the database and creates any tables that do not already exist.
print("Database tables created successfully!")