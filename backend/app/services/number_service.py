# ==========================================================
# CTF UTILITY TOOLKIT - NUMBER BASE SERVICE
# ==========================================================
#
# This file contains the deterministic logic for converting
# numbers between common bases used in CTF challenges.
#
# Supported bases:
#
#     2  -> Binary
#     8  -> Octal
#     10 -> Decimal
#     16 -> Hexadecimal
#
# ----------------------------------------------------------
# ARCHITECTURE
# ----------------------------------------------------------
#
# Frontend
#     ↓
# FastAPI route
#     ↓
# number_service.py
#     ↓
# Python integer conversion
#     ↓
# JSON result
#
# No external API or LLM is required.
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

from typing import Any, Dict


# ==========================================================
# SUPPORTED BASES
# ==========================================================
#
# We explicitly define which bases our application supports.
#
# This is safer than allowing arbitrary values from the
# user.
# ==========================================================

SUPPORTED_BASES = {
    2,
    8,
    10,
    16,
}


# ==========================================================
# VALIDATE BASE
# ==========================================================

def validate_base(base: int) -> int:
    """
    Validate that the supplied number base is supported.

    Parameters:
        base:
            Number base supplied by the caller.

    Returns:
        The validated base.

    Raises:
        ValueError:
            If the base is not one of:
                2, 8, 10, 16
    """

    # ------------------------------------------------------
    # TYPE CHECK
    # ------------------------------------------------------

    if not isinstance(base, int):

        raise ValueError(
            "Base must be an integer."
        )


    # ------------------------------------------------------
    # SUPPORTED BASE CHECK
    # ------------------------------------------------------

    if base not in SUPPORTED_BASES:

        raise ValueError(
            "Unsupported base. Use 2, 8, 10, or 16."
        )


    return base


# ==========================================================
# CLEAN NUMBER INPUT
# ==========================================================

def clean_number(value: str) -> str:
    """
    Clean and validate the supplied number string.

    Surrounding whitespace is removed.

    The actual base-specific validation is performed later
    by Python's integer conversion.
    """

    # ------------------------------------------------------
    # TYPE CHECK
    # ------------------------------------------------------

    if not isinstance(value, str):

        raise ValueError(
            "Number value must be a string."
        )


    # ------------------------------------------------------
    # REMOVE OUTER WHITESPACE
    # ------------------------------------------------------

    value = value.strip()


    # ------------------------------------------------------
    # EMPTY INPUT CHECK
    # ------------------------------------------------------

    if not value:

        raise ValueError(
            "Number value cannot be empty."
        )


    # ------------------------------------------------------
    # INPUT SIZE LIMIT
    # ------------------------------------------------------
    #
    # Extremely large integers are unnecessary for this
    # lightweight CTF utility and could consume excessive
    # resources.

    if len(value) > 10_000:

        raise ValueError(
            "Number value is too large."
        )


    return value


# ==========================================================
# CONVERT NUMBER
# ==========================================================

def convert_number(
    value: str,
    from_base: int,
) -> Dict[str, Any]:
    """
    Convert a number from one base into all supported bases.

    Parameters:
        value:
            Number represented as a string.

        from_base:
            Base in which the input number is currently
            represented.

    Returns:
        Dictionary containing the decimal, binary, octal,
        and hexadecimal representations.

    Example:

        convert_number("65", 10)

    returns values equivalent to:

        {
            "input": "65",
            "from_base": 10,
            "decimal": "65",
            "binary": "1000001",
            "octal": "101",
            "hexadecimal": "41"
        }
    """

    # ------------------------------------------------------
    # VALIDATE BASE
    # ------------------------------------------------------

    from_base = validate_base(
        from_base
    )


    # ------------------------------------------------------
    # CLEAN INPUT
    # ------------------------------------------------------

    value = clean_number(
        value
    )


    # ------------------------------------------------------
    # CONVERT INPUT TO INTEGER
    # ------------------------------------------------------
    #
    # int(value, base) tells Python:
    #
    # "Interpret this string as a number written in this
    # base."
    #
    # Example:
    #
    #     int("41", 16)
    #
    # gives:
    #
    #     65

    try:

        number = int(
            value,
            from_base
        )

    except ValueError as error:

        raise ValueError(
            f"'{value}' is not a valid base-{from_base} number."
        ) from error


    # ------------------------------------------------------
    # CREATE CONVERSIONS
    # ------------------------------------------------------
    #
    # Python provides built-in functions for binary, octal,
    # and hexadecimal representation.
    #
    # The [2:] removes prefixes such as:
    #
    #     0b -> binary
    #     0o -> octal
    #     0x -> hexadecimal

    binary = bin(number)[2:]

    octal = oct(number)[2:]

    hexadecimal = hex(number)[2:].upper()


    # ------------------------------------------------------
    # RETURN RESULT
    # ------------------------------------------------------

    return {
        "input": value,
        "from_base": from_base,

        "decimal": str(number),

        "binary": binary,

        "octal": octal,

        "hexadecimal": hexadecimal,
    }