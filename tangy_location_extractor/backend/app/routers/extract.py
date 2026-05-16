"""Extraction API: PDF/image upload → AI extraction (Gemini primary, Claude fallback)."""

from __future__ import annotations

import logging
from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.core.config import settings
from app.models.schemas import ExtractionResponse
from app.services.gemini_service import GeminiExtractionService
from app.services.anthropic_service import AnthropicExtractionService
from app.services.pdf_service import convert_file_to_images

logger = logging.getLogger(__name__)
router = APIRouter()

_ALLOWED_MIMES = frozenset(
    {
        "application/pdf",
        "image/jpeg",
        "image/png",
        "image/webp",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    }
)

_EXTENSION_TO_MIME: dict[str, str] = {
    ".pdf": "application/pdf",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".xlsx": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
}


def _guess_mime_from_filename(filename: str) -> str | None:
    suffix = Path(filename or "").suffix.lower()
    return _EXTENSION_TO_MIME.get(suffix)


def _normalize_content_type(raw: str | None) -> str | None:
    if not raw:
        return None
    parts = raw.split(";", 1)[0].strip().lower()
    if parts == "image/jpg":
        return "image/jpeg"
    return parts


def _validate_upload_mime(filename: str | None, content_type: str | None) -> None:
    expected = _guess_mime_from_filename(filename or "")
    if expected is None:
        raise HTTPException(
            status_code=422,
            detail=(
                "File name must end with a supported extension: "
                ".pdf, .jpg, .jpeg, .png, .webp, .docx, .xlsx."
            ),
        )

    ct = _normalize_content_type(content_type)
    loose = ct in (None, "", "application/octet-stream", "binary/octet-stream")
    if loose:
        return

    if ct not in _ALLOWED_MIMES:
        raise HTTPException(
            status_code=422,
            detail=(
                f"Unsupported Content-Type {content_type!r}. "
                f"Allowed MIME types: {sorted(_ALLOWED_MIMES)}."
            ),
        )

    if ct != expected:
        raise HTTPException(
            status_code=422,
            detail=(
                f"Content-Type {content_type!r} does not match file extension "
                f"for {filename!r} (expected {expected!r})."
            ),
        )


_gemini_service = GeminiExtractionService()
_anthropic_service = AnthropicExtractionService()


@router.post("/extract", response_model=ExtractionResponse)
async def extract(
    file: UploadFile = File(..., description="PDF or image file"),
    language_hint: str = Form(default="auto"),
) -> ExtractionResponse:
    """Upload a PDF or image; extract student list via Gemini with Claude fallback."""
    if file is None or not file.filename:
        raise HTTPException(
            status_code=422,
            detail='Multipart field "file" is required with a non-empty file name.',
        )

    _validate_upload_mime(file.filename, file.content_type)

    max_bytes = settings.MAX_FILE_SIZE_MB * 1024 * 1024
    body = await file.read()
    if len(body) == 0:
        raise HTTPException(status_code=422, detail="Uploaded file is empty.")
    if len(body) > max_bytes:
        raise HTTPException(
            status_code=422,
            detail=(
                f"File size ({len(body)} bytes) exceeds maximum "
                f"{settings.MAX_FILE_SIZE_MB} MB."
            ),
        )

    try:
        images = convert_file_to_images(body, file.filename)
    except TypeError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e
    except ValueError as e:
        raise HTTPException(status_code=422, detail=str(e)) from e

    # --- Primary: Gemini direct call ---
    gemini_error: Exception | None = None
    try:
        result = await _gemini_service.extract_from_images(images, language_hint)
        if result.success:
            return result
        logger.warning("Gemini returned non-success result; attempting Claude fallback.")
    except Exception as e:
        gemini_error = e
        logger.warning("Gemini standard failed: %s. Switching to Claude...", e)

    # --- Fallback: Anthropic Claude ---
    if not settings.ANTHROPIC_API_KEY or not settings.ANTHROPIC_API_KEY.strip():
        detail = (
            f"Gemini failed and ANTHROPIC_API_KEY is not configured. "
            f"Error: {gemini_error}"
        ) if gemini_error else "Extraction failed and no fallback provider is configured."
        raise HTTPException(status_code=422, detail=detail)

    try:
        result = await _anthropic_service.extract_from_images(images, language_hint)
        return result
    except Exception as claude_error:
        raise HTTPException(
            status_code=422,
            detail=(
                f"Both providers failed. "
                f"Gemini: {gemini_error or 'non-success'} | Claude: {claude_error}"
            ),
        )


@router.get("/health")
async def health() -> dict:
    """Lightweight health check."""
    return {
        "status": "ok",
        "model": settings.GEMINI_MODEL,
        "version": "2.0.0",
    }
