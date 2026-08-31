# ==========================================================
# NUMBER BASE SERVICE TESTS
# ==========================================================
#
# These tests verify conversion between:
#
#     Binary
#     Octal
#     Decimal
#     Hexadecimal
#
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

import pytest

from app.services.number_service import (
    convert_number,
    validate_base,
    clean_number,
)


# ==========================================================
# DECIMAL CONVERSION
# ==========================================================

def test_decimal_conversion():
    """
    Decimal 65 should convert to:
        Binary      = 1000001
        Octal       = 101
        Hexadecimal = 41
    """

    result = convert_number(
        "65",
        10,
    )

    assert result["decimal"] == "65"

    assert result["binary"] == "1000001"

    assert result["octal"] == "101"

    assert result["hexadecimal"] == "41"


# ==========================================================
# HEXADECIMAL CONVERSION
# ==========================================================

def test_hexadecimal_conversion():
    """
    Hexadecimal 41 represents decimal 65.
    """

    result = convert_number(
        "41",
        16,
    )

    assert result["decimal"] == "65"

    assert result["binary"] == "1000001"

    assert result["octal"] == "101"


# ==========================================================
# BINARY CONVERSION
# ==========================================================

def test_binary_conversion():
    """
    Binary 1000001 represents decimal 65.
    """

    result = convert_number(
        "1000001",
        2,
    )

    assert result["decimal"] == "65"

    assert result["hexadecimal"] == "41"


# ==========================================================
# OCTAL CONVERSION
# ==========================================================

def test_octal_conversion():
    """
    Octal 101 represents decimal 65.
    """

    result = convert_number(
        "101",
        8,
    )

    assert result["decimal"] == "65"

    assert result["hexadecimal"] == "41"


# ==========================================================
# LOWERCASE HEX INPUT
# ==========================================================

def test_lowercase_hex():
    """
    Hexadecimal input can contain lowercase letters.
    """

    result = convert_number(
        "ff",
        16,
    )

    assert result["decimal"] == "255"

    assert result["hexadecimal"] == "FF"


# ==========================================================
# WHITESPACE
# ==========================================================

def test_number_whitespace():
    """
    Surrounding whitespace should be removed.
    """

    result = convert_number(
        "  65  ",
        10,
    )

    assert result["decimal"] == "65"


# ==========================================================
# INVALID BINARY
# ==========================================================

def test_invalid_binary():
    """
    Binary numbers can contain only 0 and 1.
    """

    with pytest.raises(ValueError):

        convert_number(
            "102",
            2,
        )


# ==========================================================
# INVALID HEXADECIMAL
# ==========================================================

def test_invalid_hexadecimal():
    """
    'G' is not a valid hexadecimal digit.
    """

    with pytest.raises(ValueError):

        convert_number(
            "1G",
            16,
        )


# ==========================================================
# INVALID OCTAL
# ==========================================================

def test_invalid_octal():
    """
    8 is not a valid octal digit.
    """

    with pytest.raises(ValueError):

        convert_number(
            "108",
            8,
        )


# ==========================================================
# EMPTY INPUT
# ==========================================================

def test_empty_number():
    """
    Empty input should be rejected.
    """

    with pytest.raises(ValueError):

        convert_number(
            "",
            10,
        )


# ==========================================================
# INVALID BASE
# ==========================================================

def test_invalid_base():
    """
    Only bases 2, 8, 10, and 16 are supported.
    """

    with pytest.raises(ValueError):

        validate_base(7)


# ==========================================================
# STRING BASE
# ==========================================================

def test_string_base():
    """
    The base must be an integer.
    """

    with pytest.raises(ValueError):

        validate_base("16")


# ==========================================================
# LARGE INPUT
# ==========================================================

def test_large_number_rejected():
    """
    Extremely large input should be rejected.
    """

    with pytest.raises(ValueError):

        clean_number(
            "1" * 10_001
        )


# ==========================================================
# ZERO
# ==========================================================

def test_zero():
    """
    Zero should convert correctly.
    """

    result = convert_number(
        "0",
        10,
    )

    assert result["decimal"] == "0"

    assert result["binary"] == "0"

    assert result["octal"] == "0"

    assert result["hexadecimal"] == "0"