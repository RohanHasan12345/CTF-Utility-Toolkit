# ==========================================================
# HASH API ROUTES
# ==========================================================
#
# This file contains the HTTP endpoints for hash-related
# operations.
#
# The actual hash logic lives inside:
#
#     app/services/hash_service.py
#
# This file is responsible for:
#
#     1. Receiving the request
#     2. Validating the input
#     3. Calling the hash service
#     4. Returning JSON to the frontend
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

# APIRouter allows us to group related API endpoints.
from fastapi import APIRouter, HTTPException

# Pydantic BaseModel is used to define and validate the
# structure of incoming JSON requests.
from pydantic import BaseModel, Field

# ==========================================================
# HASH SERVICE IMPORTS
# ==========================================================
#
# identify_hash:
#     Identifies possible hash algorithms from a hash string.
#
# crack_hash:
#     Performs local wordlist-based hash cracking.
# ==========================================================

from app.services.hash_service import (
    identify_hash,
    crack_hash,
)


# ==========================================================
# CREATE ROUTER
# ==========================================================

# All hash endpoints will be registered on this router.
router = APIRouter(
    prefix="/hashes",
    tags=["Hashes"]
)


# ==========================================================
# HASH IDENTIFICATION REQUEST MODEL
# ==========================================================

class HashIdentifyRequest(BaseModel):
    """
    Request model for hash identification.

    Expected JSON:

        {
            "hash_value": "5d41402abc4b2a76b9719d911017c592"
        }
    """

    # The hash supplied by the user.
    #
    # We limit the length to prevent someone from sending
    # an unnecessarily huge input to the endpoint.
    hash_value: str = Field(
        ...,
        min_length=1,
        max_length=10_000,
        description="Hash string to identify."
    )


# ==========================================================
# HASH CRACKING REQUEST MODEL
# ==========================================================
#
# This Pydantic model defines exactly what the client must
# send when requesting a local wordlist-based hash crack.
#
# Expected JSON:
#
# {
#     "hash_value": "5d41402abc4b2a76b9719d911017c592",
#     "algorithm": "MD5",
#     "wordlist": [
#         "admin",
#         "password",
#         "hello"
#     ]
# }
#
# Pydantic automatically validates the incoming data before
# our endpoint receives it.
# ==========================================================

class HashCrackRequest(BaseModel):
    """
    Request model for local hash cracking.
    """

    # ------------------------------------------------------
    # TARGET HASH
    # ------------------------------------------------------
    #
    # This is the hash that we are trying to match.
    # ------------------------------------------------------

    hash_value: str = Field(
        ...,
        min_length=1,
        max_length=512,
        description="Target hash to crack."
    )

    # ------------------------------------------------------
    # HASH ALGORITHM
    # ------------------------------------------------------
    #
    # Examples:
    #
    #     MD5
    #     SHA-1
    #     SHA-256
    #
    # The service performs the final validation against its
    # supported algorithm list.
    # ------------------------------------------------------

    algorithm: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Hash algorithm."
    )

    # ------------------------------------------------------
    # WORDLIST
    # ------------------------------------------------------
    #
    # This is a list of candidate plaintext values.
    #
    # IMPORTANT:
    #
    # The wordlist is supplied directly to the backend.
    # Nothing is downloaded from the internet.
    # ------------------------------------------------------

    wordlist: list[str] = Field(
        ...,
        min_length=1,
        max_length=100_000,
        description="Local wordlist candidates."
    )

    # ------------------------------------------------------
    # ATTEMPT LIMIT
    # ------------------------------------------------------
    #
    # This provides an additional safety limit.
    #
    # Even if the client sends 100,000 words, the service
    # will only process up to this number of candidates.
    # ------------------------------------------------------

    max_attempts: int = Field(
        default=100_000,
        ge=1,
        le=100_000,
        description="Maximum number of candidates to test."
    )

# ==========================================================
# HASH IDENTIFICATION ENDPOINT
# ==========================================================

@router.post("/identify")
async def identify_hash_endpoint(
    request: HashIdentifyRequest
):
    """
    Identify possible algorithms for a supplied hash.

    Endpoint:

        POST /api/hashes/identify

    Example request:

        {
            "hash_value":
            "5d41402abc4b2a76b9719d911017c592"
        }
    """

    try:

        # Call the deterministic service function.
        #
        # The API layer does not perform the identification
        # itself. This keeps our architecture clean.
        result = identify_hash(
            request.hash_value
        )

        # Return the service result as JSON.
        return result

    except ValueError as error:

        # If the service reports invalid input, return HTTP
        # 400 Bad Request instead of exposing an internal
        # exception.
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error



# ==========================================================
# HASH CRACKING ENDPOINT
# ==========================================================
#
# Endpoint:
#
#     POST /hashes/crack
#
# This endpoint receives:
#
#     1. Target hash
#     2. Hash algorithm
#     3. Local wordlist
#     4. Maximum attempt limit
#
# It then calls the deterministic crack_hash() service.
#
# NO external service is contacted.
# ==========================================================

@router.post("/crack")
async def crack_hash_endpoint(
    request: HashCrackRequest
):
    """
    Attempt to crack a hash using a supplied local wordlist.
    """

    try:

        # --------------------------------------------------
        # CALL THE HASH CRACKING SERVICE
        # --------------------------------------------------
        #
        # The API route does NOT perform hashing itself.
        #
        # It simply passes validated data to:
        #
        #     crack_hash()
        #
        # This keeps our architecture separated:
        #
        # Route → input/API handling
        # Service → actual hash logic
        # --------------------------------------------------

        result = crack_hash(
            target_hash=request.hash_value,
            algorithm=request.algorithm,
            wordlist=request.wordlist,
            max_attempts=request.max_attempts,
        )

        # --------------------------------------------------
        # RETURN RESULT TO CLIENT
        # --------------------------------------------------
        #
        # FastAPI automatically converts this Python
        # dictionary into a JSON response.
        # --------------------------------------------------

        return result

    except ValueError as error:

        # --------------------------------------------------
        # HANDLE INVALID INPUT
        # --------------------------------------------------
        #
        # If the service rejects something such as an
        # unsupported algorithm, return HTTP 400 instead of
        # exposing an internal Python exception.
        # --------------------------------------------------

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


