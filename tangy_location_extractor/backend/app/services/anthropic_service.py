"""Anthropic Claude-based extraction with vision capabilities."""

from __future__ import annotations

import base64
import json
import logging
import re
from typing import Any

import anthropic

from app.core.config import settings
from app.models.schemas import ExtractionResponse, StudentRecord

logger = logging.getLogger(__name__)

CLAUDE_SYSTEM_PROMPT = """You are a strict academic data extraction engine. Your only function is to read student lists from images and extract data.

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


class AnthropicExtractionService:
    def __init__(self) -> None:
        api_key = settings.ANTHROPIC_API_KEY
        if api_key:
            api_key = api_key.strip()
        self.api_key = api_key
        self.model = settings.CLAUDE_MODEL
        self._client: anthropic.AsyncAnthropic | None = None

    def _get_client(self) -> anthropic.AsyncAnthropic:
        """Lazy initialization of Anthropic client."""
        if self._client is None:
            self._client = anthropic.AsyncAnthropic(api_key=self.api_key)
        return self._client

    async def close(self) -> None:
        """Close the Anthropic client and release resources."""
        if self._client is not None:
            await self._client.aclose()
            self._client = None

    @staticmethod
    def _normalize_language(value: Any) -> str:
        if isinstance(value, str):
            v = value.strip().lower()
            if v in _ALLOWED_LANG:
                return v
        return "fr"

    @staticmethod
    def _loads_json_strict(text: str) -> Any:
        """Parse JSON from model output; strip all known Claude wrapper formats."""
        raw = text.strip()
        # Strip ``` fenced code blocks (with or without language tag)
        fence = re.match(r"^```(?:json)?\s*([\s\S]*?)\s*```\s*$", raw, re.IGNORECASE)
        if fence:
            raw = fence.group(1).strip()
        # Strip <json>...</json> XML-style tags Claude occasionally emits
        xml_tag = re.match(r"^<json>\s*([\s\S]*?)\s*</json>\s*$", raw, re.IGNORECASE)
        if xml_tag:
            raw = xml_tag.group(1).strip()
        # Find first JSON object if there's leading/trailing text
        if not raw.startswith("{"):
            obj_start = raw.find("{")
            if obj_start != -1:
                raw = raw[obj_start:]
        return json.loads(raw)

    def _parse_claude_payload(self, text: str) -> dict[str, Any] | None:
        try:
            data = self._loads_json_strict(text)
        except (json.JSONDecodeError, TypeError, ValueError):
            return None
        if not isinstance(data, dict):
            return None
        return data

    def _validate_and_clean_records(self, raw_records: list[dict]) -> tuple[list[StudentRecord], int]:
        """Validate each row with Pydantic; count literal [UNREADABLE] field values."""
        out: list[StudentRecord] = []
        unreadable = 0
        for row in raw_records:
            rec = StudentRecord.model_validate(row)
            out.append(rec)
            for fname in StudentRecord.model_fields:
                val = getattr(rec, fname)
                if val == "[UNREADABLE]":
                    unreadable += 1
        return out, unreadable

    @staticmethod
    def _dedupe_records(records: list[StudentRecord]) -> tuple[list[StudentRecord], int]:
        """Drop duplicates with same (nom, prenom, niveau) after normalization.
        Returns (deduped_records, duplicates_removed_count)."""
        seen: set[tuple[str, str, str]] = set()
        out: list[StudentRecord] = []
        duplicates_removed = 0
        for r in records:
            key = (
                (r.nom or "").strip().lower(),
                (r.prenom or "").strip().lower(),
                (r.niveau or "").strip().lower(),
            )
            if key in seen:
                duplicates_removed += 1
                logger.warning(
                    "Duplicate record removed (Claude): nom='%s', prenom='%s', niveau='%s'",
                    r.nom, r.prenom, r.niveau
                )
                continue
            seen.add(key)
            out.append(r)
        return out, duplicates_removed

    @staticmethod
    def _count_unreadable(records: list[StudentRecord]) -> int:
        n = 0
        for r in records:
            for fname in StudentRecord.model_fields:
                if getattr(r, fname) == "[UNREADABLE]":
                    n += 1
        return n

    async def extract_from_images(
        self,
        images: list[dict],
        source_language_hint: str,
    ) -> ExtractionResponse:
        """
        Run Claude extraction on one or more rasterized pages.

        images: items like {"page": int, "base64": str, "mime_type": str}.
        Claude supports up to 20 images per request.
        """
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

        # Claude can handle up to 20 images in one request
        # For simplicity, we batch all images into one call if <= 20
        # Otherwise, we process in chunks
        batch_size = 20
        batches: list[list[dict]] = []
        for i in range(0, len(images), batch_size):
            batches.append(images[i:i + batch_size])

        merged: list[StudentRecord] = []
        merged_lang: str | None = None

        for batch in batches:
            hint_line = ""
            if source_language_hint and source_language_hint.lower() != "auto":
                hint_line = (
                    f"Language hint for labels and handwriting context: {source_language_hint}. "
                )
            user_text = (
                hint_line
                + "Extract every student row from the attached image(s). "
                "Output a single JSON object exactly matching the required schema. "
                "Do not include markdown."
            )

            # Build content blocks for Claude
            content_blocks: list[dict] = [{"type": "text", "text": user_text}]
            for im in batch:
                mime = im.get("mime_type") or "image/png"
                # Claude expects specific media types
                if mime == "image/jpg":
                    mime = "image/jpeg"
                content_blocks.append({
                    "type": "image",
                    "source": {
                        "type": "base64",
                        "media_type": mime,
                        "data": im["base64"],
                    }
                })

            try:
                logger.info(
                    "Claude extract_from_images: batch_pages=%s",
                    [b.get("page") for b in batch],
                )
                client = self._get_client()
                response = await client.messages.create(
                    model=self.model,
                    max_tokens=4096,
                    system=CLAUDE_SYSTEM_PROMPT,
                    messages=[
                        {"role": "user", "content": content_blocks}
                    ],
                )
            except Exception as e:
                raise RuntimeError(
                    f"Claude request failed for model {self.model!r}; "
                    "the model may be unavailable or the request was rejected."
                ) from e

            # Extract text from response
            text_parts = []
            for block in response.content:
                if block.type == "text":
                    text_parts.append(block.text)
            text = "".join(text_parts).strip()

            payload = self._parse_claude_payload(text)
            if payload is None:
                return ExtractionResponse(
                    success=False,
                    language_detected="fr",
                    records=[],
                    total_records=0,
                    pages_processed=pages_processed,
                    rejected_fields=0,
                    error="INVALID_JSON_RESPONSE",
                )

            if payload.get("error") == "NO_LIST_FOUND":
                lang = self._normalize_language(payload.get("language_detected"))
                merged_lang = merged_lang or lang
                continue

            raw_records = payload.get("records")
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
                valid, _rej = self._validate_and_clean_records(raw_records)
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

            batch_lang = self._normalize_language(payload.get("language_detected"))
            merged_lang = merged_lang or batch_lang
            merged.extend(valid)

        if merged_lang is None:
            merged_lang = "fr"

        deduped, duplicates_removed = self._dedupe_records(merged)
        rejected_fields = self._count_unreadable(deduped)

        return ExtractionResponse(
            success=True,
            language_detected=merged_lang,
            records=deduped,
            total_records=len(deduped),
            pages_processed=pages_processed,
            rejected_fields=rejected_fields,
            duplicates_removed=duplicates_removed if duplicates_removed > 0 else None,
            error=None,
        )
