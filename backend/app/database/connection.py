# ==========================================================
# DATABASE CONNECTION
# ==========================================================
# This file connects our FastAPI application to PostgreSQL
# using SQLAlchemy and the psycopg PostgreSQL driver.
# ==========================================================

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# ----------------------------------------------------------
# LOAD ENVIRONMENT VARIABLES
# ----------------------------------------------------------
# This loads values from the project's .env file.
# We will store DATABASE_URL there instead of writing the
# database password directly inside our Python code.
# ----------------------------------------------------------
load_dotenv()


# ----------------------------------------------------------
# GET DATABASE URL
# ----------------------------------------------------------
# DATABASE_URL tells SQLAlchemy:
#
# PostgreSQL → which driver → username/password → host → database
#
# Example:
# postgresql+psycopg://postgres:password@localhost:5432/ctf_toolkit
# ----------------------------------------------------------
DATABASE_URL = os.getenv('DATABASE_URL')

# ----------------------------------------------------------
# CHECK THAT DATABASE_URL EXISTS
# ----------------------------------------------------------
# If the variable is missing, the application should stop
# with a clear error instead of producing a confusing error
# later when trying to connect to PostgreSQL.
# ----------------------------------------------------------
if not DATABASE_URL:
    raise ValueError('DATABASE_URL is not set in .env file')

# ----------------------------------------------------------
# CREATE SQLALCHEMY ENGINE
# ----------------------------------------------------------
# The Engine is SQLAlchemy's main connection interface.
#
# It manages connections between our Python application
# and PostgreSQL.
# ----------------------------------------------------------
engine = create_engine(
    DATABASE_URL
)

# ----------------------------------------------------------
# CREATE DATABASE SESSION
# ----------------------------------------------------------
# A Session is what we will use later to:
#
# - read data
# - insert data
# - update data
# - delete data
#
# Each API request can get its own database session.
# ----------------------------------------------------------
session_local = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

# ----------------------------------------------------------
# DATABASE SESSION FUNCTION
# ----------------------------------------------------------
# This function creates a database session and makes sure
# it is closed after we finish using it.
#
# FastAPI will later use this with "Depends()" to provide
# database access to our API routes.
# ----------------------------------------------------------

def get_db():
    db = session_local()

    try:
        yield db

    finally:
        db.close()
