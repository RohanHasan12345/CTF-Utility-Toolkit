# ==========================================================
# CTF UTILITY TOOLKIT - AUTHENTICATION JWT SERVICE
# ==========================================================
#
# This file handles JWT tokens used for USER AUTHENTICATION.
#
# IMPORTANT:
#
# This is separate from jwt_service.py.
#
# jwt_service.py
#     → Inspects/decodes JWTs for the CTF toolkit.
#
# auth_service.py
#     → Creates and verifies secure login tokens.
# ==========================================================
import os
from datetime import datetime, timedelta, timezone
import jwt
from dotenv import load_dotenv

# LOAD ENVIRONMENT VARIABLES
load_dotenv()
JWT_SECRET = os.getenv("JWT_SECRET")
if not JWT_SECRET:
    raise ValueError("JWT_SECRET IS NOT IN THE .env FILE")

# JWT SETTINGS
JWT_ALGORITHM = "HS256"
JWT_EXPIRE_MINUTES = 60

# ==========================================================
# CREATE ACCESS TOKEN
# ==========================================================
# This function creates a JWT after successful login.
#
# The "sub" claim stores the user's ID.
# The "username" claim stores the username.
# The "is_admin" claim tells us whether the user is an admin.
# ==========================================================
def create_access_token(user_id: int, username: str, is_admin: bool) ->str:
     # Calculate when the token should expire.
    expires_at = datetime.now(timezone.utc) + timedelta(minutes=JWT_EXPIRE_MINUTES)

    # Create the information that will be stored inside
    # the JWT payload.
    payload = {
        "sub": str(user_id),
        "username": username,
        "is_admin": is_admin,
        "exp": expires_at
    }

    # Sign the payload using our secret key and algorithm.
    token = jwt.encode(
        payload,
        JWT_SECRET,
        algorithm=JWT_ALGORITHM
    )

    return token
