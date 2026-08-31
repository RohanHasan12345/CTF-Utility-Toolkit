# ==========================================================
# CTF UTILITY TOOLKIT - OPENROUTER SERVICE
# ==========================================================
#
# This file is responsible for communicating with the
# OpenRouter API.
#
# IMPORTANT ARCHITECTURE RULE
# ----------------------------------------------------------
#
# The frontend NEVER communicates directly with OpenRouter.
#
# Instead:
#
#     React Frontend
#          │
#          ▼
#     FastAPI Backend
#          │
#          ▼
#     This Service
#          │
#          ▼
#     OpenRouter
#          │
#          ▼
#     GLM 5.2
#
# This keeps the OpenRouter API key safely on the backend.
#
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

# httpx allows Python to communicate with web APIs using
# HTTP/HTTPS requests.
import httpx

# Import our centralized application configuration.
#
# This gives us access to:
#
#     settings.openrouter_api_key
#     settings.openrouter_model
#     settings.openrouter_base_url
#
from app.core.config import settings


# ==========================================================
# CONSTANTS
# ==========================================================

# Maximum number of characters that we allow in an AI input.
#
# This is an important security/resource protection measure.
#
# We do not want someone to paste an enormous file into the
# AI endpoint and consume excessive API resources.
MAX_INPUT_LENGTH = 20_000


# Maximum number of tokens requested from the model.
#
# A token is approximately a small piece of text.
#
# Limiting the output prevents the AI from generating an
# unnecessarily large response.
MAX_OUTPUT_TOKENS = 1_000


# How long we allow the HTTP request to wait.
#
# The values are in seconds.
#
# If OpenRouter takes too long to respond, httpx will stop
# waiting instead of leaving the backend process hanging.
REQUEST_TIMEOUT = 60.0


# ==========================================================
# INPUT VALIDATION
# ==========================================================

def validate_ai_input(user_input: str) -> str:
    """
    Validate and normalize text before sending it to the AI.

    Parameters
    ----------
    user_input:
        Text supplied by the user.

    Returns
    -------
    str
        Cleaned input text.

    Raises
    ------
    ValueError
        If the input is invalid or too large.
    """

    # ------------------------------------------------------
    # TYPE CHECK
    # ------------------------------------------------------
    #
    # Normally Pydantic will already make sure the API
    # receives a string.
    #
    # However, this service may also be called directly from
    # Python, so we validate it here as a second defense.
    # ------------------------------------------------------

    if not isinstance(user_input, str):
        raise ValueError(
            "AI input must be a string."
        )


    # ------------------------------------------------------
    # REMOVE UNNECESSARY OUTER WHITESPACE
    # ------------------------------------------------------

    cleaned_input = user_input.strip()


    # ------------------------------------------------------
    # EMPTY INPUT CHECK
    # ------------------------------------------------------

    if not cleaned_input:
        raise ValueError(
            "AI input cannot be empty."
        )


    # ------------------------------------------------------
    # LENGTH LIMIT
    # ------------------------------------------------------
    #
    # This protects the application from unnecessarily large
    # requests.
    # ------------------------------------------------------

    if len(cleaned_input) > MAX_INPUT_LENGTH:
        raise ValueError(
            f"AI input cannot exceed "
            f"{MAX_INPUT_LENGTH} characters."
        )


    # Return the validated input.
    return cleaned_input


# ==========================================================
# OPENROUTER CHAT FUNCTION
# ==========================================================

