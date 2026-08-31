# ==========================================================
# CTF UTILITY TOOLKIT - FILE ANALYSIS SERVICE
# ==========================================================
#
# This module contains deterministic file-analysis functions.
#
# The functions in this file do NOT use AI or external APIs.
#
# We will use this service for:
#
#     1. Magic byte / file signature detection
#     2. EXIF metadata extraction
#     3. Basic image steganography / LSB analysis
#
# The API route will call these functions later.
#
# Keeping the logic here instead of inside the API route
# follows our project architecture:
#
#     Frontend
#         ↓
#     API Route
#         ↓
#     File Service
#         ↓
#     Result
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

# io allows us to treat bytes in memory like a file.
#
# This is useful because uploaded files do not necessarily
# need to be saved permanently to disk.
import io

# hashlib is not required for basic detection, but we will
# keep the service focused and only import libraries that
# are actually used below.
#
# Pillow is our image-processing library.
from PIL import Image, ExifTags


# ==========================================================
# MAGIC BYTE DEFINITIONS
# ==========================================================
#
# A file signature is a sequence of bytes normally found
# near the beginning of a file.
#
# These signatures help us identify a file based on its
# actual contents rather than trusting its filename.
#
# Example:
#
#     PNG → 89 50 4E 47
#     JPEG → FF D8 FF
#
# This is useful in CTF forensics because a challenge may
# deliberately give a file a misleading extension.
# ==========================================================

FILE_SIGNATURES = [

    # ------------------------------------------------------
    # PNG
    # ------------------------------------------------------
    (
        b"\x89PNG\r\n\x1a\n",
        "PNG",
        "image/png"
    ),

    # ------------------------------------------------------
    # JPEG
    # ------------------------------------------------------
    (
        b"\xff\xd8\xff",
        "JPEG",
        "image/jpeg"
    ),

    # ------------------------------------------------------
    # GIF
    # ------------------------------------------------------
    (
        b"GIF87a",
        "GIF",
        "image/gif"
    ),

    (
        b"GIF89a",
        "GIF",
        "image/gif"
    ),

    # ------------------------------------------------------
    # PDF
    # ------------------------------------------------------
    (
        b"%PDF-",
        "PDF",
        "application/pdf"
    ),

    # ------------------------------------------------------
    # ZIP
    # ------------------------------------------------------
    (
        b"PK\x03\x04",
        "ZIP",
        "application/zip"
    ),

    # ------------------------------------------------------
    # GZIP
    # ------------------------------------------------------
    (
        b"\x1f\x8b",
        "GZIP",
        "application/gzip"
    ),

    # ------------------------------------------------------
    # Windows executable
    # ------------------------------------------------------
    (
        b"MZ",
        "Windows Executable",
        "application/x-dosexec"
    ),

    # ------------------------------------------------------
    # ELF executable
    # ------------------------------------------------------
    (
        b"\x7fELF",
        "ELF Executable",
        "application/x-elf"
    ),
]


# ==========================================================
# MAGIC BYTE DETECTION
# ==========================================================

def detect_file_type(data: bytes) -> dict:
    """
    Identify a file using its magic bytes.

    Parameters
    ----------
    data:
        Raw file contents represented as bytes.

    Returns
    -------
    dict
        Information about the detected file type.

    Example
    -------
    PNG input might return:

        {
            "detected": True,
            "file_type": "PNG",
            "mime_type": "image/png"
        }

    Why this matters
    ----------------
    We should not trust a filename such as:

        suspicious.jpg

    Instead, we inspect the actual bytes of the file.
    """

    # ------------------------------------------------------
    # Validate that we received actual byte data.
    # ------------------------------------------------------

    if not isinstance(data, bytes):
        raise ValueError("File data must be bytes.")

    # An empty file cannot have a recognizable signature.
    if not data:
        raise ValueError("File data cannot be empty.")

    # ------------------------------------------------------
    # Check every known signature.
    # ------------------------------------------------------

    for signature, file_type, mime_type in FILE_SIGNATURES:

        # startswith() checks whether the uploaded file begins
        # with the expected magic-byte sequence.
        if data.startswith(signature):

            return {
                "detected": True,
                "file_type": file_type,
                "mime_type": mime_type,
            }

    # ------------------------------------------------------
    # No known signature was found.
    # ------------------------------------------------------

    return {
        "detected": False,
        "file_type": "Unknown",
        "mime_type": "application/octet-stream",
    }


# ==========================================================
# EXIF METADATA EXTRACTION
# ==========================================================

