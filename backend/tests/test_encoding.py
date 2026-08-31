"""
=============================================================
ENCODING SERVICE TESTS
=============================================================

This file contains automated tests for the deterministic
encoding utilities.

We test the service layer directly.

Why?

Because these tests are checking whether the actual
algorithms work correctly, independent of the frontend.

Running:

    pytest

will automatically execute these tests.
"""

# ==========================================================
# IMPORTS
# ==========================================================

import pytest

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
# BASE64 TESTS
# ==========================================================

def test_base64_encode():
    """
    Verify that normal text is correctly converted to Base64.
    """

    result = encode_base64("Hello")

    assert result == "SGVsbG8="


def test_base64_decode():
    """
    Verify that Base64 can be converted back into normal text.
    """

    result = decode_base64("SGVsbG8=")

    assert result == "Hello"


def test_invalid_base64():
    """
    Verify that malformed Base64 produces a ValueError.
    """

    with pytest.raises(ValueError):

        decode_base64("This is NOT valid Base64!!!")


# ==========================================================
# BASE32 TESTS
# ==========================================================

def test_base32_encode():
    """
    Verify Base32 encoding.
    """

    result = encode_base32("Hello")

    assert result == "JBSWY3DP"


def test_base32_decode():
    """
    Verify Base32 decoding.
    """

    result = decode_base32("JBSWY3DP")

    assert result == "Hello"


# ==========================================================
# HEX TESTS
# ==========================================================

def test_hex_encode():
    """
    Verify text → hexadecimal conversion.
    """

    result = encode_hex("Hello")

    assert result == "48656c6c6f"


def test_hex_decode():
    """
    Verify hexadecimal → text conversion.
    """

    result = decode_hex("48656c6c6f")

    assert result == "Hello"


def test_invalid_hex():
    """
    Verify that malformed hexadecimal produces ValueError.
    """

    with pytest.raises(ValueError):

        decode_hex("NOT HEX")


# ==========================================================
# URL ENCODING TESTS
# ==========================================================

def test_url_encode():
    """
    Verify URL encoding of spaces and special characters.
    """

    result = encode_url("Hello World!")

    assert result == "Hello%20World%21"


def test_url_decode():
    """
    Verify URL decoding.
    """

    result = decode_url("Hello%20World%21")

    assert result == "Hello World!"


# ==========================================================
# ROT-N TESTS
# ==========================================================

def test_rot13():
    """
    Verify the classic ROT13 transformation.
    """

    result = rot_n("Hello", 13)

    assert result == "Uryyb"


def test_rot3():
    """
    Verify that arbitrary ROT-N values work.
    """

    result = rot_n("Hello", 3)

    assert result == "Khoor"


def test_rot_preserves_numbers_and_symbols():
    """
    ROT-N should modify alphabetic characters only.

    Numbers, spaces, and punctuation should remain unchanged.
    """

    result = rot_n("Hello 123!", 13)

    assert result == "Uryyb 123!"


def test_invalid_rotation():
    """
    Rotation values outside 0–25 must be rejected.
    """

    with pytest.raises(ValueError):

        rot_n("Hello", 26)


# ==========================================================
# ASCII → BINARY TESTS
# ==========================================================

def test_ascii_to_binary():
    """
    Verify ASCII → binary conversion.
    """

    result = ascii_to_binary("Hi")

    assert result == "01001000 01101001"


# ==========================================================
# BINARY → ASCII TESTS
# ==========================================================

def test_binary_to_ascii():
    """
    Verify binary → ASCII conversion.
    """

    result = binary_to_ascii(
        "01001000 01101001"
    )

    assert result == "Hi"


def test_invalid_binary_character():
    """
    Binary input may contain only 0 and 1.
    """

    with pytest.raises(ValueError):

        binary_to_ascii("01001002")


def test_invalid_binary_length():
    """
    Every binary byte must contain exactly 8 bits.
    """

    with pytest.raises(ValueError):

        binary_to_ascii("01001")