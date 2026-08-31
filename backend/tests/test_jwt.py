# ==========================================================
# JWT SERVICE TESTS
# ==========================================================
#
# These tests verify the JWT decoder/inspector.
#
# The tests use a known JWT containing harmless test data.
#
# We are testing:
#
#     - Successful decoding
#     - Header extraction
#     - Payload extraction
#     - Algorithm detection
#     - Invalid JWT handling
#     - Empty input handling
#     - Incorrect JWT structure
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

import pytest

from app.services.jwt_service import inspect_jwt


# ==========================================================
# KNOWN TEST JWT
# ==========================================================
#
# Header:
#
# {
#     "alg": "HS256",
#     "typ": "JWT"
# }
#
# Payload:
#
# {
#     "sub": "1234567890",
#     "name": "John Doe",
#     "admin": true
# }
#
# The signature is not verified by our service.
# ==========================================================

TEST_JWT = (
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9."
    "eyJzdWIiOiIxMjM0NTY3ODkwIiwibmFtZSI6IkpvaG4gRG9lIiwiYWRtaW4iOnRydWV9."
    "SflKxwRJSMeKKF2QT4fwpMeJf36POk6yJV_adQssw5c"
)


# ==========================================================
# BASIC JWT DECODING
# ==========================================================

def test_inspect_jwt():

    """
    Verify that a valid JWT can be decoded.
    """

    result = inspect_jwt(
        TEST_JWT
    )

    assert "header" in result

    assert "payload" in result

    assert "signature" in result


# ==========================================================
# HEADER TEST
# ==========================================================

def test_jwt_header():

    """
    Verify that JWT header fields are correctly decoded.
    """

    result = inspect_jwt(
        TEST_JWT
    )

    assert result["header"]["alg"] == "HS256"

    assert result["header"]["typ"] == "JWT"


# ==========================================================
# PAYLOAD TEST
# ==========================================================

def test_jwt_payload():

    """
    Verify that JWT claims are correctly decoded.
    """

    result = inspect_jwt(
        TEST_JWT
    )

    assert result["payload"]["sub"] == "1234567890"

    assert result["payload"]["name"] == "John Doe"

    assert result["payload"]["admin"] is True


# ==========================================================
# ALGORITHM TEST
# ==========================================================

def test_jwt_algorithm():

    """
    Verify that the signing algorithm is extracted.
    """

    result = inspect_jwt(
        TEST_JWT
    )

    assert result["algorithm"] == "HS256"


# ==========================================================
# TOKEN TYPE TEST
# ==========================================================

def test_jwt_type():

    """
    Verify that the token type is extracted.
    """

    result = inspect_jwt(
        TEST_JWT
    )

    assert result["token_type"] == "JWT"


# ==========================================================
# SIGNATURE NOT VERIFIED
# ==========================================================

def test_jwt_signature_not_verified():

    """
    Our inspection service only decodes the JWT.

    It must not claim that the signature was verified.
    """

    result = inspect_jwt(
        TEST_JWT
    )

    assert result["signature_verified"] is False


# ==========================================================
# WHITESPACE HANDLING
# ==========================================================

def test_jwt_strips_whitespace():

    """
    Accidental spaces/newlines around a JWT should not
    prevent decoding.
    """

    result = inspect_jwt(
        f"  {TEST_JWT}  "
    )

    assert result["algorithm"] == "HS256"


# ==========================================================
# EMPTY JWT
# ==========================================================

def test_empty_jwt():

    """
    Empty JWT input should be rejected.
    """

    with pytest.raises(ValueError):

        inspect_jwt("")


# ==========================================================
# INVALID JWT STRUCTURE
# ==========================================================

def test_invalid_jwt_structure():

    """
    A JWT must contain exactly three dot-separated sections.
    """

    with pytest.raises(ValueError):

        inspect_jwt(
            "header.payload"
        )


# ==========================================================
# INVALID JWT JSON
# ==========================================================

def test_invalid_jwt_json():

    """
    Invalid Base64URL/JSON content should be rejected.
    """

    with pytest.raises(ValueError):

        inspect_jwt(
            "invalid.invalid.invalid"
        )