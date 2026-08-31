"""
=============================================================
CLASSICAL CIPHER SERVICE
=============================================================

This module contains deterministic implementations of
classical cryptographic ciphers used by the CTF toolkit.

Currently implemented:

    1. Caesar Cipher

More ciphers will be added later:

    2. Vigenère Cipher
    3. Atbash Cipher
    4. Substitution Cipher

IMPORTANT:

This is the SERVICE layer.

The service layer contains the actual cipher algorithms.

It does NOT handle:

    - HTTP requests
    - FastAPI routes
    - React/frontend code
    - Database operations

The architecture is:

    Frontend
        ↓
    FastAPI Route
        ↓
    Cipher Service
        ↓
    Result
"""


# ==========================================================
# CAESAR CIPHER
# ==========================================================

def caesar_cipher(text: str, shift: int) -> str:
    """
    Apply a Caesar cipher shift to the supplied text.

    A Caesar cipher moves every alphabetic character by a
    fixed number of positions in the alphabet.

    Example:

        shift = 3

        A → D
        B → E
        C → F

    Therefore:

        HELLO
          ↓
        KHOOR

    The same function can be used for both encryption and
    decryption.

    Encryption:

        caesar_cipher("HELLO", 3)
        → "KHOOR"

    Decryption:

        caesar_cipher("KHOOR", -3)
        → "HELLO"

    Non-alphabetic characters are preserved.

        "Hello 123!"
            ↓ shift 3
        "Khoor 123!"
    """

    # This list will store the transformed characters.
    result = []

    # Process every character independently.
    for character in text:

        # --------------------------------------------------
        # LOWERCASE LETTER
        # --------------------------------------------------

        if "a" <= character <= "z":

            # Convert the letter into a number from 0–25.
            #
            # Example:
            #
            # a → 0
            # b → 1
            # c → 2
            #
            position = ord(character) - ord("a")

            # Apply the shift.
            #
            # % 26 makes the alphabet wrap around.
            #
            # For example:
            #
            # z + 1 → a
            #
            new_position = (
                position + shift
            ) % 26

            # Convert the number back into a lowercase letter.
            new_character = chr(
                new_position + ord("a")
            )

            result.append(new_character)

        # --------------------------------------------------
        # UPPERCASE LETTER
        # --------------------------------------------------

        elif "A" <= character <= "Z":

            # Convert uppercase letter to a 0–25 position.
            position = ord(character) - ord("A")

            # Apply the Caesar shift.
            new_position = (
                position + shift
            ) % 26

            # Convert the resulting position back to a letter.
            new_character = chr(
                new_position + ord("A")
            )

            result.append(new_character)

        # --------------------------------------------------
        # EVERYTHING ELSE
        # --------------------------------------------------

        else:

            # Numbers, spaces, punctuation, symbols, etc.
            # are not modified.
            result.append(character)

    # Join the transformed characters into one string.
    return "".join(result)


# ==========================================================
# CAESAR BRUTE FORCE
# ==========================================================

def caesar_brute_force(text: str) -> list[dict]:
    """
    Try every possible Caesar shift.

    There are only 26 possible shifts in the English alphabet,
    so Caesar is very easy to brute-force.

    Example:

        Input:
            KHOOR

        The function returns all possible shifts:

            Shift 0  → KHOOR
            Shift 1  → LIPPS
            Shift 2  → MJQQT
            ...
            Shift 23 → HELLO
            ...

    Why is this useful in a CTF?

    If a challenge gives you something like:

        "KHOOR ZRUOG"

    but doesn't tell you the Caesar shift, you can try all
    26 possibilities and inspect the results.

    The function returns a list of dictionaries so the
    frontend can clearly display both the shift and result.
    """

    # Create an empty list to store every possible result.
    results = []

    # There are 26 possible shifts:
    #
    # 0 through 25
    #
    for shift in range(26):

        # Apply the current shift.
        decoded_text = caesar_cipher(
            text,
            shift
        )

        # Store both the shift and resulting text.
        results.append(
            {
                "shift": shift,
                "text": decoded_text
            }
        )

    return results

