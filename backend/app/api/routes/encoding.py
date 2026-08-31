"""
=============================================================
ENCODING API ROUTES
=============================================================

This file contains the HTTP API endpoints for all encoding
and decoding utilities.

The architecture is:

    Frontend
       │
       │ HTTP request
       ▼
    API Route
       │
       ▼
    Encoding Service
       │
       ▼
    Result
       │
       ▼
    Frontend

IMPORTANT:

The route layer is responsible for:
    - Receiving HTTP requests
    - Validating request data
    - Calling the correct service function
    - Returning JSON responses
    - Returning appropriate HTTP errors

The actual encoding algorithms are NOT implemented here.

They are implemented in:

    app/services/encoding_service.py
"""

# ==========================================================
# IMPORTS
# ==========================================================

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

# Import all deterministic encoding functions from the
# service layer.
from app.services.encoding_service import (
    encode_base64,
    decode_base64,
    encode_base32,
    decode_base32,
    encode_hex,
    decode_hex,
    encode_url,
    decode_url,
    rot_n,
    ascii_to_binary,
    binary_to_ascii,
)


# ==========================================================
# ROUTER
# ==========================================================

# APIRouter groups all encoding-related endpoints together.
#
# The main FastAPI application will later include this router
# with a prefix such as:
#
#     /api/encoding
#
router = APIRouter()


# ==========================================================
# REQUEST MODELS
# ==========================================================

class TextRequest(BaseModel):
    """
    Generic request model for operations that only require
    a text value.

    Example JSON:

        {
            "text": "Hello"
        }

    This model is used by:
        - Base64
        - Base32
        - Hex
        - URL
        - Binary/ASCII
    """

    # The input cannot be empty.
    #
    # max_length prevents somebody from sending an
    # unnecessarily huge request to the API.
    text: str = Field(
        ...,
        min_length=1,
        max_length=100_000,
        description="Text or encoded data to process."
    )


class RotRequest(BaseModel):
    """
    Request model specifically for ROT-N.

    Example JSON:

        {
            "text": "Hello",
            "rotation": 13
        }
    """

    # Text that should be rotated.
    text: str = Field(
        ...,
        min_length=1,
        max_length=100_000,
        description="Text to rotate."
    )

    # Alphabet rotation value.
    #
    # ROT-N only needs values from 0 through 25 because
    # the English alphabet contains 26 letters.
    rotation: int = Field(
        ...,
        ge=0,
        le=25,
        description="Rotation value from 0 to 25."
    )


# ==========================================================
# BASE64 ENDPOINTS
# ==========================================================

@router.post("/base64/encode")
async def base64_encode_endpoint(request: TextRequest):
    """
    Encode normal text into Base64.

    Endpoint:

        POST /api/encoding/base64/encode
    """

    # Call the deterministic Base64 service.
    result = encode_base64(request.text)

    # Return the result as JSON.
    return {
        "result": result
    }


@router.post("/base64/decode")
async def base64_decode_endpoint(request: TextRequest):
    """
    Decode Base64 data into normal UTF-8 text.
    """

    try:

        # Call the Base64 decoding service.
        result = decode_base64(request.text)

        return {
            "result": result
        }

    except ValueError as error:

        # Invalid Base64 is a client input problem,
        # therefore HTTP 400 is appropriate.
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


# ==========================================================
# BASE32 ENDPOINTS
# ==========================================================

@router.post("/base32/encode")
async def base32_encode_endpoint(request: TextRequest):
    """
    Encode normal text into Base32.
    """

    # Call the Base32 service.
    result = encode_base32(request.text)

    return {
        "result": result
    }


@router.post("/base32/decode")
async def base32_decode_endpoint(request: TextRequest):
    """
    Decode Base32 data into normal UTF-8 text.
    """

    try:

        # Call the Base32 decoding service.
        result = decode_base32(request.text)

        return {
            "result": result
        }

    except ValueError as error:

        # Invalid Base32 input results in HTTP 400.
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


# ==========================================================
# HEX ENDPOINTS
# ==========================================================

@router.post("/hex/encode")
async def hex_encode_endpoint(request: TextRequest):
    """
    Convert normal text into hexadecimal.
    """

    # Call the hexadecimal encoding service.
    result = encode_hex(request.text)

    return {
        "result": result
    }


@router.post("/hex/decode")
async def hex_decode_endpoint(request: TextRequest):
    """
    Convert hexadecimal data back into normal text.
    """

    try:

        # Call the hexadecimal decoding service.
        result = decode_hex(request.text)

        return {
            "result": result
        }

    except ValueError as error:

        # Invalid hexadecimal input results in HTTP 400.
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


# ==========================================================
# URL ENDPOINTS
# ==========================================================

@router.post("/url/encode")
async def url_encode_endpoint(request: TextRequest):
    """
    Encode normal text into URL-encoded format.
    """

    # Call the URL encoding service.
    result = encode_url(request.text)

    return {
        "result": result
    }


@router.post("/url/decode")
async def url_decode_endpoint(request: TextRequest):
    """
    Decode URL-encoded text back into normal text.
    """

    # Call the URL decoding service.
    result = decode_url(request.text)

    return {
        "result": result
    }


# ==========================================================
# ROT-N ENDPOINT
# ==========================================================

@router.post("/rot")
async def rot_n_endpoint(request: RotRequest):
    """
    Apply ROT-N to the supplied text.

    Example:

        text = Hello
        rotation = 13

        result = Uryyb
    """

    try:

        # Call the ROT-N service.
        result = rot_n(
            request.text,
            request.rotation
        )

        return {
            "result": result,
            "rotation": request.rotation
        }

    except ValueError as error:

        # Invalid rotation values result in HTTP 400.
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


# ==========================================================
# ASCII → BINARY
# ==========================================================

@router.post("/binary/encode")
async def ascii_to_binary_endpoint(request: TextRequest):
    """
    Convert ASCII text into binary.
    """

    try:

        # Convert the supplied text into binary.
        result = ascii_to_binary(request.text)

        return {
            "result": result
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


# ==========================================================
# BINARY → ASCII
# ==========================================================

@router.post("/binary/decode")
async def binary_to_ascii_endpoint(request: TextRequest):
    """
    Convert binary data into ASCII text.
    """

    try:

        # Convert binary bytes into ASCII.
        result = binary_to_ascii(request.text)

        return {
            "result": result
        }

    except ValueError as error:

        # Malformed binary input results in HTTP 400.
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error