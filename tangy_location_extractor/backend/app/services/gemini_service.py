"""Gemini-based extraction using google-genai SDK (modern API)."""

from __future__ import annotations

import base64
import json
import logging
import re
from typing import Any

from google import genai
from google.genai import types

from app.core.config import settings
from app.models.schemas import ExtractionResponse, StudentRecord

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are a strict academic data extraction engine. Your only function is to read student lists from images and extract data.

ABSOLUTE RULES — NEVER VIOLATE:
1. NEVER invent, guess, or complete a name, city, region, or any field. If you cannot read it clearly: use exactly "[UNREADABLE]".
2. NEVER add students that do not exist in the source image.
3. NEVER remove students that exist in the source image.
4. NEVER translate names. Extract them exactly as written (Arabic, French, or Latin characters).
5. Output ONLY valid JSON. No explanations, no markdown, no preamble.
6. If the image contains no student list, return: {"error": "NO_LIST_FOUND", "records": []}

FIELDS TO EXTRACT per student (use null if the column does not exist in the source):
- region
- academie
- delegation
- ville
- niveau
- nom
- prenom

OUTPUT FORMAT — STRICTLY:
{
  "language_detected": "fr|ar|en",
  "records": [
    {"region": "...", "academie": "...", "delegation": "...", "ville": "...", "niveau": "...", "nom": "...", "prenom": "..."}
  ]
}
"""

_ALLOWED_LANG = frozenset({"fr", "ar", "en"})


class GeminiExtractionService:
    def __init__(self) -> None:
        self.client = genai.Client(api_key=settings.GEMINI_API_KEY.strip())

    @staticmethod
    def _normalize_language(value: Any) -> str:
        if isinstance(value, str):
            v = value.strip().lower()
            if v in _ALLOWED_LANG:
                return v
        return "fr"

    @staticmethod
    def _loads_json_strict(text: str) -> Any:
        raw = text.strip()
        fence = re.match(r"^```(?:json)?\s*([\s\S]*?)\s*```\s*$", raw, re.IGNORECASE)
        if fence:
            raw = fence.group(1).strip()
        if not raw.startswith("{"):
            obj_start = raw.find("{")
            if obj_start != -1:
                raw = raw[obj_start:]
        return json.loads(raw)

    @staticmethod
    def _validate_records(raw_records: list[dict]) -> list[StudentRecord]:
        out: list[StudentRecord] = []
        for row in raw_records:
            rec = StudentRecord.model_validate(row)
            out.append(rec)
        return out

    async def extract_from_images(
        self,
        images: list[dict],
        source_language_hint: str,
    ) -> ExtractionResponse:
        """Gemini extraction using google-genai SDK with types.Part."""
        pages_processed = len(images)
        if pages_processed == 0:
            return ExtractionResponse(
                success=False,
                language_detected="fr",
                records=[],
                total_records=0,
                pages_processed=0,
                rejected_fields=0,
                error="NO_IMAGES",
            )

        # Build content parts using types.Part
        hint_line = ""
        if source_language_hint and source_language_hint.lower() != "auto":
            hint_line = f"Language hint: {source_language_hint}. "

        user_text = (
            hint_line
            + "Extract every student row from the attached image(s). "
            "Output a single JSON object exactly matching the required schema. "
            "Do not include markdown."
        )

        contents: list[types.Part] = [types.Part.from_text(text=user_text)]

        for img in images:
            try:
                raw_bytes = base64.b64decode(img["base64"])
            except (KeyError, TypeError, ValueError):
                return ExtractionResponse(
                    success=False,
                    language_detected="fr",
                    records=[],
                    total_records=0,
                    pages_processed=pages_processed,
                    rejected_fields=0,
                    error="INVALID_IMAGE_PAYLOAD",
                )

            mime = img.get("mime_type") or "image/png"
            if mime == "image/jpg":
                mime = "image/jpeg"

            contents.append(types.Part.from_bytes(data=raw_bytes, mime_type=mime))

        # Call Gemini using new SDK
        try:
            response = await self.client.aio.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=contents,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    system_instruction=SYSTEM_PROMPT,
                ),
            )
        except Exception as e:
            raise RuntimeError(
                f"Gemini request failed for model {settings.GEMINI_MODEL!r}: {e}"
            ) from e

        # Extract text
        text = (response.text or "").strip()

        # Parse JSON
        try:
            data = self._loads_json_strict(text)
        except (json.JSONDecodeError, TypeError, ValueError):
            return ExtractionResponse(
                success=False,
                language_detected="fr",
                records=[],
                total_records=0,
                pages_processed=pages_processed,
                rejected_fields=0,
                error="INVALID_JSON_RESPONSE",
            )

        if not isinstance(data, dict):
            return ExtractionResponse(
                success=False,
                language_detected="fr",
                records=[],
                total_records=0,
                pages_processed=pages_processed,
                rejected_fields=0,
                error="INVALID_JSON_RESPONSE",
            )

        if data.get("error") == "NO_LIST_FOUND":
            return ExtractionResponse(
                success=True,
                language_detected=self._normalize_language(data.get("language_detected")),
                records=[],
                total_records=0,
                pages_processed=pages_processed,
                rejected_fields=0,
                error=None,
            )

        raw_records = data.get("records")
        if raw_records is None or not isinstance(raw_records, list):
            return ExtractionResponse(
                success=False,
                language_detected="fr",
                records=[],
                total_records=0,
                pages_processed=pages_processed,
                rejected_fields=0,
                error="INVALID_JSON_RESPONSE",
            )

        try:
            records = self._validate_records(raw_records)
        except Exception:
            return ExtractionResponse(
                success=False,
                language_detected="fr",
                records=[],
                total_records=0,
                pages_processed=pages_processed,
                rejected_fields=0,
                error="INVALID_JSON_RESPONSE",
            )

        unreadable = sum(
            1 for r in records for f in StudentRecord.model_fields if getattr(r, f) == "[UNREADABLE]"
        )

        seen: set[tuple[str, str, str]] = set()
        deduped: list[StudentRecord] = []
        duplicates_removed = 0
        for r in records:
            key = (
                (r.nom or "").strip().lower(),
                (r.prenom or "").strip().lower(),
                (r.niveau or "").strip().lower(),
            )
            if key not in seen:
                seen.add(key)
                deduped.append(r)
            else:
                duplicates_removed += 1
                logger.warning(
                    "Duplicate record removed: nom='%s', prenom='%s', niveau='%s'",
                    r.nom, r.prenom, r.niveau
                )

        return ExtractionResponse(
            success=True,
            language_detected=self._normalize_language(data.get("language_detected")),
            records=deduped,
            total_records=len(deduped),
            pages_processed=pages_processed,
            rejected_fields=unreadable,
            duplicates_removed=duplicates_removed if duplicates_removed > 0 else None,
            error=None,
        )
