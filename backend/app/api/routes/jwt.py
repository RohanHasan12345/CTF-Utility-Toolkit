# ==========================================================
# CTF UTILITY TOOLKIT - JWT API ROUTES
# ==========================================================
#
# This file exposes the JWT inspection functionality through
# a REST API endpoint.
#
# Architecture:
#
#     React Frontend
#            ↓
#     POST /jwt/inspect
#            ↓
#     This route
#            ↓
#     jwt_service.py
#            ↓
#     Decoded JWT information
#            ↓
#     JSON response
#
# The route handles HTTP-related responsibilities.
#
# The actual JWT decoding logic remains inside:
#
#     app/services/jwt_service.py
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

from fastapi import APIRouter, HTTPException

from pydantic import BaseModel, Field

from app.services.jwt_service import inspect_jwt


# ==========================================================
# CREATE ROUTER
# ==========================================================

router = APIRouter(
    prefix="/jwt",
    tags=["JWT"],
)


# ==========================================================
# REQUEST MODEL
# ==========================================================

class JWTInspectRequest(BaseModel):
    """
    Defines the JSON structure expected by the endpoint.

    Example:

        {
            "token": "eyJhbGciOi..."
        }
    """

    # The JWT supplied by the user.
    #
    # The length limit prevents unnecessarily huge requests.
    token: str = Field(
        ...,
        min_length=1,
        max_length=20_000,
        description="JWT token to decode and inspect.",
    )


# ==========================================================
# JWT INSPECTION ENDPOINT
# ==========================================================

@router.post("/inspect")
async def inspect_jwt_endpoint(
    request: JWTInspectRequest,
):
    """
    Decode and inspect a JWT.

    Endpoint:

        POST /jwt/inspect
    """

    try:

        # Call the deterministic JWT service.
        result = inspect_jwt(
            request.token
        )

        # Return the decoded information as JSON.
        return result

    except ValueError as error:

        # Convert validation/decoding errors into a clean
        # HTTP 400 response.
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error