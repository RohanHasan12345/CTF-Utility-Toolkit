# ==========================================================
# AUTHENTICATION ROUTES
# ==========================================================
# This file contains endpoints related to user
# authentication, starting with user registration.
# ==========================================================
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

# ----------------------------------------------------------
# CREATE ROUTER
# ----------------------------------------------------------
# This router will contain authentication-related endpoints.
# ----------------------------------------------------------
router = APIRouter(
    prefix='/auth',
    tags=["Authentication"]
)

# ==========================================================
# USER REGISTRATION
# ==========================================================
# POST /api/auth/register
#
# Creates a new participant account.
# ==========================================================
from app.models.authentication import RegistrationRequest
from app.database.connection import get_db
@router.post("/register")
async def register(
    data: RegistrationRequest,
    db: Session = Depends(get_db)
):
    # ------------------------------------------------------
    # CHECK WHETHER USERNAME ALREADY EXISTS
    # ------------------------------------------------------
    from app.database.models import User
    existing_username = (db.query(User).filter(data.username == User.username).first())

    if existing_username:
        raise HTTPException(
            status_code=400,
            detail = "Username already exists!"
        )

    # CHECK WHETHER EMAIL ALREADY EXISTS
    existing_email = (
        db.query(User).filter(data.email == User.email).first()
    )
    if existing_username:
        raise HTTPException(
            status_code=400,
            detail = "EMAIL already exists!"
        )

    # HASH THE PASSWORD
    from app.core.password import hash_password
    password = hash_password(data.password)

    # CREATE USER OBJECT
    new_user = User(
        username = data.username,
        email = data.email,
        password_hash = password,
        is_admin = False
    )

     # SAVE USER TO DATABASE
    # add() → puts the object into the current session
    # commit() → permanently saves it to PostgreSQL
    # refresh() → gets generated values such as the user ID
    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # RETURN RESPONSE
    # ------------------------------------------------------
    # Never return the password or password_hash to the
    # frontend.
    return {
        "message": "User registered successfully",
        "user":{
            "id": new_user.id,
            "username": new_user.username,
            "email": new_user.email,
            "is_admin": new_user.is_admin
        }
    }


# ==========================================================
# LOGIN ENDPOINT
# ==========================================================
# This endpoint:
# 1. Finds the user in the database
# 2. Checks the entered password against the stored hash
# 3. Returns basic user information if the password is correct
#
# We will add JWT token creation in the next step.
# ==========================================================
from app.models.authentication import LoginRequest
@router.post('/login')
async def login(
    data: LoginRequest,
    db: Session = Depends(get_db)
):
    # Find the user using the username entered during login
    from app.database.models import User
    user = (
        db.query(User).filter(data.username == User.username).first()
    )

    # If no user exists with this username, reject the login
    if not user:
        raise HTTPException(status_code=401, detail='Invalid Username or password')

    # Compare the entered password with the stored bcrypt hash
    from app.core.password import verify_password
    password_correct = verify_password(data.password, user.password_hash)

    # If the password does not match, reject the login
    if not password_correct:
        raise HTTPException(status_code=401, detail='Invalid Username or password')

    # ==========================================================
    # CREATE ACCESS TOKEN
    # ==========================================================
    # The password has already been verified.
    # Now we create a signed JWT containing the user's identity.
    # ==========================================================
    from app.services.auth_service import create_access_token
    access_token = create_access_token(
        user_id=user.id,
        username=user.username,
        is_admin=user.is_admin
    )


    # ==========================================================
    # RETURN LOGIN RESPONSE
    # ==========================================================
    # The frontend receives the token and will later send it
    # with requests that require authentication.
    # ==========================================================

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "is_admin": user.is_admin
        }
    }


# ==========================================================
# GET CURRENT USER
# ==========================================================
# This endpoint is protected.
#
# The client must send:
#
#     Authorization: Bearer <JWT>
#
# get_current_user() verifies the token before allowing
# the request to reach this endpoint.
# ==========================================================
from app.core.auth import get_current_user
from app.database.models import User

@router.get('/me')
async def get_me(current_user: User=Depends(get_current_user)):
    # Return information about the currently authenticated user.
    return {
        "id": current_user.id,
        "username": current_user.username,
        "email": current_user.email,
        "is_admin": current_user.is_admin
    }