# ==========================================================
# VIGENÈRE CIPHER
# ==========================================================

def vigenere_cipher(text: str, key: str, decrypt: bool = False) -> str:
    """
    Apply the Vigenère cipher to the supplied text.

    ----------------------------------------------------------
    HOW VIGENÈRE WORKS
    ----------------------------------------------------------

    Unlike Caesar, which uses one fixed shift, Vigenère uses
    a keyword.

    Example:

        Text:
            HELLO

        Key:
            KEYKE

    Each letter of the key represents a different shift.

    Alphabet positions are:

        A = 0
        B = 1
        C = 2
        ...
        Z = 25

    ----------------------------------------------------------
    ENCRYPTION
    ----------------------------------------------------------

    Encryption adds the key's shift:

        plaintext + key = ciphertext

    ----------------------------------------------------------
    DECRYPTION
    ----------------------------------------------------------

    Decryption subtracts the key's shift:

        ciphertext - key = plaintext

    ----------------------------------------------------------
    PARAMETERS
    ----------------------------------------------------------

    text:
        The plaintext or ciphertext.

    key:
        The Vigenère keyword.

    decrypt:
        False → encrypt
        True  → decrypt

    ----------------------------------------------------------
    EXAMPLE
    ----------------------------------------------------------

        vigenere_cipher("HELLO", "KEY")

    returns the encrypted text.

        vigenere_cipher("RIJVS", "KEY", decrypt=True)

    returns:

        HELLO

    ----------------------------------------------------------
    IMPORTANT
    ----------------------------------------------------------

    Spaces, numbers and punctuation are preserved.

    Example:

        "HELLO 123!"

    will keep:

        " 123!"

    unchanged.

    Only alphabetic characters consume characters from
    the Vigenère key.
    """

    # ------------------------------------------------------
    # VALIDATE THE KEY
    # ------------------------------------------------------

    # A Vigenère cipher requires a key.
    #
    # An empty key would make it impossible to calculate
    # the required shifts.
    if not key or not key.strip():
        raise ValueError(
            "Vigenère key cannot be empty."
        )

    # ------------------------------------------------------
    # NORMALIZE THE KEY
    # ------------------------------------------------------

    # Convert the key to uppercase so that:
    #
    #     key = "lemon"
    #
    # behaves the same as:
    #
    #     key = "LEMON"
    #
    # We only keep alphabetic characters.
    clean_key = "".join(
        character.upper()
        for character in key
        if character.isalpha()
    )

    # If the user supplied something such as:
    #
    #     "123!@#"
    #
    # there would be no usable alphabetic key.
    if not clean_key:
        raise ValueError(
            "Vigenère key must contain alphabetic characters."
        )

    # This list stores the final transformed characters.
    result = []

    # key_index tells us which key character should be used.
    #
    # IMPORTANT:
    #
    # We increment this only when processing an alphabetic
    # character in the input.
    #
    # Therefore spaces and punctuation do NOT consume a key
    # character.
    key_index = 0

    # ------------------------------------------------------
    # PROCESS EVERY CHARACTER
    # ------------------------------------------------------

    for character in text:

        # --------------------------------------------------
        # LOWERCASE LETTER
        # --------------------------------------------------

        if "a" <= character <= "z":

            # Get the corresponding key character.
            key_character = clean_key[
                key_index % len(clean_key)
            ]

            # Convert plaintext/ciphertext letter to 0–25.
            text_position = ord(character) - ord("a")

            # Convert key character to its 0–25 shift.
            key_shift = (
                ord(key_character) - ord("A")
            )

            # Encryption adds the shift.
            #
            # Decryption subtracts it.
            if decrypt:
                new_position = (
                    text_position - key_shift
                ) % 26
            else:
                new_position = (
                    text_position + key_shift
                ) % 26

            # Convert the calculated position back into a
            # lowercase letter.
            new_character = chr(
                new_position + ord("a")
            )

            result.append(new_character)

            # Move to the next key character.
            key_index += 1

        # --------------------------------------------------
        # UPPERCASE LETTER
        # --------------------------------------------------

        elif "A" <= character <= "Z":

            # Get the corresponding key character.
            key_character = clean_key[
                key_index % len(clean_key)
            ]

            # Convert text character to 0–25.
            text_position = ord(character) - ord("A")

            # Convert key character to its shift.
            key_shift = (
                ord(key_character) - ord("A")
            )

            # Apply encryption or decryption.
            if decrypt:
                new_position = (
                    text_position - key_shift
                ) % 26
            else:
                new_position = (
                    text_position + key_shift
                ) % 26
            # Convert position back to uppercase.
            new_character = chr(
                new_position + ord("A")
            )

            result.append(new_character)

            # Move to the next key character.
            key_index += 1

        # --------------------------------------------------
        # NON-ALPHABETIC CHARACTER
        # --------------------------------------------------

        else:

            # Preserve spaces, numbers, punctuation and
            # symbols exactly as they were.
            result.append(character)

    # Convert the list of characters into one final string.
    return "".join(result)

