# ==========================================================
# AUTHENTICATION DEPENDENCY
# ==========================================================
#
# This file protects API endpoints using JWT authentication.
#
# Flow:
#
#     Request
#        ↓
#     Bearer JWT
#        ↓
#     Verify JWT
#        ↓
#     Get user ID
#        ↓
#     Find user in PostgreSQL
#        ↓
#     Return authenticated User
#
# If anything is invalid, the request is rejected.
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
import jwt

from app.database.connection import get_db
from app.database.models import User
from app.services.auth_service import JWT_SECRET, JWT_ALGORITHM


# ==========================================================
# BEARER TOKEN SECURITY
# ==========================================================
# This tells FastAPI to look for:
#
#     Authorization: Bearer <JWT>
#
# The token itself is provided by the frontend.
# ==========================================================

security = HTTPBearer()


# ==========================================================
# GET CURRENT USER
# ==========================================================
# This dependency verifies the JWT and returns the logged-in
# user from PostgreSQL.
#
# We will later use it like:
#
#     current_user: User = Depends(get_current_user)
# ==========================================================

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:

    # Get the JWT from the Authorization header.
    token = credentials.credentials

    try:

        # Decode and verify the JWT signature.
        payload = jwt.decode(
            token,
            JWT_SECRET,
            algorithms=[JWT_ALGORITHM]
        )

        # Get the user ID stored in the "sub" claim.
        user_id = payload.get("sub")

        # A JWT without a user ID is invalid.
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication token"
            )

    except jwt.ExpiredSignatureError:

        # The JWT has passed its expiration time.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication token has expired"
        )

    except jwt.InvalidTokenError:

        # The JWT is malformed or its signature is invalid.
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication token"
        )

    # Find the user associated with the JWT.
    user = (
        db.query(User)
        .filter(User.id == int(user_id))
        .first()
    )

    # The token may be valid but the user could have been
    # deleted from the database.
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="User not found"
        )

    # Return the authenticated user.
    return user