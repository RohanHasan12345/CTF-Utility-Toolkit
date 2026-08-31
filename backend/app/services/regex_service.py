# ==========================================================
# CTF UTILITY TOOLKIT - REGEX SERVICE
# ==========================================================
#
# This file contains the deterministic logic for our
# Regular Expression (Regex) testing tool.
#
# ----------------------------------------------------------
# WHAT IS REGEX?
# ----------------------------------------------------------
#
# Regex means "Regular Expression".
#
# It is a special pattern used to search, validate, or
# extract text.
#
# Example:
#
#     flag\{.*\}
#
# can be used to look for text that starts with:
#
#     flag{
#
# and ends with:
#
#     }
#
# ----------------------------------------------------------
# WHY IS REGEX USEFUL IN CTFs?
# ----------------------------------------------------------
#
# CTF challenges frequently contain:
#
#     - Flags
#     - IP addresses
#     - URLs
#     - Email addresses
#     - File names
#     - Hashes
#     - Interesting strings
#
# Regex lets a player quickly search large pieces of text
# for these patterns.
#
# ----------------------------------------------------------
# ARCHITECTURE
# ----------------------------------------------------------
#
# The frontend will eventually send:
#
#     pattern + test text
#
# to the API.
#
# The API route calls this service.
#
# This service performs the actual regex operation.
#
# No LLM or internet connection is required.
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

# Python's built-in "re" module provides regular expression
# functionality.
import re

# Type hints make the code easier to understand and maintain.
from typing import Any, Dict


# ==========================================================
# COMMON CTF REGEX PRESETS
# ==========================================================
#
# These are ready-made patterns that a CTF player can use
# instead of writing a regex manually.
#
# The patterns are deliberately simple and practical.
# ==========================================================

REGEX_PRESETS = {

    # ------------------------------------------------------
    # GENERIC FLAG
    # ------------------------------------------------------
    #
    # Matches examples such as:
    #
    #     flag{hello}
    #     flag{this_is_a_test}
    #
    "generic_flag": {
        "name": "Generic Flag",
        "pattern": r"flag\{[^}]+\}",
        "description": (
            "Matches flags using the common flag{...} format."
        ),
    },


    # ------------------------------------------------------
    # CTF FLAG
    # ------------------------------------------------------
    #
    # Matches:
    #
    #     CTF{something}
    #
    "ctf_flag": {
        "name": "CTF Flag",
        "pattern": r"CTF\{[^}]+\}",
        "description": (
            "Matches the common CTF{...} flag format."
        ),
    },


    # ------------------------------------------------------
    # HTB FLAG
    # ------------------------------------------------------
    #
    # Hack The Box commonly uses:
    #
    #     HTB{...}
    #
    "htb_flag": {
        "name": "Hack The Box",
        "pattern": r"HTB\{[^}]+\}",
        "description": (
            "Matches Hack The Box style flags."
        ),
    },


    # ------------------------------------------------------
    # TRYHACKME FLAG
    # ------------------------------------------------------
    #
    # TryHackMe commonly uses:
    #
    #     THM{...}
    #
    "thm_flag": {
        "name": "TryHackMe",
        "pattern": r"THM\{[^}]+\}",
        "description": (
            "Matches TryHackMe style flags."
        ),
    },


    # ------------------------------------------------------
    # IP ADDRESS
    # ------------------------------------------------------
    #
    # This pattern looks for IPv4-like addresses.
    #
    # NOTE:
    #
    # This is a practical search pattern rather than a full
    # mathematical validation of every IPv4 restriction.
    #
    "ipv4": {
        "name": "IPv4 Address",
        "pattern": (
            r"\b(?:"
            r"(?:25[0-5]|2[0-4]\d|"
            r"1\d\d|[1-9]?\d)"
            r"\.){3}"
            r"(?:25[0-5]|2[0-4]\d|"
            r"1\d\d|[1-9]?\d)"
            r"\b"
        ),
        "description": (
            "Finds IPv4 addresses such as 192.168.1.10."
        ),
    },


    # ------------------------------------------------------
    # EMAIL ADDRESS
    # ------------------------------------------------------
    #
    # Useful when searching challenge output for email
    # addresses.
    #
    "email": {
        "name": "Email Address",
        "pattern": (
            r"\b[A-Za-z0-9._%+-]+@"
            r"[A-Za-z0-9.-]+\."
            r"[A-Za-z]{2,}\b"
        ),
        "description": (
            "Finds common email address formats."
        ),
    },


    # ------------------------------------------------------
    # URL
    # ------------------------------------------------------
    #
    # Finds HTTP and HTTPS URLs.
    #
    "url": {
        "name": "HTTP/HTTPS URL",
        "pattern": (
            r"https?://[^\s]+"
        ),
        "description": (
            "Finds HTTP and HTTPS URLs."
        ),
    },


    # ------------------------------------------------------
    # HEX STRING
    # ------------------------------------------------------
    #
    # Finds hexadecimal strings with an even number of
    # hexadecimal characters.
    #
    # Examples:
    #
    #     48656c6c6f
    #     deadbeef
    #
    "hex": {
        "name": "Hexadecimal String",
        "pattern": r"\b(?:[0-9A-Fa-f]{2})+\b",
        "description": (
            "Finds hexadecimal byte strings."
        ),
    },


    # ------------------------------------------------------
    # MD5 HASH
    # ------------------------------------------------------
    #
    # MD5 is represented as 32 hexadecimal characters.
    #
    "md5": {
        "name": "MD5 Hash",
        "pattern": r"\b[a-fA-F0-9]{32}\b",
        "description": (
            "Finds 32-character hexadecimal MD5 hashes."
        ),
    },


    # ------------------------------------------------------
    # SHA-1 HASH
    # ------------------------------------------------------
    #
    # SHA-1 is represented as 40 hexadecimal characters.
    #
    "sha1": {
        "name": "SHA-1 Hash",
        "pattern": r"\b[a-fA-F0-9]{40}\b",
        "description": (
            "Finds 40-character hexadecimal SHA-1 hashes."
        ),
    },


    # ------------------------------------------------------
    # SHA-256 HASH
    # ------------------------------------------------------
    #
    # SHA-256 is represented as 64 hexadecimal characters.
    #
    "sha256": {
        "name": "SHA-256 Hash",
        "pattern": r"\b[a-fA-F0-9]{64}\b",
        "description": (
            "Finds 64-character hexadecimal SHA-256 hashes."
        ),
    },
}


