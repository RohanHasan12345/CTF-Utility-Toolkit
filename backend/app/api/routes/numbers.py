# ==========================================================
# CTF UTILITY TOOLKIT - NUMBER API ROUTES
# ==========================================================
#
# This file contains the HTTP endpoints for number-base
# conversion.
#
# IMPORTANT:
#
# The actual conversion logic is NOT written here.
#
# The conversion logic lives in:
#
#     app/services/number_service.py
#
# This file only handles:
#
#     1. Receiving HTTP requests
#     2. Validating request data
#     3. Calling the number service
#     4. Returning JSON responses
#
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

# APIRouter allows us to group all number-related endpoints.
from fastapi import APIRouter, HTTPException

# BaseModel and Field are used to validate incoming JSON.
from pydantic import BaseModel, Field

# Import the deterministic conversion function.
from app.services.number_service import convert_number


# ==========================================================
# CREATE ROUTER
# ==========================================================

# Every endpoint in this file will begin with:
#
#     /numbers
#
# For example:
#
#     /api/numbers/convert
#
# The /api prefix is added by the application's router
# configuration.
router = APIRouter(
    prefix="/numbers",
    tags=["Numbers"]
)


# ==========================================================
# NUMBER CONVERSION REQUEST MODEL
# ==========================================================

class NumberConvertRequest(BaseModel):
    """
    Request model for number-base conversion.

    Expected JSON:

        {
            "value": "41",
            "from_base": 16
        }

    This means:

        Interpret "41" as hexadecimal.
    """

    # ------------------------------------------------------
    # INPUT NUMBER
    # ------------------------------------------------------

    # The number is kept as a string because hexadecimal,
    # binary, and octal values may contain characters such
    # as A-F.
    #
    # Example:
    #
    #     "FF"
    #     "101010"
    #     "755"

    value: str = Field(
        ...,
        min_length=1,
        max_length=10_000,
        description="Number to convert."
    )


    # ------------------------------------------------------
    # SOURCE BASE
    # ------------------------------------------------------

    # The base in which the supplied number is represented.
    #
    # Supported values:
    #
    #     2  = Binary
    #     8  = Octal
    #     10 = Decimal
    #     16 = Hexadecimal

    from_base: int = Field(
        ...,
        description="Input number base: 2, 8, 10, or 16."
    )


# ==========================================================
# NUMBER CONVERSION ENDPOINT
# ==========================================================

@router.post("/convert")
async def convert_number_endpoint(
    request: NumberConvertRequest
):
    """
    Convert a number into all supported bases.

    Endpoint:

        POST /api/numbers/convert

    Example request:

        {
            "value": "41",
            "from_base": 16
        }

    Example response:

        {
            "input": "41",
            "from_base": 16,
            "decimal": "65",
            "binary": "1000001",
            "octal": "101",
            "hexadecimal": "41"
        }
    """

    try:

        # --------------------------------------------------
        # CALL THE SERVICE
        # --------------------------------------------------
        #
        # The route does not perform the conversion itself.
        #
        # This separation is important because the same
        # service can later be used by:
        #
        #     - API routes
        #     - automated tests
        #     - CLI tools
        #     - other backend components

        result = convert_number(
            value=request.value,
            from_base=request.from_base,
        )


        # --------------------------------------------------
        # RETURN JSON RESULT
        # --------------------------------------------------

        return result


    except ValueError as error:

        # --------------------------------------------------
        # HANDLE INVALID INPUT
        # --------------------------------------------------
        #
        # Invalid number/base input is a client-side error,
        # so we return HTTP 400 Bad Request.
        #
        # We also return the service's error message so the
        # frontend can tell the user what went wrong.

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error