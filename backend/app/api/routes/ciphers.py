"""
=============================================================
CLASSICAL CIPHER API ROUTES
=============================================================

This module exposes the classical cipher functionality
through FastAPI HTTP endpoints.

Current functionality:

    - Caesar encryption/decryption
    - Caesar brute-force solver

The actual algorithms live in:

    app/services/cipher_service.py

This file only handles:

    - HTTP requests
    - Input validation
    - Calling service functions
    - HTTP responses
"""


# ==========================================================
# IMPORTS
# ==========================================================

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

# Import Caesar functionality from the service layer.
from app.services.cipher_service import (
    caesar_cipher,
    caesar_brute_force,
    vigenere_cipher,
    atbash_cipher,
    substitution_cipher,
)


# ==========================================================
# ROUTER
# ==========================================================

# All cipher-related endpoints will be grouped under this
# router.
router = APIRouter()


# ==========================================================
# REQUEST MODEL
# ==========================================================

class CaesarRequest(BaseModel):
    """
    Request structure for Caesar cipher operations.

    Example JSON:

        {
            "text": "Hello",
            "shift": 3
        }
    """

    # Text that will be encrypted/decrypted.
    text: str = Field(
        ...,
        min_length=1,
        max_length=100_000,
        description="Text to process."
    )

    # Caesar shift value.
    #
    # We allow a wide range here because negative values
    # are useful for decryption.
    shift: int = Field(
        ...,
        ge=-1_000_000,
        le=1_000_000,
        description="Caesar shift value."
    )


class CipherTextRequest(BaseModel):
    """
    Request structure for operations that only require text.

    Example:

        {
            "text": "KHOOR"
        }
    """

    text: str = Field(
        ...,
        min_length=1,
        max_length=100_000,
        description="Ciphertext to analyze."
    )


# ==========================================================
# CAESAR ENCRYPT / DECRYPT
# ==========================================================

@router.post("/caesar")
async def caesar_endpoint(request: CaesarRequest):
    """
    Apply a Caesar shift.

    Endpoint:

        POST /api/ciphers/caesar

    Positive shift:

        Encryption

    Negative shift:

        Decryption
    """

    try:

        # Call the deterministic Caesar service.
        result = caesar_cipher(
            request.text,
            request.shift
        )

        # Return both the original shift and result.
        return {
            "result": result,
            "shift": request.shift
        }

    except ValueError as error:

        # Convert unexpected input errors into HTTP 400.
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


# ==========================================================
# CAESAR BRUTE-FORCE SOLVER
# ==========================================================