# ==========================================================
# ATBASH CIPHER
# ==========================================================

def atbash_cipher(text: str) -> str:
    """
    Apply the Atbash substitution cipher.

    ----------------------------------------------------------
    HOW ATBASH WORKS
    ----------------------------------------------------------

    Atbash reverses the alphabet.

    Normal alphabet:

        A B C D E ... X Y Z

    Atbash alphabet:

        Z Y X W V ... C B A

    Therefore:

        A → Z
        B → Y
        C → X
        ...
        X → C
        Y → B
        Z → A

    ----------------------------------------------------------
    ENCRYPTION AND DECRYPTION
    ----------------------------------------------------------

    Atbash is special because the same operation performs
    both encryption and decryption.

    Example:

        HELLO
          ↓
        SVOOL

    Applying Atbash again:

        SVOOL
          ↓
        HELLO

    ----------------------------------------------------------
    CASE HANDLING
    ----------------------------------------------------------

    Uppercase letters remain uppercase.

        A → Z

    Lowercase letters remain lowercase.

        a → z

    ----------------------------------------------------------
    NON-LETTERS
    ----------------------------------------------------------

    Numbers, spaces, punctuation and symbols are preserved.

        "Hello 123!"

    becomes:

        "Svool 123!"
    """

    # This list stores each transformed character.
    result = []

    # Process every character in the input.
    for character in text:

        # --------------------------------------------------
        # LOWERCASE LETTER
        # --------------------------------------------------

        if "a" <= character <= "z":

            # Convert the letter into a position from 0–25.
            #
            # Example:
            #
            # a → 0
            # b → 1
            # z → 25
            position = ord(character) - ord("a")

            # Reverse the alphabet.
            #
            # Example:
            #
            # a (0) → z (25)
            # b (1) → y (24)
            #
            # The formula is:
            #
            # 25 - position
            new_position = 25 - position

            # Convert the position back to a lowercase
            # character.
            new_character = chr(
                new_position + ord("a")
            )

            result.append(new_character)

        # --------------------------------------------------
        # UPPERCASE LETTER
        # --------------------------------------------------

        elif "A" <= character <= "Z":

            # Convert uppercase letter into position 0–25.
            position = ord(character) - ord("A")

            # Reverse the alphabet.
            new_position = 25 - position

            # Convert back into an uppercase character.
            new_character = chr(
                new_position + ord("A")
            )

            result.append(new_character)

        # --------------------------------------------------
        # NON-ALPHABETIC CHARACTER
        # --------------------------------------------------

        else:

            # Keep numbers, spaces, punctuation and symbols
            # unchanged.
            result.append(character)

    # Convert the list of characters into one final string.
    return "".join(result)


# ==========================================================
# SUBSTITUTION CIPHER
# ==========================================================