def extract_exif_metadata(data: bytes) -> dict:
    """
    Extract EXIF metadata from an image.

    EXIF stands for Exchangeable Image File Format.

    Digital cameras and image-editing software can store
    additional information inside image files.

    Examples include:

        - Camera manufacturer
        - Camera model
        - Date/time
        - GPS information
        - Software used to edit the image

    Parameters
    ----------
    data:
        Raw image bytes.

    Returns
    -------
    dict
        Extracted metadata.
    """

    # ------------------------------------------------------
    # Validate input.
    # ------------------------------------------------------

    if not isinstance(data, bytes):
        raise ValueError("File data must be bytes.")

    if not data:
        raise ValueError("File data cannot be empty.")

    try:

        # --------------------------------------------------
        # Open the image directly from memory.
        #
        # io.BytesIO creates a file-like object from bytes.
        # --------------------------------------------------

        image = Image.open(
            io.BytesIO(data)
        )

        # --------------------------------------------------
        # Extract the raw EXIF information.
        # --------------------------------------------------

        exif_data = image.getexif()

        metadata = {}

        # --------------------------------------------------
        # Convert numeric EXIF tag IDs into human-readable
        # names.
        # --------------------------------------------------

        for tag_id, value in exif_data.items():

            tag_name = ExifTags.TAGS.get(
                tag_id,
                str(tag_id)
            )

            # Some EXIF values may not be directly JSON
            # serializable, so convert unusual values to text.
            try:
                metadata[tag_name] = value

            except Exception:
                metadata[tag_name] = str(value)

        # --------------------------------------------------
        # Return image information and metadata.
        # --------------------------------------------------

        return {
            "format": image.format,
            "width": image.width,
            "height": image.height,
            "exif": metadata,
        }

    except Exception as error:

        # We don't want an invalid/non-image file to crash
        # the entire API.
        raise ValueError(
            f"Unable to analyze image: {error}"
        ) from error


# ==========================================================
# BASIC LSB STEGANOGRAPHY ANALYSIS
# ==========================================================

def analyze_lsb(data: bytes) -> dict:
    """
    Perform a basic LSB analysis on an image.

    LSB means Least Significant Bit.

    Pixel channels such as:

        Red
        Green
        Blue

    contain numeric values.

    Example:

        10110010

    The LSB is the final bit:

        1011001[0]

    Steganography can sometimes hide information by
    manipulating these lowest bits.

    IMPORTANT:
    This function is only a basic statistical indicator.

    It does NOT claim to definitively prove that an image
    contains hidden data.

    A real steganography detector is much more complex.
    """

    # ------------------------------------------------------
    # Validate input.
    # ------------------------------------------------------

    if not isinstance(data, bytes):
        raise ValueError("File data must be bytes.")

    if not data:
        raise ValueError("File data cannot be empty.")

    try:

        # --------------------------------------------------
        # Open the image.
        # --------------------------------------------------

        image = Image.open(
            io.BytesIO(data)
        )

        # Convert the image to RGB so every pixel has
        # predictable Red/Green/Blue channels.
        image = image.convert("RGB")

        # --------------------------------------------------
        # Count the number of 0 and 1 LSB values.
        # --------------------------------------------------

        zero_count = 0
        one_count = 0

        # getdata() gives us each pixel.
        for pixel in image.getdata():

            # Each pixel contains:
            #
            #     (R, G, B)
            #
            for channel in pixel:

                # The & 1 operation extracts the lowest bit.
                lsb = channel & 1

                if lsb == 0:
                    zero_count += 1
                else:
                    one_count += 1

        total_bits = zero_count + one_count

        # --------------------------------------------------
        # Calculate the proportion of 1 bits.
        # --------------------------------------------------

        if total_bits == 0:
            one_ratio = 0
        else:
            one_ratio = one_count / total_bits

        # --------------------------------------------------
        # Calculate how balanced the distribution is.
        #
        # A value near 0.5 means approximately equal numbers
        # of zero and one LSBs.
        #
        # This alone does NOT indicate steganography.
        # --------------------------------------------------

        deviation_from_half = abs(
            one_ratio - 0.5
        )

        # --------------------------------------------------
        # Return the statistical information.
        # --------------------------------------------------

        return {
            "analyzed": True,
            "total_lsb_bits": total_bits,
            "zero_bits": zero_count,
            "one_bits": one_count,
            "one_ratio": round(one_ratio, 4),
            "deviation_from_half": round(
                deviation_from_half,
                4
            ),
        }

    except Exception as error:

        raise ValueError(
            f"Unable to perform LSB analysis: {error}"
        ) from error