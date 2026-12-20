# ==========================================================
# CREATE DATABASE TABLES
# ==========================================================
# This script tells SQLAlchemy to create all tables defined
# in our models.py file inside PostgreSQL.
# ==========================================================
from app.database.connection import engine
from app.database.models import base

# ----------------------------------------------------------
# CREATE TABLES
# ----------------------------------------------------------
# Base.metadata contains information about every SQLAlchemy
# model we have created.
#
# create_all() checks PostgreSQL and creates the tables that
# do not already exist.
# ----------------------------------------------------------
base.metadata.create_all(bind=engine)

print("database tables created successfully")
