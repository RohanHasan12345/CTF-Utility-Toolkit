# ==========================================================
# IMPORTS FOR URL ENCODING
# ==========================================================

# urllib.parse contains Python's built-in URL encoding and
# decoding functionality.
#
# quote()      → converts normal text into URL-safe text
# unquote()    → converts URL-encoded text back to normal text
from urllib.parse import quote, unquote

"""
===========================================================
ENCODING SERVICE
===========================================================

This file contains the deterministic encoding/decoding
functions used by the CTF Utility Toolkit.

IMPORTANT:

This file contains ONLY the actual encoding logic.

It does NOT contain:
    - FastAPI routes
    - React/frontend code
    - HTTP request handling

The API routes call these functions when the user requests
an encoding or decoding operation.
"""

import base64
import binascii


# ==========================================================
# BASE64 ENCODING
# ==========================================================

def encode_base64(text: str) -> str:
    """
    Encode normal text into Base64.

    Example:

        Input:
            Hello World

        Output:
            SGVsbG8gV29ybGQ=

    How it works:

        1. Convert normal text into UTF-8 bytes.
        2. Encode those bytes using Base64.
        3. Convert the resulting bytes back into a string.
    """

    # Convert the Python string into UTF-8 bytes.
    text_bytes = text.encode("utf-8")

    # Encode the bytes using Python's built-in Base64 encoder.
    encoded_bytes = base64.b64encode(text_bytes)

    # Convert the encoded bytes back into a normal string.
    return encoded_bytes.decode("utf-8")


# ==========================================================
# BASE64 DECODING
# ==========================================================

def decode_base64(encoded_text: str) -> str:
    """
    Decode Base64 data back into normal UTF-8 text.

    Example:

        Input:
            SGVsbG8gV29ybGQ=

        Output:
            Hello World

    The 'validate=True' option makes Python strictly check
    whether the supplied data follows Base64 rules.

    Invalid Base64 can cause binascii.Error, while invalid
    UTF-8 can cause UnicodeDecodeError.

    We catch both below and convert them into a clean
    ValueError for the API layer.
    """

    try:

        # Convert the Base64 string into bytes.
        encoded_bytes = encoded_text.encode("utf-8")

        # Decode the Base64 data.
        #
        # validate=True means invalid Base64 characters
        # should cause an error instead of being ignored.
        decoded_bytes = base64.b64decode(
            encoded_bytes,
            validate=True
        )

        # Convert the decoded bytes into normal UTF-8 text.
        decoded_text = decoded_bytes.decode("utf-8")

        return decoded_text

    except (binascii.Error, ValueError, UnicodeDecodeError) as error:

        # Convert Python's low-level error into a simple,
        # understandable error for our application.
        raise ValueError(
            "Invalid Base64 input or decoded data is not valid UTF-8 text."
        ) from error

# ==========================================================
# BASE32 ENCODING
# ==========================================================

def encode_base32(text: str) -> str:
    """
    Encode normal text into Base32.

    Example:

        Input:
            Hello

        Output:
            JBSWY3DP

    Base32 uses a restricted alphabet containing:

        A-Z
        2-7
        = (padding)

    This makes Base32 useful in CTFs because an unknown
    string containing mostly A-Z and digits 2-7 may be
    Base32 encoded.
    """

    # Convert normal text into UTF-8 bytes.
    text_bytes = text.encode("utf-8")

    # Encode the bytes using Python's Base32 encoder.
    encoded_bytes = base64.b32encode(text_bytes)

    # Convert bytes into a normal string.
    return encoded_bytes.decode("utf-8")


# ==========================================================
# BASE32 DECODING
# ==========================================================

def decode_base32(encoded_text: str) -> str:
    """
    Decode Base32 data back into normal UTF-8 text.

    Invalid Base32 input is converted into a clean
    ValueError that the API can return to the frontend.
    """

    try:

        # Convert the input string into bytes.
        encoded_bytes = encoded_text.encode("utf-8")

        # Decode the Base32 data.
        decoded_bytes = base64.b32decode(
            encoded_bytes,
            casefold=True
        )

        # Convert the decoded bytes into UTF-8 text.
        return decoded_bytes.decode("utf-8")

    except (binascii.Error, ValueError, UnicodeDecodeError) as error:

        raise ValueError(
            "Invalid Base32 input or decoded data is not valid UTF-8 text."
        ) from error


# ==========================================================
# HEX ENCODING
# ==========================================================

def encode_hex(text: str) -> str:
    """
    Convert normal text into hexadecimal representation.

    Example:

        Input:
            Hello

        Output:
            48656c6c6f

    Each character is first represented as bytes, and those
    bytes are then represented using hexadecimal digits.
    """

    # Convert the text into UTF-8 bytes.
    text_bytes = text.encode("utf-8")

    # Convert the bytes into hexadecimal.
    return text_bytes.hex()


# ==========================================================
# HEX DECODING
# ==========================================================

