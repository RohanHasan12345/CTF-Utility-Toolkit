# ==========================================================
# CTF UTILITY TOOLKIT - OPENROUTER SERVICE TESTS
# ==========================================================
#
# These tests verify the OpenRouter service WITHOUT making
# real requests to the OpenRouter API.
#
# ----------------------------------------------------------
# WHY DON'T WE CALL THE REAL API?
# ----------------------------------------------------------
#
# Our normal pytest suite should be:
#
#     Fast
#     Reliable
#     Repeatable
#     Independent of the internet
#
# Therefore, instead of contacting OpenRouter, we simulate
# its HTTP responses.
#
# This technique is called "mocking".
#
# Mocking means:
#
#     Real OpenRouter
#           ↓
#        replaced by
#     Fake HTTP response
#
# This lets us test our own code without depending on an
# external service.
#
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

import pytest

import httpx

from app.services.openrouter_service import (
    validate_ai_input,
    chat_with_openrouter,
)


# ==========================================================
# INPUT VALIDATION TESTS
# ==========================================================

def test_validate_ai_input():
    """
    Verify that normal text is accepted and surrounding
    whitespace is removed.
    """

    result = validate_ai_input(
        "   Hello CTF   "
    )

    assert result == "Hello CTF"


# ==========================================================
# EMPTY INPUT TEST
# ==========================================================

def test_validate_ai_input_empty():
    """
    Empty input should be rejected.

    This prevents meaningless requests from reaching the
    OpenRouter API.
    """

    with pytest.raises(ValueError):

        validate_ai_input(
            ""
        )


# ==========================================================
# WHITESPACE-ONLY INPUT TEST
# ==========================================================

def test_validate_ai_input_whitespace_only():
    """
    A string containing only spaces should also be rejected.
    """

    with pytest.raises(ValueError):

        validate_ai_input(
            "       "
        )


# ==========================================================
# NON-STRING INPUT TEST
# ==========================================================

def test_validate_ai_input_non_string():
    """
    AI input must be text.

    This service-level validation protects the function even
    if it is called directly rather than through FastAPI.
    """

    with pytest.raises(ValueError):

        validate_ai_input(
            12345
        )


# ==========================================================
# MAXIMUM INPUT LENGTH TEST
# ==========================================================

def test_validate_ai_input_too_long():
    """
    Verify that excessively large input is rejected.

    Our service currently allows a maximum of 20,000
    characters.
    """

    very_large_input = "A" * 20_001

    with pytest.raises(ValueError):

        validate_ai_input(
            very_large_input
        )


# ==========================================================
# MOCK HTTP TRANSPORT
# ==========================================================
#
# httpx provides MockTransport which allows us to intercept
# HTTP requests and return a fake response.
#
# Therefore:
#
#     chat_with_openrouter()
#             ↓
#     httpx AsyncClient
#             ↓
#     MockTransport
#             ↓
#     Fake OpenRouter response
#
# No request reaches the internet.
# ==========================================================

def create_mock_transport():

    async def mock_handler(
        request: httpx.Request
    ) -> httpx.Response:

        # --------------------------------------------------
        # Verify that our service is using POST.
        # --------------------------------------------------

        assert request.method == "POST"


        # --------------------------------------------------
        # Verify that the request is sent to the expected
        # OpenRouter endpoint.
        # --------------------------------------------------

        assert request.url.path == (
            "/api/v1/chat/completions"
        )


        # --------------------------------------------------
        # Verify that the Authorization header exists.
        #
        # We do NOT check the actual secret value here.
        # --------------------------------------------------

        assert (
            "Authorization"
            in request.headers
        )


        # --------------------------------------------------
        # Return a fake successful OpenRouter response.
        # --------------------------------------------------

        return httpx.Response(
            status_code=200,

            json={
                "choices": [
                    {
                        "message": {
                            "content": (
                                "This is a simulated "
                                "GLM response."
                            )
                        }
                    }
                ]
            },

            request=request,
        )


    return httpx.MockTransport(
        mock_handler
    )


# ==========================================================
# SUCCESSFUL OPENROUTER TEST
# ==========================================================

@pytest.mark.anyio
async def test_chat_with_openrouter_success(
    monkeypatch
):
    """
    Verify that a successful OpenRouter response is parsed
    correctly.

    IMPORTANT:
    No real OpenRouter request is made.
    """

    # ------------------------------------------------------
    # Import the module itself.
    #
    # We need the module so that we can temporarily replace
    # its httpx.AsyncClient.
    # ------------------------------------------------------

    import app.services.openrouter_service as service


    # ------------------------------------------------------
    # Create the fake HTTP transport.
    # ------------------------------------------------------

    transport = create_mock_transport()


    # ------------------------------------------------------
    # Create a fake AsyncClient class.
    #
    # The service will think it is using httpx.AsyncClient,
    # but this replacement uses our MockTransport.
    # ------------------------------------------------------
    original_async_client = httpx.AsyncClient
    class MockAsyncClient:

        def __init__(
            self,
            *args,
            **kwargs
        ):

            self.client = original_async_client(
                transport=transport
            )


        async def __aenter__(self):

            return self.client


        async def __aexit__(
            self,
            exc_type,
            exc_value,
            traceback
        ):

            await self.client.aclose()


    # ------------------------------------------------------
    # Replace the real AsyncClient temporarily.
    # ------------------------------------------------------

    monkeypatch.setattr(
        httpx,
        "AsyncClient",
        MockAsyncClient,
    )


    # ------------------------------------------------------
    # Call our actual service function.
    # ------------------------------------------------------

    result = await chat_with_openrouter(
        system_prompt=(
            "You are a CTF assistant."
        ),

        user_prompt=(
            "Analyze this test string."
        ),
    )


    # ------------------------------------------------------
    # Verify that our service extracted the model's message.
    # ------------------------------------------------------

    assert result == (
        "This is a simulated GLM response."
    )


