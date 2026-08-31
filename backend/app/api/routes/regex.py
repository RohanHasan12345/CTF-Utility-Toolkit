# ==========================================================
# CTF UTILITY TOOLKIT - REGEX API ROUTES
# ==========================================================
#
# This file contains the HTTP API endpoints for the Regex
# Tester.
#
# ----------------------------------------------------------
# RESPONSIBILITY OF THIS FILE
# ----------------------------------------------------------
#
# This file belongs to the API / routing layer.
#
# Its job is to:
#
#     1. Receive HTTP requests from the frontend.
#     2. Validate the request data.
#     3. Call the Regex service.
#     4. Handle expected errors.
#     5. Return JSON responses.
#
# The actual Regex logic is NOT written here.
#
# That logic lives inside:
#
#     app/services/regex_service.py
#
# This separation keeps our project organized:
#
#     Frontend
#         ↓
#     API Route
#         ↓
#     Regex Service
#         ↓
#     Python re module
#
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

# APIRouter allows us to group all Regex endpoints together.
from fastapi import APIRouter, HTTPException

# BaseModel and Field are used to validate incoming JSON.
from pydantic import BaseModel, Field

# Import the deterministic Regex functions from our service.
from app.services.regex_service import (
    run_regex_test,
    get_regex_presets,
)


# ==========================================================
# CREATE ROUTER
# ==========================================================

# All Regex endpoints will use the "/regex" prefix.
#
# Therefore:
#
#     POST /api/regex/test
#
# will be our Regex testing endpoint.
router = APIRouter(
    prefix="/regex",
    tags=["Regex"]
)


# ==========================================================
# REGEX TEST REQUEST MODEL
# ==========================================================

class RegexTestRequest(BaseModel):
    """
    Request model for the Regex Tester.

    The frontend will send JSON similar to:

        {
            "pattern": "flag\\{[^}]+\\}",
            "text": "The flag is flag{hello_world}",
            "find_all": true
        }

    Pydantic automatically validates the incoming data.
    """

    # ------------------------------------------------------
    # REGEX PATTERN
    # ------------------------------------------------------
    #
    # The user supplies the regular expression they want
    # to execute.

    pattern: str = Field(
        ...,
        min_length=1,
        max_length=5_000,
        description="Regular expression pattern."
    )


    # ------------------------------------------------------
    # TEXT TO SEARCH
    # ------------------------------------------------------
    #
    # This is the text against which the Regex will run.
    #
    # We limit the size because Regex processing can become
    # expensive with extremely large input.

    text: str = Field(
        ...,
        max_length=1_000_000,
        description="Text to search using the regex."
    )


    # ------------------------------------------------------
    # FIND ALL MATCHES
    # ------------------------------------------------------
    #
    # True:
    #
    #     Return every match.
    #
    # False:
    #
    #     Return only the first match.

    find_all: bool = Field(
        default=True,
        description="Whether to return all matches."
    )


# ==========================================================
# REGEX TEST ENDPOINT
# ==========================================================

@router.post("/test")
async def regex_test_endpoint(
    request: RegexTestRequest
):
    """
    Test a regular expression against supplied text.

    Endpoint:

        POST /api/regex/test

    Example:

        {
            "pattern": "flag\\{[^}]+\\}",
            "text": "Found flag{hello_world}",
            "find_all": true
        }

    Example response:

        {
            "pattern": "flag\\{[^}]+\\}",
            "matched": true,
            "match_count": 1,
            "matches": [
                {
                    "text": "flag{hello_world}",
                    "start": 6,
                    "end": 23
                }
            ]
        }
    """

    try:

        # --------------------------------------------------
        # CALL THE REGEX SERVICE
        # --------------------------------------------------
        #
        # The API route does not perform Regex operations
        # itself.
        #
        # It delegates the actual work to the service layer.

        result = run_regex_test(
            pattern=request.pattern,
            text=request.text,
            find_all=request.find_all,
        )


        # --------------------------------------------------
        # RETURN SERVICE RESULT
        # --------------------------------------------------
        #
        # FastAPI automatically converts this Python
        # dictionary into JSON.

        return result


    except ValueError as error:

        # --------------------------------------------------
        # HANDLE EXPECTED USER INPUT ERRORS
        # --------------------------------------------------
        #
        # For example:
        #
        #     Invalid regex
        #     Empty pattern
        #     Input too large
        #
        # These are client-side errors, so HTTP 400 is
        # appropriate.

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


# ==========================================================
# REGEX PRESETS ENDPOINT
# ==========================================================

@router.get("/presets")
async def regex_presets_endpoint():
    """
    Return the available CTF Regex presets.

    Endpoint:

        GET /api/regex/presets

    The frontend can use this endpoint to populate a
    dropdown/menu containing ready-made Regex patterns.

    Example:

        Generic Flag
        CTF Flag
        Hack The Box
        TryHackMe
        IPv4
        Email
        URL
        MD5
        SHA-1
        SHA-256
    """

    # Get the presets from the service layer.
    presets = get_regex_presets()

    # Return them as JSON.
    return {
        "presets": presets
    }