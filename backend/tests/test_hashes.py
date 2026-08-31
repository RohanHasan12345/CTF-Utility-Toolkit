# ==========================================================
# HASH SERVICE TESTS
# ==========================================================
#
# These tests verify that the hash identification logic works
# correctly.
#
# We test the service directly rather than going through HTTP.
# This makes the tests fast and isolates the deterministic
# hash logic from FastAPI.
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

# Import pytest so we can test expected errors.
import pytest

# Import the functions being tested.
from app.services.hash_service import (
    identify_hash,
    is_hexadecimal,
)


# ==========================================================
# HEXADECIMAL VALIDATION TESTS
# ==========================================================

def test_is_hexadecimal_valid():
    """
    Verify that a valid hexadecimal string is recognized.
    """

    assert is_hexadecimal(
        "5d41402abc4b2a76b9719d911017c592"
    ) is True


def test_is_hexadecimal_uppercase():
    """
    Hexadecimal characters can also be uppercase.
    """

    assert is_hexadecimal(
        "ABCDEF123456"
    ) is True


def test_is_hexadecimal_invalid():
    """
    A string containing characters outside 0-9 and A-F
    should not be considered hexadecimal.
    """

    assert is_hexadecimal(
        "hello-world"
    ) is False


# ==========================================================
# MD5 IDENTIFICATION
# ==========================================================

def test_identify_md5():
    """
    Verify that a standard 32-character hexadecimal string
    is identified as a possible MD5 hash.
    """

    result = identify_hash(
        "5d41402abc4b2a76b9719d911017c592"
    )

    assert result["length"] == 32

    assert result["is_hexadecimal"] is True

    assert result["matches"][0]["algorithm"] == "MD5"


# ==========================================================
# SHA-1 IDENTIFICATION
# ==========================================================

def test_identify_sha1():
    """
    Verify SHA-1 format detection.

    SHA-1 is normally represented using 40 hexadecimal
    characters.
    """

    result = identify_hash(
        "2aae6c35c94fcfb415dbe95f408b9ce91ee846ed"
    )

    assert result["length"] == 40

    assert result["is_hexadecimal"] is True

    assert result["matches"][0]["algorithm"] == "SHA-1"


# ==========================================================
# SHA-256 IDENTIFICATION
# ==========================================================

def test_identify_sha256():
    """
    Verify SHA-256 format detection.

    SHA-256 produces 64 hexadecimal characters.
    """

    result = identify_hash(
        "2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"
    )

    assert result["length"] == 64

    assert result["is_hexadecimal"] is True

    assert result["matches"][0]["algorithm"] == "SHA-256"


# ==========================================================
# NON-HEX HASH INPUT
# ==========================================================

def test_identify_non_hex_value():
    """
    Verify that a non-hexadecimal string does not produce a
    false hash match.
    """

    result = identify_hash(
        "hello world"
    )

    assert result["is_hexadecimal"] is False

    assert result["matches"] == []


# ==========================================================
# EMPTY INPUT
# ==========================================================

def test_identify_empty_hash():
    """
    An empty hash should raise ValueError.
    """

    with pytest.raises(ValueError):

        identify_hash(
            ""
        )


# ==========================================================
# WHITESPACE HANDLING
# ==========================================================

def test_identify_strips_whitespace():
    """
    Leading and trailing whitespace should not affect hash
    identification.

    This is useful because users may copy/paste hashes with
    accidental spaces or newlines.
    """

    result = identify_hash(
        "  5d41402abc4b2a76b9719d911017c592  "
    )

    assert result["input"] == (
        "5d41402abc4b2a76b9719d911017c592"
    )

    assert result["matches"][0]["algorithm"] == "MD5"



# ==========================================================
# LOCAL HASH CRACKING TESTS
# ==========================================================
#
# These tests verify the wordlist-based cracking engine.
#
# IMPORTANT:
#
# These tests do not contact the internet.
#
# Every hash is calculated locally using Python's hashlib.
# ==========================================================


# ==========================================================
# IMPORT CRACKING FUNCTION
# ==========================================================

from app.services.hash_service import crack_hash


# ==========================================================
# MD5 CRACKING — PASSWORD FOUND
# ==========================================================

def test_crack_md5_found():
    """
    Verify that the cracker can find a plaintext contained
    inside a local wordlist.

    MD5("hello") is:

        5d41402abc4b2a76b9719d911017c592
    """

    wordlist = [
        "admin",
        "password",
        "hello",
        "test",
    ]

    result = crack_hash(
        target_hash="5d41402abc4b2a76b9719d911017c592",
        algorithm="MD5",
        wordlist=wordlist,
    )

    assert result["found"] is True
    assert result["plaintext"] == "hello"
    assert result["attempts"] == 3
    assert result["algorithm"] == "MD5"


# ==========================================================
# MD5 CRACKING — PASSWORD NOT FOUND
# ==========================================================

def test_crack_md5_not_found():
    """
    Verify that the cracker correctly reports when the
    plaintext does not exist in the wordlist.
    """

    wordlist = [
        "admin",
        "password",
        "test",
    ]

    result = crack_hash(
        target_hash="5d41402abc4b2a76b9719d911017c592",
        algorithm="MD5",
        wordlist=wordlist,
    )

    assert result["found"] is False
    assert result["plaintext"] is None
    assert result["attempts"] == 3


