# ==========================================================
# CTF UTILITY TOOLKIT - FILE ANALYSIS API ROUTES
# ==========================================================
#
# This file provides HTTP endpoints for file-analysis
# functionality.
#
# IMPORTANT ARCHITECTURE:
#
#     Frontend
#         ↓
#     HTTP POST request
#         ↓
#     files.py  ← THIS FILE
#         ↓
#     file_service.py
#         ↓
#     Analysis result
#         ↓
#     JSON response
#
# The actual analysis logic is NOT written here.
#
# file_service.py handles:
#
#     - Magic byte detection
#     - EXIF extraction
#     - LSB analysis
#
# This route only handles:
#
#     1. Receiving uploaded files
#     2. Validating uploads
#     3. Reading file bytes
#     4. Calling the service
#     5. Returning JSON
# ==========================================================


# ==========================================================
# IMPORTS
# ==========================================================

# APIRouter allows us to create a group of related endpoints.
from fastapi import APIRouter, File, UploadFile, HTTPException

# Import our deterministic file-analysis functions.
from app.services.file_service import (
    detect_file_type,
    extract_exif_metadata,
    analyze_lsb,
)


# ==========================================================
# CREATE ROUTER
# ==========================================================

# All endpoints in this file will begin with:
#
#     /files
#
# For example:
#
#     POST /files/analyze
#
router = APIRouter(
    prefix="/files",
    tags=["File Analysis"],
)


# ==========================================================
# FILE SIZE LIMIT
# ==========================================================
#
# Uploaded files are untrusted input.
#
# We therefore impose a maximum size.
#
# 10 MB is enough for our basic CTF image/file-analysis
# functionality while preventing unnecessarily large uploads.
# ==========================================================

MAX_FILE_SIZE = 10 * 1024 * 1024


# ==========================================================
# FILE ANALYSIS ENDPOINT
# ==========================================================

@router.post("/analyze")
async def analyze_file(
    file: UploadFile = File(...)
):
    """
    Analyze an uploaded file.

    Endpoint:

        POST /files/analyze

    The endpoint performs three types of analysis:

        1. Magic byte detection
        2. EXIF metadata extraction for images
        3. Basic LSB analysis for images

    The endpoint returns a combined JSON response.
    """

    # ======================================================
    # VALIDATE FILE NAME
    # ======================================================

    # FastAPI normally provides a filename, but we should
    # still treat uploaded data as untrusted.
    if not file.filename:

        raise HTTPException(
            status_code=400,
            detail="A file must be provided.",
        )


    # ======================================================
    # READ UPLOADED FILE
    # ======================================================

    try:

        # Read the uploaded file into memory.
        #
        # This is suitable for our small size-limited
        # analysis tool.
        data = await file.read()

    except Exception as error:

        raise HTTPException(
            status_code=400,
            detail=f"Unable to read uploaded file: {error}",
        ) from error


    # ======================================================
    # VALIDATE FILE SIZE
    # ======================================================

    if not data:

        raise HTTPException(
            status_code=400,
            detail="Uploaded file is empty.",
        )

    if len(data) > MAX_FILE_SIZE:

        raise HTTPException(
            status_code=413,
            detail="File is too large. Maximum size is 10 MB.",
        )


    # ======================================================
    # MAGIC BYTE DETECTION
    # ======================================================

    try:

        # Determine the actual file type from its contents.
        magic_result = detect_file_type(data)

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error


    # ======================================================
    # INITIAL RESPONSE
    # ======================================================

    # Start building our final response.
    #
    # EXIF and LSB analysis will only be attempted when
    # appropriate for the uploaded file.
    result = {
        "filename": file.filename,
        "size": len(data),
        "content_type": file.content_type,
        "magic": magic_result,
        "exif": None,
        "lsb": None,
    }


    # ======================================================
    # IMAGE ANALYSIS
    # ======================================================

    # We only attempt EXIF and LSB analysis for files that
    # our magic-byte detector identifies as images.
    #
    # This prevents us from unnecessarily sending PDFs,
    # ZIP files, executables, etc. through Pillow.

    if magic_result["file_type"] in {
        "PNG",
        "JPEG",
        "GIF",
    }:

        # --------------------------------------------------
        # EXIF ANALYSIS
        # --------------------------------------------------

        # EXIF is primarily useful for photographic formats
        # such as JPEG.
        #
        # PNG and GIF may not contain conventional EXIF data,
        # but Pillow can still safely inspect them.
        try:

            result["exif"] = extract_exif_metadata(
                data
            )

        except ValueError:

            # Do not fail the entire request if the image
            # simply does not contain readable EXIF data.
            result["exif"] = {
                "available": False,
                "message": "No readable EXIF metadata found.",
            }


        # --------------------------------------------------
        # LSB ANALYSIS
        # --------------------------------------------------

        try:

            result["lsb"] = analyze_lsb(
                data
            )

        except ValueError:

            result["lsb"] = {
                "available": False,
                "message": "LSB analysis could not be performed.",
            }


    # ======================================================
    # RETURN FINAL RESULT
    # ======================================================

    return result