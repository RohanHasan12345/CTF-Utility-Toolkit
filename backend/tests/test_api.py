# ==========================================================
# CTF UTILITY TOOLKIT - API TESTS
# ==========================================================
#
# These tests verify that the FastAPI application correctly
# exposes our backend services through HTTP endpoints.
#
# ----------------------------------------------------------
# IMPORTANT ARCHITECTURE CONCEPT
# ----------------------------------------------------------
#
# Our previous tests tested functions directly:
#
#     convert_number(...)
#
# These tests instead test the actual API:
#
#     POST /numbers/convert
#
# This allows us to verify the complete path:
#
#     HTTP Request
#          ↓
#     FastAPI Router
#          ↓
#     Pydantic Validation
#          ↓
#     Service Function
#          ↓
#     JSON Response
#
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

from fastapi.testclient import TestClient

# Import the main FastAPI application.
from app.main import app


# ==========================================================
# CREATE TEST CLIENT
# ==========================================================
#
# TestClient allows pytest to communicate with our FastAPI
# application without starting a real Uvicorn server.
#
# In other words:
#
#     We do NOT need:
#
#         python -m uvicorn ...
#
#     while running these tests.
#
# FastAPI runs inside the test process instead.
# ==========================================================

client = TestClient(app)


# ==========================================================
# ROOT ENDPOINT TEST
# ==========================================================

def test_root_endpoint():
    """
    Verify that the main application is running.

    Endpoint:

        GET /

    Expected:

        HTTP 200
    """

    response = client.get("/")

    # HTTP 200 means the request succeeded.
    assert response.status_code == 200

    # Verify the response JSON.
    assert response.json() == {
        "message": "CTF Utility Toolkit API is running"
    }


# ==========================================================
# HEALTH CHECK TEST
# ==========================================================

def test_health_endpoint():
    """
    Verify the backend health-check endpoint.

    Endpoint:

        GET /api/health
    """

    response = client.get(
        "/api/health"
    )

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy"
    }


# ==========================================================
# NUMBER API TEST
# ==========================================================

def test_number_conversion_endpoint():
    """
    Verify the number conversion API.

    We send hexadecimal 41 and expect decimal 65.
    """

    response = client.post(
        "/numbers/convert",

        json={
            "value": "41",
            "from_base": 16,
        },
    )

    # The request should succeed.
    assert response.status_code == 200

    # Convert the response into a Python dictionary.
    result = response.json()

    # Verify the important values.
    assert result["input"] == "41"

    assert result["from_base"] == 16

    assert result["decimal"] == "65"

    assert result["binary"] == "1000001"

    assert result["octal"] == "101"

    assert result["hexadecimal"] == "41"


# ==========================================================
# NUMBER API INVALID INPUT
# ==========================================================

def test_number_conversion_invalid_value():
    """
    Verify that invalid number input produces HTTP 400.

    102 is not valid binary because binary can only contain
    0 and 1.
    """

    response = client.post(
        "/numbers/convert",

        json={
            "value": "102",
            "from_base": 2,
        },
    )

    # Our route converts ValueError into HTTP 400.
    assert response.status_code == 400

    # Verify that an error message was returned.
    result = response.json()

    assert "detail" in result


# ==========================================================
# NUMBER API MISSING FIELD
# ==========================================================

def test_number_conversion_missing_value():
    """
    Verify Pydantic validation.

    If the user does not provide 'value', FastAPI should
    reject the request.
    """

    response = client.post(
        "/numbers/convert",

        json={
            "from_base": 16,
        },
    )

    # FastAPI validation errors use HTTP 422.
    assert response.status_code == 422


# ==========================================================
# NUMBER API MISSING BASE
# ==========================================================

def test_number_conversion_missing_base():
    """
    Verify that 'from_base' is required.
    """

    response = client.post(
        "/numbers/convert",

        json={
            "value": "41",
        },
    )

    assert response.status_code == 422


# ==========================================================
# NUMBER API INVALID BASE
# ==========================================================

def test_number_conversion_invalid_base():
    """
    Verify that unsupported bases are rejected.

    Base 7 is not supported by our application.
    """

    response = client.post(
        "/numbers/convert",

        json={
            "value": "65",
            "from_base": 7,
        },
    )

    # The Pydantic model accepts the integer 7, but our
    # service rejects it because only 2, 8, 10, and 16
    # are supported.
    assert response.status_code == 400


# ==========================================================
# NUMBER API BINARY INPUT
# ==========================================================

def test_number_conversion_binary():
    """
    Verify that the API can accept binary input.
    """

    response = client.post(
        "/numbers/convert",

        json={
            "value": "1000001",
            "from_base": 2,
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["decimal"] == "65"

    assert result["hexadecimal"] == "41"


# ==========================================================
# NUMBER API HEX CASE HANDLING
# ==========================================================

def test_number_conversion_lowercase_hex():
    """
    Verify that lowercase hexadecimal input is accepted.
    """

    response = client.post(
        "/numbers/convert",

        json={
            "value": "ff",
            "from_base": 16,
        },
    )

    assert response.status_code == 200

    result = response.json()

    assert result["decimal"] == "255"

    # Our service intentionally returns hexadecimal in
    # uppercase format.
    assert result["hexadecimal"] == "FF"