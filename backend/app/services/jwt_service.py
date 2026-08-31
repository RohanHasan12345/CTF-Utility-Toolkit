# ==========================================================
# CTF UTILITY TOOLKIT - JWT SERVICE
# ==========================================================
#
# This file contains the deterministic logic for inspecting
# JSON Web Tokens (JWTs).
#
# IMPORTANT:
#
# JWTs normally have three sections:
#
#     HEADER.PAYLOAD.SIGNATURE
#
# Example:
#
#     eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.
#     eyJzdWIiOiIxMjMiLCJyb2xlIjoidXNlciJ9.
#     signature
#
# The header and payload are Base64URL-encoded JSON.
#
# This service will:
#
#     1. Validate the JWT structure.
#     2. Decode the header.
#     3. Decode the payload.
#     4. Return useful information about the token.
#     5. NOT verify the signature unless a secret is provided.
#
# This is an inspection tool, not a JWT authentication system.
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

# base64 provides Base64URL decoding.
import base64

# json allows us to convert decoded JSON text into Python
# dictionaries.
import json

# typing provides type hints.
from typing import Any, Dict


# ==========================================================
# BASE64URL DECODER
# ==========================================================

def _base64url_decode(value: str) -> bytes:
    """
    Decode a Base64URL-encoded string.

    JWT uses Base64URL instead of normal Base64.

    JWT Base64URL strings commonly omit "=" padding.

    Example:

        eyJhbGciOiJIUzI1NiJ9

    may need padding added before decoding.
    """

    # ------------------------------------------------------
    # ADD MISSING BASE64 PADDING
    # ------------------------------------------------------
    #
    # Base64 normally works with lengths that are multiples
    # of four.
    #
    # JWT strings frequently omit the "=" padding.
    #
    # This calculates how much padding is required.

    padding = "=" * (
        -len(value) % 4
    )

    # Add the calculated padding and decode using the
    # URL-safe Base64 decoder.
    return base64.urlsafe_b64decode(
        value + padding
    )


# ==========================================================
# DECODE JWT SECTION
# ==========================================================

def _decode_json_section(
    section: str
) -> Dict[str, Any]:
    """
    Decode one JWT section containing JSON.

    The JWT header and payload are both encoded JSON objects.
    """

    try:

        # Decode the Base64URL section into raw bytes.
        decoded_bytes = _base64url_decode(section)

        # Convert bytes into UTF-8 text.
        decoded_text = decoded_bytes.decode(
            "utf-8"
        )

        # Parse the JSON text into a Python dictionary.
        decoded_json = json.loads(
            decoded_text
        )

    except (
        ValueError,
        UnicodeDecodeError,
        json.JSONDecodeError,
    ) as error:

        # Convert low-level decoding errors into a clean
        # ValueError that the API layer can handle.
        raise ValueError(
            "JWT contains an invalid Base64URL or JSON section."
        ) from error

    # JWT header/payload should normally be JSON objects.
    if not isinstance(decoded_json, dict):

        raise ValueError(
            "JWT section must contain a JSON object."
        )

    return decoded_json


# ==========================================================
# JWT INSPECTION
# ==========================================================

def inspect_jwt(
    token: str
) -> Dict[str, Any]:
    """
    Decode and inspect a JWT.

    Parameters:
        token:
            The complete JWT string.

    Returns:
        A dictionary containing:

            - header
            - payload
            - signature
            - algorithm
            - token_type
            - claims

    IMPORTANT:

        This function does NOT verify the JWT signature.

        A decoded JWT should never automatically be considered
        trustworthy.
    """

    # ------------------------------------------------------
    # INPUT VALIDATION
    # ------------------------------------------------------

    if not isinstance(token, str):

        raise ValueError(
            "JWT must be provided as a string."
        )

    # Remove accidental spaces/newlines around the token.
    token = token.strip()

    if not token:

        raise ValueError(
            "JWT cannot be empty."
        )


    # ------------------------------------------------------
    # JWT STRUCTURE
    # ------------------------------------------------------
    #
    # A standard JWT has exactly three sections:
    #
    #     HEADER.PAYLOAD.SIGNATURE
    #
    # We split on ".".

    parts = token.split(".")


    if len(parts) != 3:

        raise ValueError(
            "Invalid JWT structure. Expected three sections: header.payload.signature."
        )


    # ------------------------------------------------------
    # SEPARATE JWT COMPONENTS
    # ------------------------------------------------------

    header_encoded = parts[0]

    payload_encoded = parts[1]

    signature_encoded = parts[2]


    # ------------------------------------------------------
    # DECODE HEADER
    # ------------------------------------------------------

    header = _decode_json_section(
        header_encoded
    )


    # ------------------------------------------------------
    # DECODE PAYLOAD
    # ------------------------------------------------------

    payload = _decode_json_section(
        payload_encoded
    )


    # ------------------------------------------------------
    # EXTRACT COMMON JWT INFORMATION
    # ------------------------------------------------------

    # The "alg" field identifies the signing algorithm.
    algorithm = header.get(
        "alg"
    )

    # The "typ" field commonly identifies the token type.
    token_type = header.get(
        "typ"
    )


    # ------------------------------------------------------
    # RETURN INSPECTION RESULT
    # ------------------------------------------------------

    return {
        "header": header,

        "payload": payload,

        # The signature is intentionally returned as the
        # encoded string. We do not attempt to validate it.
        "signature": signature_encoded,

        "algorithm": algorithm,

        "token_type": token_type,

        # Keeping claims separately makes the frontend easier
        # to build later.
        "claims": payload,

        # Explicitly communicate that this endpoint only
        # decoded the token.
        "signature_verified": False,
    }