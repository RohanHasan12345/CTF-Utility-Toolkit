"""
=============================================================
CAESAR CIPHER TESTS
=============================================================

These tests verify the Caesar cipher implementation.

We test the service layer directly instead of going through
FastAPI.

This makes the tests:

    - Fast
    - Simple
    - Independent of the frontend
    - Easy to run automatically

Run with:

    pytest
"""


# ==========================================================
# IMPORTS
# ==========================================================

from app.services.cipher_service import (
    caesar_cipher,
    caesar_brute_force,
    vigenere_cipher,
    atbash_cipher,
    substitution_cipher,
)


# ==========================================================
# BASIC CAESAR ENCRYPTION
# ==========================================================

def test_caesar_encryption():
    """
    HELLO shifted by 3 should become KHOOR.
    """

    result = caesar_cipher(
        "HELLO",
        3
    )

    assert result == "KHOOR"


# ==========================================================
# BASIC CAESAR DECRYPTION
# ==========================================================

def test_caesar_decryption():
    """
    KHOOR shifted backwards by 3 should become HELLO.
    """

    result = caesar_cipher(
        "KHOOR",
        -3
    )

    assert result == "HELLO"


# ==========================================================
# LOWERCASE SUPPORT
# ==========================================================

def test_caesar_lowercase():
    """
    Lowercase letters should remain lowercase.
    """

    result = caesar_cipher(
        "hello",
        3
    )

    assert result == "khoor"


# ==========================================================
# WRAP-AROUND
# ==========================================================

def test_caesar_wrap_around():
    """
    Z shifted by 1 should wrap around to A.
    """

    result = caesar_cipher(
        "Z",
        1
    )

    assert result == "A"


# ==========================================================
# NON-ALPHABETIC CHARACTERS
# ==========================================================

def test_caesar_preserves_non_letters():
    """
    Numbers, spaces, and punctuation must not change.
    """

    result = caesar_cipher(
        "Hello 123!",
        13
    )

    assert result == "Uryyb 123!"


# ==========================================================
# LARGE SHIFT
# ==========================================================

def test_caesar_large_shift():
    """
    A shift larger than 26 should still work because the
    implementation uses modulo 26.
    """

    result = caesar_cipher(
        "A",
        27
    )

    assert result == "B"


# ==========================================================
# BRUTE FORCE
# ==========================================================

def test_caesar_brute_force():
    """
    The brute-force solver must generate all 26 shifts.
    """

    results = caesar_brute_force("KHOOR")

    # There should be exactly 26 possible Caesar shifts.
    assert len(results) == 26


def test_caesar_brute_force_contains_hello():
    """
    One of the brute-force results for KHOOR should be HELLO.
    """

    results = caesar_brute_force("KHOOR")

    # Extract only the generated plaintext strings.
    plaintexts = [
        item["text"]
        for item in results
    ]

    assert "HELLO" in plaintexts

# ==========================================================
# VIGENÈRE ENCRYPTION
# ==========================================================

def test_vigenere_encryption():
    """
    Verify standard Vigenère encryption.

    HELLO + KEY should produce RIJVS.
    """

    result = vigenere_cipher(
        "HELLO",
        "KEY"
    )

    assert result == "RIJVS"


# ==========================================================
# VIGENÈRE DECRYPTION
# ==========================================================

def test_vigenere_decryption():
    """
    Verify Vigenère decryption.

    RIJVS decrypted with KEY should produce HELLO.
    """

    result = vigenere_cipher(
        "RIJVS",
        "KEY",
        decrypt=True
    )

    assert result == "HELLO"


# ==========================================================
# LOWERCASE VIGENÈRE
# ==========================================================

def test_vigenere_lowercase():
    """
    Verify that lowercase input remains lowercase.
    """

    result = vigenere_cipher(
        "hello",
        "key"
    )

    assert result == "rijvs"


# ==========================================================
# KEY CYCLING
# ==========================================================

def test_vigenere_key_cycles():
    """
    Verify that a short key is repeatedly reused.

    The key should cycle when the plaintext is longer than
    the key.
    """

    encrypted = vigenere_cipher(
        "HELLOWORLD",
        "KEY"
    )

    decrypted = vigenere_cipher(
        encrypted,
        "KEY",
        decrypt=True
    )

    # Decryption should recover the original message.
    assert decrypted == "HELLOWORLD"


# ==========================================================
# SPACES AND PUNCTUATION
# ==========================================================

def test_vigenere_preserves_non_letters():
    """
    Verify that spaces, numbers and punctuation remain
    unchanged.
    """

    encrypted = vigenere_cipher(
        "HELLO 123!",
        "KEY"
    )

    decrypted = vigenere_cipher(
        encrypted,
        "KEY",
        decrypt=True
    )

    assert decrypted == "HELLO 123!"


# ==========================================================
# EMPTY KEY
# ==========================================================

def test_vigenere_empty_key():
    """
    A Vigenère cipher cannot operate without a key.
    """

    import pytest

    with pytest.raises(ValueError):

        vigenere_cipher(
            "HELLO",
            ""
        )


# ==========================================================
# INVALID KEY
# ==========================================================

def test_vigenere_non_alphabetic_key():
    """
    A key containing only numbers/symbols is invalid because
    there are no alphabetic characters to use as shifts.
    """

    import pytest

    with pytest.raises(ValueError):

        vigenere_cipher(
            "HELLO",
            "123!@#"
        )


# ==========================================================
# ATBASH ENCRYPTION
# ==========================================================