def decode_hex(encoded_text: str) -> str:
    """
    Convert hexadecimal data back into normal text.

    Example:

        Input:
            48656c6c6f

        Output:
            Hello
    """

    try:

        # Convert hexadecimal characters into bytes.
        decoded_bytes = bytes.fromhex(encoded_text)

        # Convert those bytes into normal UTF-8 text.
        return decoded_bytes.decode("utf-8")

    except (ValueError, UnicodeDecodeError) as error:

        raise ValueError(
            "Invalid hexadecimal input or decoded data is not valid UTF-8 text."
        ) from error


# ==========================================================
# URL ENCODING
# ==========================================================

def encode_url(text: str) -> str:
    """
    Encode text so that it can safely be used inside a URL.

    Example:

        Input:
            Hello World!

        Output:
            Hello%20World%21

    Spaces and special characters are converted into a
    percent-encoded representation.
    """

    # quote() converts characters that have special meaning
    # in URLs into their percent-encoded form.
    return quote(text, safe="")


# ==========================================================
# URL DECODING
# ==========================================================

def decode_url(encoded_text: str) -> str:
    """
    Decode URL-encoded text back into normal text.

    Example:

        Input:
            Hello%20World%21

        Output:
            Hello World!
    """

    # unquote() reverses the URL encoding operation.
    return unquote(encoded_text)

# ==========================================================
# ROT-N / CAESAR ROTATION
# ==========================================================

def rot_n(text: str, rotation: int) -> str:
    """
    Apply an alphabetical rotation to text.

    This implements ROT-N.

    Examples:

        ROT13:

            HELLO
              ↓
            URYYB

        ROT3:

            HELLO
              ↓
            KHOOR

    Important:

        - Only alphabetic characters are rotated.
        - Numbers remain unchanged.
        - Spaces remain unchanged.
        - Punctuation remains unchanged.

    rotation must be between 0 and 25.
    """

    # Ensure the rotation is within the valid alphabet range.
    if not 0 <= rotation <= 25:
        raise ValueError(
            "Rotation must be between 0 and 25."
        )

    # This list will contain each transformed character.
    result = []

    # Process the input one character at a time.
    for character in text:

        # --------------------------------------------------
        # LOWERCASE LETTERS
        # --------------------------------------------------

        if "a" <= character <= "z":

            # Convert the letter into a number from 0 to 25.
            position = ord(character) - ord("a")

            # Apply the rotation.
            rotated_position = (
                position + rotation
            ) % 26

            # Convert the rotated number back into a letter.
            rotated_character = chr(
                rotated_position + ord("a")
            )

            result.append(rotated_character)

        # --------------------------------------------------
        # UPPERCASE LETTERS
        # --------------------------------------------------

        elif "A" <= character <= "Z":

            # Convert uppercase letter into a number 0–25.
            position = ord(character) - ord("A")

            # Apply the rotation and wrap around at Z.
            rotated_position = (
                position + rotation
            ) % 26

            # Convert back into an uppercase character.
            rotated_character = chr(
                rotated_position + ord("A")
            )

            result.append(rotated_character)

        # --------------------------------------------------
        # NON-ALPHABETIC CHARACTERS
        # --------------------------------------------------

        else:

            # Numbers, spaces, punctuation, symbols, etc.
            # are left unchanged.
            result.append(character)

    # Join all transformed characters into one string.
    return "".join(result)

# ==========================================================
# ASCII → BINARY
# ==========================================================

def ascii_to_binary(text: str) -> str:
    """
    Convert normal ASCII text into binary.

    Example:

        Input:
            Hi

        Output:
            01001000 01101001

    Each ASCII character is represented using exactly
    8 binary bits.
    """

    # Convert every character into its 8-bit binary
    # representation.
    binary_values = [
        format(ord(character), "08b")
        for character in text
    ]

    # Separate each byte with a space so that the result
    # is easier for a human to read.
    return " ".join(binary_values)


# ==========================================================
# BINARY → ASCII
# ==========================================================

def binary_to_ascii(binary_text: str) -> str:
    """
    Convert binary data into ASCII text.

    Example:

        Input:
            01001000 01101001

        Output:
            Hi

    The function accepts binary bytes separated by spaces.
    """

    # Remove leading/trailing whitespace.
    cleaned_text = binary_text.strip()

    # Reject completely empty input.
    if not cleaned_text:
        raise ValueError(
            "Binary input cannot be empty."
        )

    # Split the binary data into individual byte strings.
    binary_values = cleaned_text.split()

    decoded_characters = []

    for binary_value in binary_values:

        # Each ASCII character should contain exactly
        # 8 binary digits.
        if len(binary_value) != 8:
            raise ValueError(
                "Each binary value must contain exactly 8 bits."
            )

        # Ensure that every character is either 0 or 1.
        if any(bit not in "01" for bit in binary_value):
            raise ValueError(
                "Binary input can contain only 0 and 1."
            )

        # Convert the binary string into an integer.
        number = int(binary_value, 2)

        # ASCII is normally represented by values 0–127.
        if number > 127:
            raise ValueError(
                "Binary value is outside the ASCII range."
            )

        # Convert the ASCII number into its character.
        decoded_characters.append(chr(number))

    # Combine all characters into the final string.
    return "".join(decoded_characters)