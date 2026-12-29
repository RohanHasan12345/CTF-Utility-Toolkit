"""
===========================================================
CTF UTILITY TOOLKIT - FASTAPI APPLICATION
===========================================================

This is the main entry point for our backend.

The responsibility of this file is mainly to:

1. Create the FastAPI application.
2. Configure CORS.
3. Register our API routers.
4. Provide basic health-check endpoints.

The actual CTF functionality is kept in separate service
and route files.
"""

from fastapi import FastAPI, Depends
from app.database.models import User
from fastapi.middleware.cors import CORSMiddleware
from app.database.connection import get_db# get_db provides a SQLAlchemy database session to our # FastAPI routes.
from app.database.models import base
from app.database.connection import engine

# Import the encoding router that we just created.
from app.api.routes.encoding import router as encoding_router
from app.api.routes.ciphers import router as ciphers_router
from app.api.routes.hashes import router as hashes_router
from app.api.routes.files import router as files_router
from app.api.routes.jwt import router as jwt_router
from app.api.routes.regex import router as regex_router
from app.api.routes.numbers import router as numbers_router
from app.api.routes.ai import router as ai_router
from app.api.routes.auth import router as auth_router
from app.api.routes.challenge import router as challenges_router
from app.api.routes.competition import router as competiton_router
from app.api.routes.instances import (
    router as instances_router,
    cleanup_expired_instances_loop,
)
import asyncio

# ==========================================================
# CREATE FASTAPI APPLICATION
# ==========================================================

app = FastAPI(
    title="CTF Utility Toolkit API",
    description=(
        "Backend API for a self-hosted CTF utility toolkit "
        "with deterministic cybersecurity tools and AI-assisted features."
    ),
    version="1.0.0",
)

# Create any database tables that do not already exist.
base.metadata.create_all(bind=engine)

# ==========================================================
# CORS CONFIGURATION
# ==========================================================

# CORS allows our React frontend, which runs on port 5173,
# to communicate with our FastAPI backend, which runs on
# port 8000.
#
# Without this configuration, the browser may block requests
# from the frontend to the backend.

app.add_middleware(
    CORSMiddleware,

        # Allow requests from our local React development server.
    allow_origins=[
        "http://localhost:4173",
        "http://127.0.0.1:4173",

        # Keep these for normal Vite development as well.
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],

    # Allow cookies/authorization information if we need
    # them in the future.
    allow_credentials=True,

    # Allow GET, POST, PUT, DELETE, etc.
    allow_methods=["*"],

    # Allow normal HTTP headers.
    allow_headers=["*"],
)


# ==========================================================
# REGISTER API ROUTERS
# ==========================================================

# This connects all routes inside encoding.py to our
# FastAPI application.
#
# Without this line, FastAPI would not know that our
# Base64 endpoints exist.

# ==========================================================
# REGISTER API ROUTERS
# ==========================================================

app.include_router(
    encoding_router,
    prefix="/api/encoding"
)

app.include_router(
    ciphers_router,
    prefix="/api/ciphers"
)

app.include_router(
    hashes_router,
    prefix="/api"
)

app.include_router(
    files_router,
    prefix="/api"
)

app.include_router(
    jwt_router,
    prefix="/api"
)

app.include_router(
    regex_router,
    prefix="/api"
)

app.include_router(
    numbers_router,
)

app.include_router(
    ai_router,
)

app.include_router(
    auth_router,
    prefix='/api'
)

app.include_router(
    challenges_router,
    prefix='/api'
)

app.include_router(
    competiton_router,
    prefix='/api'
)

app.include_router(
    instances_router,
    prefix='/api'
)
# ==========================================================
# ROOT ENDPOINT
# ==========================================================

@app.get("/")
async def root():
    """
    Basic endpoint used to confirm that the backend is
    running.
    """

    return {
        "message": "CTF Utility Toolkit API is running"
    }


# ==========================================================
# HEALTH CHECK ENDPOINT
# ==========================================================

@app.get("/api/health")
async def health_check():
    """
    Health-check endpoint.

    The frontend or Docker can use this endpoint to quickly
    determine whether the backend is alive.
    """

    return {
        "status": "healthy"
    }

# ==========================================================
# DATABASE CONNECTION TEST
# ==========================================================
# This endpoint asks FastAPI for a database session.
#
# If the session can be created successfully, it means:
#
# FastAPI → SQLAlchemy → psycopg → PostgreSQL
#
# is connected correctly.
# ==========================================================
@app.get('/api/db-test')
async def database_test(db = Depends(get_db)):
    users = db.query(User).all() #all records from the User table

    return {
        "status": "database connected",
        "user_count": len(users)
    }


@app.on_event("startup")
async def start_instance_cleanup_worker():
    # Reap expired challenge containers every 30 seconds.
    asyncio.create_task(cleanup_expired_instances_loop())
