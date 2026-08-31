# ==========================================================
# HASH SERVICE
# ==========================================================
#
# This file contains the deterministic hash-related logic
# used by our CTF Utility Toolkit.
#
# IMPORTANT ARCHITECTURE RULE:
#
# The API route should handle HTTP requests and validation.
# This service file should contain the actual hash logic.
#
# Therefore:
#
#     hashes.py
#          ↓
#     hash_service.py
#
# This separation keeps the project organized and makes the
# hash functions easy to test independently.
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

# hashlib is Python's built-in library for common cryptographic
# hash algorithms such as:
#
#     MD5
#     SHA-1
#     SHA-224
#     SHA-256
#     SHA-384
#     SHA-512
#
# We will use it later for the local wordlist cracking feature.
import hashlib

# re is Python's regular-expression library.
#
# We use it to determine whether a hash consists entirely
# of hexadecimal characters.
import re


# ==========================================================
# SUPPORTED HASH TYPES
# ==========================================================

# This dictionary describes common hash algorithms that we
# want our toolkit to recognize.
#
# "length" represents the number of hexadecimal characters
# normally produced by the algorithm.
#
# For example:
#
#     MD5
#     ↓
#     128 bits
#     ↓
#     16 bytes
#     ↓
#     32 hexadecimal characters
#
# We will use this information when identifying hashes.
HASH_FORMATS = {
    "MD5": {
        "length": 32,
        "description": "128-bit MD5 hash",
    },

    "SHA-1": {
        "length": 40,
        "description": "160-bit SHA-1 hash",
    },

    "SHA-224": {
        "length": 56,
        "description": "224-bit SHA-224 hash",
    },

    "SHA-256": {
        "length": 64,
        "description": "256-bit SHA-256 hash",
    },

    "SHA-384": {
        "length": 96,
        "description": "384-bit SHA-384 hash",
    },

    "SHA-512": {
        "length": 128,
        "description": "512-bit SHA-512 hash",
    },
}


# ==========================================================
# HELPER: CHECK HEXADECIMAL STRING
# ==========================================================

def is_hexadecimal(value: str) -> bool:
    """
    Determine whether a string contains only hexadecimal
    characters.

    ----------------------------------------------------------
    WHAT IS HEXADECIMAL?
    ----------------------------------------------------------

    Hexadecimal uses 16 possible characters:

        0 1 2 3 4 5 6 7 8 9 A B C D E F

    A normal hexadecimal hash therefore looks like:

        5d41402abc4b2a76b9719d911017c592

    ----------------------------------------------------------
    RETURN VALUE
    ----------------------------------------------------------

    True:
        The entire string contains hexadecimal characters.

    False:
        At least one character is not hexadecimal.
    """

    # A hexadecimal value can contain:
    #
    #     0-9
    #     a-f
    #     A-F
    #
    # The regular expression below checks the entire string.
    return bool(
        re.fullmatch(
            r"[0-9a-fA-F]+",
            value
        )
    )


# ==========================================================
# HASH IDENTIFICATION
# ==========================================================

def identify_hash(hash_value: str) -> dict:
    """
    Analyze a hash string and return possible hash algorithms.

    ----------------------------------------------------------
    IMPORTANT LIMITATION
    ----------------------------------------------------------

    Hash identification based only on the visible hash string
    is NOT guaranteed.

    For example:

        32 hexadecimal characters

    strongly resembles MD5, but another algorithm or custom
    system could potentially produce the same representation.

    Therefore this function reports:

        "possible algorithms"

    rather than claiming:

        "this is definitely MD5".

    ----------------------------------------------------------
    INPUT
    ----------------------------------------------------------

    Example:

        5d41402abc4b2a76b9719d911017c592

    ----------------------------------------------------------
    OUTPUT
    ----------------------------------------------------------

    Example:

        {
            "input": "...",
            "length": 32,
            "is_hexadecimal": True,
            "matches": [
                {
                    "algorithm": "MD5",
                    "description": "128-bit MD5 hash"
                }
            ]
        }
    """

    # ------------------------------------------------------
    # VALIDATE INPUT
    # ------------------------------------------------------

    # Remove accidental whitespace around the supplied hash.
    clean_hash = hash_value.strip()

    # An empty value cannot be identified.
    if not clean_hash:
        raise ValueError(
            "Hash value cannot be empty."
        )

    # ------------------------------------------------------
    # CHECK HEX FORMAT
    # ------------------------------------------------------

    # Most common CTF hash strings are represented using
    # hexadecimal characters.
    hexadecimal = is_hexadecimal(
        clean_hash
    )

    # ------------------------------------------------------
    # FIND POSSIBLE ALGORITHMS
    # ------------------------------------------------------

    matches = []

    # Check every supported hash format.
    for algorithm, information in HASH_FORMATS.items():

        # A candidate must have the expected hexadecimal
        # length.
        correct_length = (
            len(clean_hash)
            == information["length"]
        )

        # We only identify these standard hexadecimal formats
        # when the input actually contains hexadecimal
        # characters.
        if correct_length and hexadecimal:

            matches.append({
                "algorithm": algorithm,
                "description": information["description"],
            })

    # ------------------------------------------------------
    # RETURN IDENTIFICATION RESULT
    # ------------------------------------------------------

    return {
        "input": clean_hash,
        "length": len(clean_hash),
        "is_hexadecimal": hexadecimal,
        "matches": matches,
    }


# ==========================================================
# SUPPORTED CRACKING ALGORITHMS
# ==========================================================
#
# These are the hash algorithms that our local wordlist
# cracker supports.
#
# The keys are the names that the API/frontend will use.
#
# The values are the names expected by Python's hashlib
# library.
# ==========================================================

