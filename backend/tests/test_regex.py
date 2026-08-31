# ==========================================================
# REGEX SERVICE TESTS
# ==========================================================
#
# These tests verify the Regex Tester functionality.
#
# We test:
#
#     - Basic matching
#     - Multiple matches
#     - No matches
#     - CTF flag presets
#     - IP address preset
#     - Email preset
#     - Hash presets
#     - Invalid regex
#     - Empty regex
#     - Large input protection
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

import pytest

from app.services.regex_service import (
    run_regex_test,
    validate_pattern,
    get_regex_presets,
)


# ==========================================================
# BASIC REGEX MATCH
# ==========================================================

def test_basic_regex_match():
    """
    Verify that a simple regex can find text.
    """

    result = run_regex_test(
        pattern=r"hello",
        text="hello world",
    )

    assert result["matched"] is True

    assert result["match_count"] == 1

    assert result["matches"][0]["text"] == "hello"


# ==========================================================
# NO MATCH
# ==========================================================

def run_regex_test_no_match():
    """
    Verify that the service correctly reports when there is
    no match.
    """

    result = run_regex_test(
        pattern=r"admin",
        text="hello world",
    )

    assert result["matched"] is False

    assert result["match_count"] == 0

    assert result["matches"] == []


# ==========================================================
# MULTIPLE MATCHES
# ==========================================================

def run_regex_test_multiple_matches():
    """
    Verify that multiple occurrences can be found.
    """

    result = run_regex_test(
        pattern=r"flag",
        text="flag one flag two flag three",
    )

    assert result["matched"] is True

    assert result["match_count"] == 3


# ==========================================================
# GENERIC FLAG PRESET
# ==========================================================

def test_generic_flag_preset():
    """
    Verify the generic flag preset.
    """

    presets = get_regex_presets()

    pattern = presets["generic_flag"]["pattern"]

    result = run_regex_test(
        pattern=pattern,
        text="Some text flag{hello_world} more text",
    )

    assert result["matched"] is True

    assert result["matches"][0]["text"] == (
        "flag{hello_world}"
    )


# ==========================================================
# CTF FLAG PRESET
# ==========================================================

def test_ctf_flag_preset():
    """
    Verify the CTF flag preset.
    """

    presets = get_regex_presets()

    result = run_regex_test(
        pattern=presets["ctf_flag"]["pattern"],
        text="CTF{test_flag}",
    )

    assert result["matched"] is True


# ==========================================================
# HTB PRESET
# ==========================================================

def test_htb_flag_preset():
    """
    Verify Hack The Box style flag detection.
    """

    presets = get_regex_presets()

    result = run_regex_test(
        pattern=presets["htb_flag"]["pattern"],
        text="HTB{root_access}",
    )

    assert result["matched"] is True


# ==========================================================
# THM PRESET
# ==========================================================

def test_thm_flag_preset():
    """
    Verify TryHackMe style flag detection.
    """

    presets = get_regex_presets()

    result = run_regex_test(
        pattern=presets["thm_flag"]["pattern"],
        text="THM{linux_basics}",
    )

    assert result["matched"] is True


# ==========================================================
# IPv4 PRESET
# ==========================================================

def test_ipv4_preset():
    """
    Verify IPv4 address detection.
    """

    presets = get_regex_presets()

    result = run_regex_test(
        pattern=presets["ipv4"]["pattern"],
        text="Server: 192.168.1.10",
    )

    assert result["matched"] is True

    assert result["matches"][0]["text"] == (
        "192.168.1.10"
    )


# ==========================================================
# EMAIL PRESET
# ==========================================================

def test_email_preset():
    """
    Verify email address detection.
    """

    presets = get_regex_presets()

    result = run_regex_test(
        pattern=presets["email"]["pattern"],
        text="Contact admin@example.com",
    )

    assert result["matched"] is True

    assert result["matches"][0]["text"] == (
        "admin@example.com"
    )


# ==========================================================
# MD5 PRESET
# ==========================================================

def test_md5_preset():
    """
    Verify MD5 hash detection.
    """

    presets = get_regex_presets()

    md5 = "5d41402abc4b2a76b9719d911017c592"

    result = run_regex_test(
        pattern=presets["md5"]["pattern"],
        text=f"Hash: {md5}",
    )

    assert result["matched"] is True

    assert result["matches"][0]["text"] == md5


# ==========================================================
# SHA-1 PRESET
# ==========================================================

def test_sha1_preset():
    """
    Verify SHA-1 hash detection.
    """

    presets = get_regex_presets()

    sha1 = (
        "2aae6c35c94fcfb415dbe95f408b9ce91ee846ed"
    )

    result = run_regex_test(
        pattern=presets["sha1"]["pattern"],
        text=f"Hash: {sha1}",
    )

    assert result["matched"] is True


# ==========================================================
# SHA-256 PRESET
# ==========================================================

def test_sha256_preset():
    """
    Verify SHA-256 hash detection.
    """

    presets = get_regex_presets()

    sha256 = (
        "2cf24dba5fb0a30e26e83b2ac5b9e29e"
        "1b161e5c1fa7425e73043362938b9824"
    )

    result = run_regex_test(
        pattern=presets["sha256"]["pattern"],
        text=f"Hash: {sha256}",
    )

    assert result["matched"] is True


# ==========================================================
# INVALID REGEX
# ==========================================================

def test_invalid_regex():
    """
    Invalid regex syntax should raise ValueError.
    """

    with pytest.raises(ValueError):

        run_regex_test(
            pattern="[invalid",
            text="hello",
        )


# ==========================================================
# EMPTY REGEX
# ==========================================================

def test_empty_regex():
    """
    An empty regex pattern should be rejected.
    """

    with pytest.raises(ValueError):

        validate_pattern("")


# ==========================================================
# NON-STRING PATTERN
# ==========================================================

def test_non_string_pattern():
    """
    Regex patterns must be strings.
    """

    with pytest.raises(ValueError):

        validate_pattern(123)


# ==========================================================
# LARGE INPUT PROTECTION
# ==========================================================

def test_large_input_rejected():
    """
    Extremely large input should be rejected by the service.
    """

    with pytest.raises(ValueError):

        run_regex_test(
            pattern=r"hello",
            text="A" * 1_000_001,
        )


# ==========================================================
# FIRST MATCH ONLY
# ==========================================================

def test_first_match_only():
    """
    Verify that find_all=False returns only the first match.
    """

    result = run_regex_test(
        pattern=r"flag",
        text="flag one flag two flag three",
        find_all=False,
    )

    assert result["match_count"] == 1

    assert result["matches"][0]["text"] == "flag"