async def chat_with_openrouter(
    system_prompt: str,
    user_prompt: str,
) -> str:
    """
    Send a conversation to the configured OpenRouter model.

    Parameters
    ----------
    system_prompt:
        Instructions describing how the AI should behave.

    user_prompt:
        The actual task/data supplied by the user.

    Returns
    -------
    str
        The model's generated response.

    Raises
    ------
    ValueError
        For invalid input.

    RuntimeError
        If OpenRouter returns an API error or an unexpected
        response.
    """

    # ------------------------------------------------------
    # VALIDATE SYSTEM PROMPT
    # ------------------------------------------------------

    system_prompt = validate_ai_input(
        system_prompt
    )


    # ------------------------------------------------------
    # VALIDATE USER PROMPT
    # ------------------------------------------------------

    user_prompt = validate_ai_input(
        user_prompt
    )


    # ======================================================
    # BUILD OPENROUTER URL
    # ======================================================
    #
    # Our configuration contains:
    #
    #     https://openrouter.ai/api/v1
    #
    # The chat completion endpoint is:
    #
    #     /chat/completions
    #
    # Therefore the final URL becomes:
    #
    #     https://openrouter.ai/api/v1/chat/completions
    #
    # ======================================================

    url = (
        f"{settings.openrouter_base_url}"
        "/chat/completions"
    )


    # ======================================================
    # HTTP HEADERS
    # ======================================================
    #
    # Authorization proves that our application has permission
    # to use the OpenRouter API.
    #
    # IMPORTANT:
    #
    # The API key comes from .env.
    #
    # It is NEVER hardcoded here.
    # ======================================================

    headers = {
        "Authorization": (
            f"Bearer {settings.openrouter_api_key}"
        ),
        "Content-Type": "application/json",
    }


    # ======================================================
    # REQUEST BODY
    # ======================================================
    #
    # OpenRouter accepts the standard chat-completion format.
    #
    # We provide:
    #
    #     model
    #     messages
    #     temperature
    #     max_tokens
    #
    # The messages contain two roles:
    #
    #     system → instructions for the AI
    #     user   → actual user task
    # ======================================================

    payload = {
        "model": settings.openrouter_model,

        "messages": [
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ],

        # Lower temperature makes responses more consistent.
        "temperature": 0.2,

        # Prevent excessively long responses.
        "max_tokens": MAX_OUTPUT_TOKENS,
    }


    # ======================================================
    # SEND REQUEST
    # ======================================================
    #
    # AsyncClient allows FastAPI to handle other requests
    # while waiting for OpenRouter.
    # ======================================================

    try:

        async with httpx.AsyncClient(
            timeout=REQUEST_TIMEOUT
        ) as client:

            response = await client.post(
                url,
                headers=headers,
                json=payload,
            )


    # ======================================================
    # NETWORK ERROR
    # ======================================================

    except httpx.RequestError as error:

        # Do not expose low-level internal details to the
        # frontend.
        raise RuntimeError(
            "Unable to connect to OpenRouter."
        ) from error


    # ======================================================
    # CHECK HTTP STATUS
    # ======================================================
    #
    # A successful API request normally returns HTTP 200.
    #
    # Other statuses can mean:
    #
    #     401 → invalid API key
    #     403 → permission problem
    #     429 → rate limit
    #     500 → server problem
    #
    # We handle these without exposing the API key.
    # ======================================================

    if response.status_code != 200:

        try:
            error_data = response.json()
        except ValueError:
            error_data = response.text

        raise RuntimeError(
            f"OpenRouter returned an API error "
            f"(HTTP {response.status_code}): {error_data}"
        )


    # ======================================================
    # PARSE RESPONSE JSON
    # ======================================================

    try:

        data = response.json()

    except ValueError as error:

        raise RuntimeError(
            "OpenRouter returned invalid JSON."
        ) from error


    # ======================================================
    # EXTRACT MODEL RESPONSE
    # ======================================================
    #
    # A normal OpenAI-compatible chat response has a structure
    # similar to:
    #
    # {
    #     "choices": [
    #         {
    #             "message": {
    #                 "content": "AI response..."
    #             }
    #         }
    #     ]
    # }
    #
    # We safely check each level before accessing it.
    # ======================================================

    try:

        content = data["choices"][0]["message"]["content"]

    except (KeyError, IndexError, TypeError) as error:

        raise RuntimeError(
            "OpenRouter returned an unexpected response."
        ) from error


    # ======================================================
    # FINAL RESPONSE VALIDATION
    # ======================================================

    if not isinstance(content, str):

        raise RuntimeError(
            "OpenRouter returned an invalid response."
        )


    content = content.strip()


    if not content:

        raise RuntimeError(
            "OpenRouter returned an empty response."
        )


    # ======================================================
    # RETURN AI RESPONSE
    # ======================================================

    return content