SUPPORTED_CRACKING_ALGORITHMS = {
    "MD5": "md5",
    "SHA-1": "sha1",
    "SHA-224": "sha224",
    "SHA-256": "sha256",
    "SHA-384": "sha384",
    "SHA-512": "sha512",
}


# ==========================================================
# LOCAL WORDLIST HASH CRACKER
# ==========================================================

def crack_hash(
    target_hash: str,
    algorithm: str,
    wordlist: list[str],
    max_attempts: int = 100_000,
) -> dict:
    """
    Attempt to find the plaintext corresponding to a hash
    using a local wordlist.

    ----------------------------------------------------------
    HOW THIS WORKS
    ----------------------------------------------------------

    Suppose the target is:

        5d41402abc4b2a76b9719d911017c592

    and the wordlist contains:

        admin
        password
        hello
        test

    If the selected algorithm is MD5, the function performs:

        MD5("admin")
             ↓
        compare with target

        MD5("password")
             ↓
        compare with target

        MD5("hello")
             ↓
        MATCH!

    The function then stops immediately.

    ----------------------------------------------------------
    IMPORTANT
    ----------------------------------------------------------

    This is NOT an online cracking service.

    Everything happens locally inside Python.

    No:
        - external API
        - rainbow-table website
        - cloud cracking service
        - OpenRouter request

    is used by this function.

    ----------------------------------------------------------
    PARAMETERS
    ----------------------------------------------------------

    target_hash:
        The hash we are trying to match.

    algorithm:
        Hash algorithm such as:

            MD5
            SHA-1
            SHA-256

    wordlist:
        A list of candidate plaintext values.

    max_attempts:
        Maximum number of candidates that may be tested.

        This prevents accidentally processing an enormous
        wordlist without a limit.

    ----------------------------------------------------------
    RETURN VALUE
    ----------------------------------------------------------

    If found:

        {
            "found": True,
            "plaintext": "hello",
            "attempts": 3
        }

    If not found:

        {
            "found": False,
            "plaintext": None,
            "attempts": 4
        }
    """

    # ------------------------------------------------------
    # VALIDATE TARGET HASH
    # ------------------------------------------------------

    # Remove accidental spaces/newlines caused by copying
    # the hash from another application.
    clean_target = target_hash.strip().lower()

    # A hash cannot be empty.
    if not clean_target:
        raise ValueError(
            "Target hash cannot be empty."
        )

    # ------------------------------------------------------
    # VALIDATE ALGORITHM
    # ------------------------------------------------------

    # Convert the supplied algorithm to uppercase so that:
    #
    #     md5
    #     Md5
    #     MD5
    #
    # are all treated consistently.
    clean_algorithm = algorithm.strip().upper()

    # Make sure the algorithm is one of the algorithms that
    # our application explicitly supports.
    if clean_algorithm not in SUPPORTED_CRACKING_ALGORITHMS:
        raise ValueError(
            f"Unsupported hash algorithm: {algorithm}"
        )

    # ------------------------------------------------------
    # VALIDATE MAXIMUM ATTEMPTS
    # ------------------------------------------------------

    # The maximum must be a positive number.
    if max_attempts <= 0:
        raise ValueError(
            "max_attempts must be greater than zero."
        )

    # ------------------------------------------------------
    # GET THE HASHLIB ALGORITHM NAME
    # ------------------------------------------------------

    # For example:
    #
    #     "MD5" → "md5"
    #     "SHA-256" → "sha256"
    #
    hashlib_algorithm = (
        SUPPORTED_CRACKING_ALGORITHMS[
            clean_algorithm
        ]
    )

    # ------------------------------------------------------
    # COUNT ATTEMPTS
    # ------------------------------------------------------

    attempts = 0

    # ------------------------------------------------------
    # TEST EVERY WORD IN THE WORDLIST
    # ------------------------------------------------------

    for candidate in wordlist:

        # Stop once our safety limit has been reached.
        if attempts >= max_attempts:
            break

        # Convert the candidate into a string and remove
        # surrounding whitespace/newlines.
        #
        # This is especially useful when candidates came from
        # a text file where every word normally ends with "\n".
        candidate = str(candidate).strip()

        # Count this candidate as an attempt.
        attempts += 1

        # --------------------------------------------------
        # CALCULATE THE CANDIDATE HASH
        # --------------------------------------------------
        #
        # encode("utf-8") converts the text into bytes because
        # cryptographic hash functions operate on bytes.
        #
        # Example:
        #
        #     "hello"
        #        ↓
        #     b"hello"
        #        ↓
        #     MD5
        #        ↓
        #     hexadecimal digest
        # --------------------------------------------------

        candidate_hash = hashlib.new(
            hashlib_algorithm,
            candidate.encode("utf-8")
        ).hexdigest()

        # --------------------------------------------------
        # COMPARE HASHES
        # --------------------------------------------------

        # Hash comparison is case-insensitive because the
        # hexadecimal representation may use uppercase or
        # lowercase A-F characters.
        if candidate_hash.lower() == clean_target:

            # We found the plaintext.
            return {
                "found": True,
                "plaintext": candidate,
                "attempts": attempts,
                "algorithm": clean_algorithm,
            }

    # ------------------------------------------------------
    # NO MATCH FOUND
    # ------------------------------------------------------

    # If the loop finishes without finding a match, return
    # a result indicating that the plaintext was not present
    # within the tested wordlist/attempt limit.
    return {
        "found": False,
        "plaintext": None,
        "attempts": attempts,
        "algorithm": clean_algorithm,
    }