def substitution_cipher(
    text: str,
    alphabet: str,
    decrypt: bool = False
) -> str:
    """
    Apply a monoalphabetic substitution cipher.

    ----------------------------------------------------------
    HOW IT WORKS
    ----------------------------------------------------------

    A substitution cipher replaces every alphabet letter
    with another letter according to a supplied alphabet.

    The normal alphabet is:

        ABCDEFGHIJKLMNOPQRSTUVWXYZ

    The user supplies a replacement alphabet such as:

        QWERTYUIOPASDFGHJKLZXCVBNM

    This means:

        A → Q
        B → W
        C → E
        D → R
        ...

    ----------------------------------------------------------
    ENCRYPTION
    ----------------------------------------------------------

    Normal alphabet:

        ABCDEFG...

    Substitution alphabet:

        QWERTY...

    During encryption, a character's position in the normal
    alphabet is used to find the corresponding character in
    the substitution alphabet.

    ----------------------------------------------------------
    DECRYPTION
    ----------------------------------------------------------

    Decryption reverses the mapping.

    For example, if:

        A → Q

    then:

        Q → A

    ----------------------------------------------------------
    PARAMETERS
    ----------------------------------------------------------

    text:
        Text to encrypt or decrypt.

    alphabet:
        Exactly 26 unique alphabetic characters.

    decrypt:
        False → encryption
        True  → decryption

    ----------------------------------------------------------
    NON-LETTERS
    ----------------------------------------------------------

    Spaces, numbers and punctuation are preserved.

        "Hello 123!"

    will keep:

        " 123!"

    unchanged.
    """

    # ------------------------------------------------------
    # VALIDATE THE SUBSTITUTION ALPHABET
    # ------------------------------------------------------

    # Remove surrounding whitespace.
    clean_alphabet = alphabet.strip()

    # A standard English substitution cipher requires
    # exactly 26 letters.
    if len(clean_alphabet) != 26:
        raise ValueError(
            "Substitution alphabet must contain exactly 26 characters."
        )

    # The substitution alphabet must contain letters only.
    if not clean_alphabet.isalpha():
        raise ValueError(
            "Substitution alphabet must contain letters only."
        )

    # Convert the alphabet to uppercase.
    clean_alphabet = clean_alphabet.upper()

    # Every letter must occur exactly once.
    #
    # For example:
    #
    # ABCDEFGHIJKLMNOPQRSTUVWXYZ
    #
    # is valid.
    #
    # AAAAAAAAAAAAAAAAAAAAAAAAAA
    #
    # is invalid.
    if len(set(clean_alphabet)) != 26:
        raise ValueError(
            "Substitution alphabet must contain 26 unique letters."
        )

    # ------------------------------------------------------
    # STANDARD ALPHABET
    # ------------------------------------------------------

    # This is the alphabet whose characters are being
    # substituted.
    standard_alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

    # ------------------------------------------------------
    # CREATE THE DECRYPTION MAPPING
    # ------------------------------------------------------

    # For encryption:
    #
    # standard → substitution
    #
    # For decryption:
    #
    # substitution → standard
    #
    # Creating the reverse mapping makes decryption simple.
    if decrypt:

        translation_table = str.maketrans(
            clean_alphabet,
            standard_alphabet
        )

    else:

        translation_table = str.maketrans(
            standard_alphabet,
            clean_alphabet
        )

    # ------------------------------------------------------
    # APPLY THE SUBSTITUTION
    # ------------------------------------------------------

    # Python's translate() efficiently applies the mapping
    # to the entire string.
    #
    # Characters not present in the mapping, such as:
    #
    #     spaces
    #     numbers
    #     punctuation
    #
    # are automatically preserved.
    result = text.translate(
        translation_table
    )

    # ------------------------------------------------------
    # PRESERVE LOWERCASE CHARACTERS
    # ------------------------------------------------------

    # The mapping above is uppercase, so we need to handle
    # lowercase input separately.
    #
    # Create a lowercase version of the mapping.
    lowercase_alphabet = clean_alphabet.lower()

    if decrypt:

        lowercase_translation_table = str.maketrans(
            lowercase_alphabet,
            "abcdefghijklmnopqrstuvwxyz"
        )

    else:

        lowercase_translation_table = str.maketrans(
            "abcdefghijklmnopqrstuvwxyz",
            lowercase_alphabet
        )

    # Apply the lowercase mapping.
    result = result.translate(
        lowercase_translation_table
    )

    # Return the final transformed text.
    return result