def test_atbash_encryption():
    """
    Verify standard Atbash transformation.

    HELLO should become SVOOL.
    """

    result = atbash_cipher(
        "HELLO"
    )

    assert result == "SVOOL"


# ==========================================================
# ATBASH DECRYPTION
# ==========================================================

def test_atbash_decryption():
    """
    Atbash is self-inverse.

    Applying it to SVOOL should recover HELLO.
    """

    result = atbash_cipher(
        "SVOOL"
    )

    assert result == "HELLO"


# ==========================================================
# LOWERCASE ATBASH
# ==========================================================

def test_atbash_lowercase():
    """
    Verify that lowercase letters remain lowercase.
    """

    result = atbash_cipher(
        "hello"
    )

    assert result == "svool"


# ==========================================================
# MIXED CASE
# ==========================================================

def test_atbash_mixed_case():
    """
    Verify that uppercase and lowercase letters are handled
    independently.
    """

    result = atbash_cipher(
        "Hello"
    )

    assert result == "Svool"


# ==========================================================
# NON-ALPHABETIC CHARACTERS
# ==========================================================

def test_atbash_preserves_non_letters():
    """
    Numbers, spaces and punctuation should remain unchanged.
    """

    result = atbash_cipher(
        "Hello 123!"
    )

    assert result == "Svool 123!"


# ==========================================================
# DOUBLE ATBASH
# ==========================================================

def test_atbash_double_application():
    """
    Applying Atbash twice should return the original text.

    This demonstrates the self-inverse property of Atbash.
    """

    original = "Hello World! 123"

    encrypted = atbash_cipher(
        original
    )

    decrypted = atbash_cipher(
        encrypted
    )

    assert decrypted == original


# ==========================================================
# SUBSTITUTION CIPHER TEST DATA
# ==========================================================

# This alphabet is deliberately chosen so that every letter
# maps to a different letter.
SUBSTITUTION_ALPHABET = (
    "QWERTYUIOPASDFGHJKLZXCVBNM"
)


# ==========================================================
# SUBSTITUTION ENCRYPTION
# ==========================================================

def test_substitution_encryption():
    """
    Verify substitution cipher encryption.

    Using the QWERTY-based alphabet:

        H → I
        E → T
        L → S
        L → S
        O → G

    Therefore:

        HELLO → ITSSG
    """

    result = substitution_cipher(
        "HELLO",
        SUBSTITUTION_ALPHABET
    )

    assert result == "ITSSG"


# ==========================================================
# SUBSTITUTION DECRYPTION
# ==========================================================

def test_substitution_decryption():
    """
    Verify substitution cipher decryption.

    ITSSG should decrypt back into HELLO.
    """

    result = substitution_cipher(
        "ITSSG",
        SUBSTITUTION_ALPHABET,
        decrypt=True
    )

    assert result == "HELLO"


# ==========================================================
# LOWERCASE SUBSTITUTION
# ==========================================================

def test_substitution_lowercase():
    """
    Verify that lowercase characters remain lowercase.
    """

    result = substitution_cipher(
        "hello",
        SUBSTITUTION_ALPHABET
    )

    assert result == "itssg"


# ==========================================================
# MIXED CASE SUBSTITUTION
# ==========================================================

def test_substitution_mixed_case():
    """
    Verify that uppercase and lowercase characters are
    handled correctly.
    """

    result = substitution_cipher(
        "Hello",
        SUBSTITUTION_ALPHABET
    )

    assert result == "Itssg"


# ==========================================================
# NON-ALPHABETIC CHARACTERS
# ==========================================================

def test_substitution_preserves_non_letters():
    """
    Numbers, spaces and punctuation should remain unchanged.
    """

    result = substitution_cipher(
        "Hello 123!",
        SUBSTITUTION_ALPHABET
    )

    assert result == "Itssg 123!"


# ==========================================================
# ROUND-TRIP TEST
# ==========================================================

def test_substitution_round_trip():
    """
    Encrypting and then decrypting should return the original
    message.

    This is one of the most important tests for a reversible
    cipher.
    """

    original = "Hello World! 123"

    encrypted = substitution_cipher(
        original,
        SUBSTITUTION_ALPHABET
    )

    decrypted = substitution_cipher(
        encrypted,
        SUBSTITUTION_ALPHABET,
        decrypt=True
    )

    assert decrypted == original


# ==========================================================
# INVALID ALPHABET LENGTH
# ==========================================================

def test_substitution_invalid_alphabet_length():
    """
    A substitution alphabet must contain exactly 26 letters.
    """

    import pytest

    with pytest.raises(ValueError):

        substitution_cipher(
            "HELLO",
            "ABC"
        )


# ==========================================================
# INVALID ALPHABET CHARACTERS
# ==========================================================

def test_substitution_invalid_alphabet_characters():
    """
    The substitution alphabet cannot contain numbers or
    special characters.
    """

    import pytest

    with pytest.raises(ValueError):

        substitution_cipher(
            "HELLO",
            "QWERTYUIOPASDFGHJKLZXCVBN1"
        )


# ==========================================================
# DUPLICATE ALPHABET CHARACTERS
# ==========================================================

def test_substitution_duplicate_alphabet():
    """
    Every character in the substitution alphabet must be
    unique.

    Duplicate letters would make the mapping ambiguous.
    """

    import pytest

    with pytest.raises(ValueError):

        substitution_cipher(
            "HELLO",
            "AAAAAAAAAAAAAAAAAAAAAAAAAA"
        )