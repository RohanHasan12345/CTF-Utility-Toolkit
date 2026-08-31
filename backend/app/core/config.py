# ==========================================================
# CTF UTILITY TOOLKIT - APPLICATION CONFIGURATION
# ==========================================================
#
# This file manages configuration values used by the backend.
#
# Instead of writing sensitive information directly inside
# Python source code, we load it from environment variables.
#
# This is especially important for:
#
#     OPENROUTER_API_KEY
#
# because API keys are secrets and must not be committed to
# GitHub.
#
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict


# ==========================================================
# PROJECT ROOT
# ==========================================================
#
# __file__ points to:
#
#     backend/app/core/config.py
#
# .parents[3] moves upward:
#
#     core
#       ↓
#     app
#       ↓
#     backend
#       ↓
#     CTF-Utility-Toolkit
#
# Therefore PROJECT_ROOT points to our main project folder.
# ==========================================================

PROJECT_ROOT = Path(__file__).resolve().parents[3]


# ==========================================================
# APPLICATION SETTINGS
# ==========================================================

class Settings(BaseSettings):
    """
    Central configuration for the CTF Utility Toolkit.

    Sensitive values such as the OpenRouter API key are loaded
    from the root .env file rather than being written directly
    into the Python source code.
    """

    # ------------------------------------------------------
    # OPENROUTER API KEY
    # ------------------------------------------------------

    openrouter_api_key: str


    # ------------------------------------------------------
    # OPENROUTER MODEL
    # ------------------------------------------------------

    openrouter_model: str = "z-ai/glm-5.2:free"


    # ------------------------------------------------------
    # OPENROUTER BASE URL
    # ------------------------------------------------------

    openrouter_base_url: str = (
        "https://openrouter.ai/api/v1"
    )


    # ------------------------------------------------------
    # PYDANTIC SETTINGS CONFIGURATION
    # ------------------------------------------------------
    #
    # We explicitly tell Pydantic where our .env file is.
    #
    # This prevents the configuration from depending on which
    # directory the developer happens to run Python from.
    # ------------------------------------------------------

    model_config = SettingsConfigDict(
        env_file=PROJECT_ROOT / ".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


# ==========================================================
# CREATE SETTINGS INSTANCE
# ==========================================================
#
# This object is imported by other backend components:
#
#     from app.core.config import settings
#
# ==========================================================

settings = Settings()