# ==========================================================
# SHA-1 CRACKING
# ==========================================================
#
# This test verifies that our local wordlist cracker can
# recover a plaintext when the target hash was generated
# using SHA-1.
#
# SHA-1("hello") =
#
# aaf4c61ddcc5e8a2dabede0f3b482cd9aea9434d
#
# The word "hello" is the second candidate in the wordlist,
# so the cracker should find it after exactly 2 attempts.
# ==========================================================

def test_crack_sha1():
    """
    Verify SHA-1 cracking using a small local wordlist.

    The target hash corresponds to:

        SHA-1("hello")

    Therefore the expected plaintext is:

        "hello"
    """

    # ------------------------------------------------------
    # LOCAL WORDLIST
    # ------------------------------------------------------
    #
    # The cracker will test these candidates in order:
    #
    #   1. admin
    #   2. hello       ← correct password
    #   3. password
    #
    # Because "hello" is the second item, the expected
    # number of attempts is 2.
    # ------------------------------------------------------

    wordlist = [
        "admin",
        "hello",
        "password",
    ]

    # ------------------------------------------------------
    # RUN THE LOCAL HASH CRACKER
    # ------------------------------------------------------

    result = crack_hash(
        target_hash="aaf4c61ddcc5e8a2dabede0f3b482cd9aea9434d",
        algorithm="SHA-1",
        wordlist=wordlist,
    )

    # ------------------------------------------------------
    # VERIFY THE RESULT
    # ------------------------------------------------------

    # The plaintext should have been found.
    assert result["found"] is True

    # The matching plaintext should be "hello".
    assert result["plaintext"] == "hello"

    # "admin" was tested first, then "hello".
    assert result["attempts"] == 2

    # The service should report the normalized algorithm name.
    assert result["algorithm"] == "SHA-1"


# ==========================================================
# SHA-256 CRACKING
# ==========================================================

def test_crack_sha256():
    """
    Verify SHA-256 cracking.

    SHA-256("hello") is:

        2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824
    """

    wordlist = [
        "test",
        "hello",
        "admin",
    ]

    result = crack_hash(
        target_hash="2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824",
        algorithm="SHA-256",
        wordlist=wordlist,
    )

    assert result["found"] is True
    assert result["plaintext"] == "hello"
    assert result["attempts"] == 2


# ==========================================================
# CASE-INSENSITIVE ALGORITHM
# ==========================================================

def test_crack_algorithm_case_insensitive():
    """
    Verify that algorithm names are normalized.

    "md5", "Md5" and "MD5" should all work.
    """

    result = crack_hash(
        target_hash="5d41402abc4b2a76b9719d911017c592",
        algorithm="md5",
        wordlist=["hello"],
    )

    assert result["found"] is True
    assert result["plaintext"] == "hello"


# ==========================================================
# CASE-INSENSITIVE HASH
# ==========================================================

def test_crack_uppercase_hash():
    """
    Verify that uppercase hexadecimal hash representations
    are accepted.
    """

    result = crack_hash(
        target_hash="5D41402ABC4B2A76B9719D911017C592",
        algorithm="MD5",
        wordlist=["hello"],
    )

    assert result["found"] is True
    assert result["plaintext"] == "hello"


# ==========================================================
# WHITESPACE IN WORDLIST
# ==========================================================

def test_crack_wordlist_whitespace():
    """
    Wordlists commonly come from text files.

    Each line may contain a trailing newline.

    The cracker should therefore remove surrounding whitespace.
    """

    wordlist = [
        "admin\n",
        "hello\n",
        "password\n",
    ]

    result = crack_hash(
        target_hash="5d41402abc4b2a76b9719d911017c592",
        algorithm="MD5",
        wordlist=wordlist,
    )

    assert result["found"] is True
    assert result["plaintext"] == "hello"


# ==========================================================
# MAXIMUM ATTEMPT LIMIT
# ==========================================================

def test_crack_max_attempts():
    """
    Verify that the cracker respects the maximum attempt
    limit.

    Only the first two candidates should be tested.
    """

    wordlist = [
        "one",
        "two",
        "hello",
        "four",
    ]

    result = crack_hash(
        target_hash="5d41402abc4b2a76b9719d911017c592",
        algorithm="MD5",
        wordlist=wordlist,
        max_attempts=2,
    )

    # "hello" is the third candidate, but the limit is 2.
    # Therefore it must not be tested.
    assert result["found"] is False

    assert result["plaintext"] is None

    assert result["attempts"] == 2


# ==========================================================
# INVALID ALGORITHM
# ==========================================================

def test_crack_invalid_algorithm():
    """
    Unsupported algorithms should be rejected instead of
    being passed blindly to the hashing engine.
    """

    with pytest.raises(ValueError):

        crack_hash(
            target_hash="abc",
            algorithm="UNKNOWN",
            wordlist=["hello"],
        )


# ==========================================================
# EMPTY TARGET HASH
# ==========================================================

def test_crack_empty_target_hash():
    """
    An empty target hash is invalid.
    """

    with pytest.raises(ValueError):

        crack_hash(
            target_hash="",
            algorithm="MD5",
            wordlist=["hello"],
        )


# ==========================================================
# INVALID ATTEMPT LIMIT
# ==========================================================

def test_crack_invalid_max_attempts():
    """
    max_attempts must be greater than zero.
    """

    with pytest.raises(ValueError):

        crack_hash(
            target_hash="5d41402abc4b2a76b9719d911017c592",
            algorithm="MD5",
            wordlist=["hello"],
            max_attempts=0,
        )