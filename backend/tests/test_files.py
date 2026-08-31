# ==========================================================
# CTF UTILITY TOOLKIT - FILE SERVICE TESTS
# ==========================================================
#
# These tests verify our deterministic file-analysis
# functionality.
#
# We test:
#
#     1. Magic byte detection
#     2. EXIF/image analysis
#     3. Basic LSB analysis
#
# These tests do not use the internet or any external API.
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

import pytest

from PIL import Image

from app.services.file_service import (
    detect_file_type,
    extract_exif_metadata,
    analyze_lsb,
)


# ==========================================================
# MAGIC BYTE TESTS
# ==========================================================

def test_detect_png():

    """
    Verify PNG magic-byte detection.

    A PNG file begins with:

        89 50 4E 47 0D 0A 1A 0A
    """

    png_header = (
        b"\x89PNG\r\n\x1a\n"
        b"fake-data"
    )

    result = detect_file_type(
        png_header
    )

    assert result["detected"] is True
    assert result["file_type"] == "PNG"
    assert result["mime_type"] == "image/png"


def test_detect_jpeg():

    """
    Verify JPEG magic-byte detection.

    JPEG files normally begin with:

        FF D8 FF
    """

    jpeg_header = (
        b"\xff\xd8\xff"
        b"fake-data"
    )

    result = detect_file_type(
        jpeg_header
    )

    assert result["detected"] is True
    assert result["file_type"] == "JPEG"


def test_detect_pdf():

    """
    Verify PDF signature detection.

    PDF files begin with:

        %PDF-
    """

    pdf_data = (
        b"%PDF-1.7"
    )

    result = detect_file_type(
        pdf_data
    )

    assert result["detected"] is True
    assert result["file_type"] == "PDF"


def test_unknown_file_type():

    """
    Unknown byte sequences should not produce a false
    positive.
    """

    result = detect_file_type(
        b"this-is-not-a-known-file"
    )

    assert result["detected"] is False
    assert result["file_type"] == "Unknown"


# ==========================================================
# EMPTY INPUT TEST
# ==========================================================

def test_empty_file():

    """
    Empty files cannot have a recognizable magic signature.
    """

    with pytest.raises(ValueError):

        detect_file_type(
            b""
        )


# ==========================================================
# IMAGE CREATION HELPER
# ==========================================================

def create_test_image():
    """
    Create a small image entirely in memory.

    We use an in-memory image so the test does not need
    external image files.
    """

    image = Image.new(
        "RGB",
        (10, 10),
        (100, 150, 200)
    )

    return image


# ==========================================================
# EXIF TEST
# ==========================================================

def test_extract_exif_metadata():

    """
    Verify that image analysis can open a valid image and
    return its basic properties.
    """

    import io

    image = create_test_image()

    buffer = io.BytesIO()

    image.save(
        buffer,
        format="JPEG"
    )

    result = extract_exif_metadata(
        buffer.getvalue()
    )

    assert result["format"] == "JPEG"
    assert result["width"] == 10
    assert result["height"] == 10
    assert isinstance(
        result["exif"],
        dict
    )


# ==========================================================
# INVALID IMAGE TEST
# ==========================================================

def test_invalid_image_for_exif():

    """
    Non-image data should be rejected by the EXIF analyzer.
    """

    with pytest.raises(ValueError):

        extract_exif_metadata(
            b"not-an-image"
        )


# ==========================================================
# LSB ANALYSIS TEST
# ==========================================================

def test_lsb_analysis():

    """
    Verify that the LSB analyzer can process an image and
    return statistical information.
    """

    import io

    image = create_test_image()

    buffer = io.BytesIO()

    image.save(
        buffer,
        format="PNG"
    )

    result = analyze_lsb(
        buffer.getvalue()
    )

    assert result["analyzed"] is True

    assert result["total_lsb_bits"] > 0

    assert result["zero_bits"] >= 0

    assert result["one_bits"] >= 0

    assert 0 <= result["one_ratio"] <= 1