@router.post("/caesar/bruteforce")
async def caesar_bruteforce_endpoint(
    request: CipherTextRequest
):
    """
    Try all 26 possible Caesar shifts.

    Endpoint:

        POST /api/ciphers/caesar/bruteforce
    """

    try:

        # Run the brute-force solver.
        results = caesar_brute_force(
            request.text
        )

        # Return every possible result.
        return {
            "results": results
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


# ==========================================================
# VIGENÈRE REQUEST MODEL
# ==========================================================

class VigenereRequest(BaseModel):
    """
    Request structure for Vigenère cipher operations.

    Example JSON:

        {
            "text": "HELLO",
            "key": "KEY"
        }

    The same endpoint supports both encryption and
    decryption using the 'decrypt' field.
    """

    # Text that should be encrypted or decrypted.
    text: str = Field(
        ...,
        min_length=1,
        max_length=100_000,
        description="Text to process."
    )

    # Keyword used by the Vigenère cipher.
    key: str = Field(
        ...,
        min_length=1,
        max_length=1_000,
        description="Alphabetic Vigenère key."
    )

    # False = encryption
    # True  = decryption
    decrypt: bool = Field(
        default=False,
        description="Set to true for decryption."
    )


# ==========================================================
# VIGENÈRE ENDPOINT
# ==========================================================

@router.post("/vigenere")
async def vigenere_endpoint(
    request: VigenereRequest
):
    """
    Encrypt or decrypt text using the Vigenère cipher.

    Endpoint:

        POST /api/ciphers/vigenere

    Encryption example:

        {
            "text": "HELLO",
            "key": "KEY",
            "decrypt": false
        }

    Decryption example:

        {
            "text": "RIJVS",
            "key": "KEY",
            "decrypt": true
        }
    """

    try:

        # Call the Vigenère service.
        result = vigenere_cipher(
            text=request.text,
            key=request.key,
            decrypt=request.decrypt
        )

        # Return the result and useful metadata.
        return {
            "result": result,
            "key": request.key,
            "decrypt": request.decrypt
        }

    except ValueError as error:

        # Invalid input is reported as HTTP 400.
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

# ==========================================================
# ATBASH REQUEST MODEL
# ==========================================================

class AtbashRequest(BaseModel):
    """
    Request structure for the Atbash cipher.

    Example JSON:

        {
            "text": "HELLO"
        }

    Atbash does not require a key or shift value.
    """

    # Text that should be transformed.
    text: str = Field(
        ...,
        min_length=1,
        max_length=100_000,
        description="Text to process with Atbash."
    )


# ==========================================================
# ATBASH ENDPOINT
# ==========================================================

@router.post("/atbash")
async def atbash_endpoint(
    request: AtbashRequest
):
    """
    Apply the Atbash cipher.

    Endpoint:

        POST /api/ciphers/atbash

    Because Atbash is self-inverse, this endpoint can be
    used for both encryption and decryption.

    Example:

        HELLO
          ↓
        SVOOL

    Running SVOOL through the same endpoint gives:

        HELLO
    """

    try:

        # Call the deterministic Atbash service.
        result = atbash_cipher(
            request.text
        )

        # Return the transformed text.
        return {
            "result": result
        }

    except ValueError as error:

        # Convert invalid input into HTTP 400.
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


# ==========================================================
# SUBSTITUTION CIPHER REQUEST MODEL
# ==========================================================

class SubstitutionRequest(BaseModel):
    """
    Request structure for substitution cipher operations.

    Example:

        {
            "text": "HELLO",
            "alphabet": "QWERTYUIOPASDFGHJKLZXCVBNM",
            "decrypt": false
        }

    'alphabet' represents the replacement alphabet.
    """

    # ------------------------------------------------------
    # TEXT TO PROCESS
    # ------------------------------------------------------

    text: str = Field(
        ...,
        min_length=1,
        max_length=100_000,
        description="Text to encrypt or decrypt."
    )

    # ------------------------------------------------------
    # SUBSTITUTION ALPHABET
    # ------------------------------------------------------

    alphabet: str = Field(
        ...,
        min_length=26,
        max_length=26,
        description="Exactly 26 unique alphabetic characters."
    )

    # ------------------------------------------------------
    # ENCRYPTION / DECRYPTION
    # ------------------------------------------------------

    decrypt: bool = Field(
        default=False,
        description="False for encryption, true for decryption."
    )


# ==========================================================
# SUBSTITUTION CIPHER ENDPOINT
# ==========================================================

@router.post("/substitution")
async def substitution_endpoint(
    request: SubstitutionRequest
):
    """
    Encrypt or decrypt text using a substitution alphabet.

    Endpoint:

        POST /api/ciphers/substitution

    Example encryption:

        {
            "text": "HELLO",
            "alphabet": "QWERTYUIOPASDFGHJKLZXCVBNM",
            "decrypt": false
        }

    Example decryption:

        {
            "text": "ITSSG",
            "alphabet": "QWERTYUIOPASDFGHJKLZXCVBNM",
            "decrypt": true
        }
    """

    try:

        # Call the deterministic substitution cipher service.
        result = substitution_cipher(
            text=request.text,
            alphabet=request.alphabet,
            decrypt=request.decrypt
        )

        # Return the transformed text.
        return {
            "result": result,
            "decrypt": request.decrypt
        }

    except ValueError as error:

        # Invalid input receives HTTP 400.
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error