# ==========================================================
# API ERROR TEST
# ==========================================================

@pytest.mark.anyio
async def test_chat_with_openrouter_api_error(
    monkeypatch
):
    """
    Verify that our service handles an OpenRouter HTTP error.

    Example real-world errors could include:

        401 → invalid API key
        429 → rate limit
        500 → server error
    """

    import app.services.openrouter_service as service


    # ------------------------------------------------------
    # Create a fake transport that returns HTTP 401.
    # ------------------------------------------------------

    async def error_handler(
        request: httpx.Request
    ) -> httpx.Response:

        return httpx.Response(
            status_code=401,
            json={
                "error": {
                    "message": "Invalid API key"
                }
            },
            request=request,
        )


    transport = httpx.MockTransport(
        error_handler
    )


    # ------------------------------------------------------
    # Fake AsyncClient using our error transport.
    # ------------------------------------------------------

    class MockAsyncClient:

        def __init__(
            self,
            *args,
            **kwargs
        ):

            self.client = httpx.AsyncClient(
                transport=transport
            )


        async def __aenter__(self):

            return self.client


        async def __aexit__(
            self,
            exc_type,
            exc_value,
            traceback
        ):

            await self.client.aclose()


    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        MockAsyncClient,
    )


    # ------------------------------------------------------
    # Our service should convert the HTTP failure into a
    # RuntimeError.
    # ------------------------------------------------------

    with pytest.raises(RuntimeError):

        await chat_with_openrouter(
            system_prompt=(
                "You are a CTF assistant."
            ),

            user_prompt=(
                "Test request."
            ),
        )


# ==========================================================
# NETWORK ERROR TEST
# ==========================================================

@pytest.mark.anyio
async def test_chat_with_openrouter_network_error(
    monkeypatch
):
    """
    Verify that a network failure is handled cleanly.

    This simulates situations such as:

        - Internet unavailable
        - OpenRouter unreachable
        - Connection timeout
        - DNS failure
    """

    import app.services.openrouter_service as service


    # ------------------------------------------------------
    # Create a fake AsyncClient whose POST request raises
    # httpx.RequestError.
    # ------------------------------------------------------

    class MockAsyncClient:

        def __init__(
            self,
            *args,
            **kwargs
        ):
            pass


        async def __aenter__(self):

            return self


        async def __aexit__(
            self,
            exc_type,
            exc_value,
            traceback
        ):

            pass


        async def post(
            self,
            *args,
            **kwargs
        ):

            raise httpx.RequestError(
                "Simulated network failure"
            )


    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        MockAsyncClient,
    )


    # ------------------------------------------------------
    # The service should hide the low-level network error and
    # expose a controlled RuntimeError.
    # ------------------------------------------------------

    with pytest.raises(RuntimeError):

        await chat_with_openrouter(
            system_prompt=(
                "You are a CTF assistant."
            ),

            user_prompt=(
                "Test request."
            ),
        )


# ==========================================================
# UNEXPECTED RESPONSE TEST
# ==========================================================

@pytest.mark.anyio
async def test_chat_with_openrouter_invalid_response(
    monkeypatch
):
    """
    Verify that malformed OpenRouter responses are rejected.

    This protects our application if the external API returns
    something different from what we expect.
    """

    import app.services.openrouter_service as service


    # ------------------------------------------------------
    # Fake OpenRouter response with no "choices" field.
    # ------------------------------------------------------

    async def malformed_handler(
        request: httpx.Request
    ) -> httpx.Response:

        return httpx.Response(
            status_code=200,

            json={
                "unexpected": "response"
            },

            request=request,
        )


    transport = httpx.MockTransport(
        malformed_handler
    )


    class MockAsyncClient:

        def __init__(
            self,
            *args,
            **kwargs
        ):

            self.client = httpx.AsyncClient(
                transport=transport
            )


        async def __aenter__(self):

            return self.client


        async def __aexit__(
            self,
            exc_type,
            exc_value,
            traceback
        ):

            await self.client.aclose()


    monkeypatch.setattr(
        service.httpx,
        "AsyncClient",
        MockAsyncClient,
    )


    # ------------------------------------------------------
    # The malformed response should result in RuntimeError.
    # ------------------------------------------------------

    with pytest.raises(RuntimeError):

        await chat_with_openrouter(
            system_prompt=(
                "You are a CTF assistant."
            ),

            user_prompt=(
                "Test request."
            ),
        )