# ==========================================================
# GET REGEX PRESETS
# ==========================================================

def get_regex_presets() -> Dict[str, Dict[str, str]]:
    """
    Return all available regex presets.

    We return a copy so that callers cannot accidentally
    modify the global REGEX_PRESETS dictionary.
    """

    return {
        key: value.copy()
        for key, value in REGEX_PRESETS.items()
    }


# ==========================================================
# VALIDATE REGEX PATTERN
# ==========================================================

def validate_pattern(
    pattern: str
) -> str:
    """
    Validate a user-supplied regular expression.

    Parameters:
        pattern:
            Regex pattern supplied by the user.

    Returns:
        The cleaned pattern.

    Raises:
        ValueError:
            If the pattern is empty or invalid.
    """

    # ------------------------------------------------------
    # TYPE VALIDATION
    # ------------------------------------------------------

    if not isinstance(pattern, str):

        raise ValueError(
            "Regex pattern must be a string."
        )


    # ------------------------------------------------------
    # REMOVE ACCIDENTAL OUTER WHITESPACE
    # ------------------------------------------------------

    pattern = pattern.strip()


    # ------------------------------------------------------
    # EMPTY PATTERN CHECK
    # ------------------------------------------------------

    if not pattern:

        raise ValueError(
            "Regex pattern cannot be empty."
        )


    # ------------------------------------------------------
    # COMPILE REGEX
    # ------------------------------------------------------
    #
    # Compiling the pattern lets us detect malformed regex
    # syntax before attempting a search.

    try:

        re.compile(pattern)

    except re.error as error:

        raise ValueError(
            f"Invalid regular expression: {error}"
        ) from error


    return pattern


# ==========================================================
# TEST REGEX
# ==========================================================

def run_regex_test(
    pattern: str,
    text: str,
    find_all: bool = True,
) -> Dict[str, Any]:
    """
    Test a regular expression against supplied text.

    Parameters:
        pattern:
            Regex pattern to test.

        text:
            Text against which the pattern will be tested.

        find_all:
            If True, return all matches.
            If False, return only the first match.

    Returns:
        Dictionary containing:

            - pattern
            - matched
            - match_count
            - matches
    """

    # ------------------------------------------------------
    # VALIDATE PATTERN
    # ------------------------------------------------------

    pattern = validate_pattern(
        pattern
    )


    # ------------------------------------------------------
    # VALIDATE TEXT
    # ------------------------------------------------------

    if not isinstance(text, str):

        raise ValueError(
            "Test text must be a string."
        )


    # ------------------------------------------------------
    # LIMIT INPUT SIZE
    # ------------------------------------------------------
    #
    # Regex operations can become expensive with very large
    # input.
    #
    # The API will also enforce a size limit, but keeping
    # validation inside the service provides defense in depth.

    if len(text) > 1_000_000:

        raise ValueError(
            "Test text is too large. Maximum size is 1,000,000 characters."
        )


    # ------------------------------------------------------
    # COMPILE THE REGEX
    # ------------------------------------------------------

    compiled_pattern = re.compile(
        pattern
    )


    # ------------------------------------------------------
    # FIND MATCHES
    # ------------------------------------------------------

    if find_all:

        # finditer gives us Match objects containing useful
        # information such as the matched text and position.
        match_objects = compiled_pattern.finditer(
            text
        )

    else:

        # search() finds only the first occurrence.
        first_match = compiled_pattern.search(
            text
        )

        match_objects = (
            [first_match]
            if first_match
            else []
        )


    # ------------------------------------------------------
    # BUILD MATCH RESULTS
    # ------------------------------------------------------

    matches = []

    for match in match_objects:

        # Store the actual matched text.
        matches.append(
            {
                "text": match.group(0),

                # Start position of the match.
                "start": match.start(),

                # End position of the match.
                "end": match.end(),
            }
        )


    # ------------------------------------------------------
    # RETURN RESULT
    # ------------------------------------------------------

    return {
        "pattern": pattern,

        # True if at least one match exists.
        "matched": len(matches) > 0,

        # Number of matches found.
        "match_count": len(matches),

        # Detailed match information.
        "matches": matches,
    }