from pydantic import BaseModel
from typing import Optional


class StudentRecord(BaseModel):
    region: Optional[str] = None
    academie: Optional[str] = None
    delegation: Optional[str] = None
    ville: Optional[str] = None
    niveau: Optional[str] = None
    nom: Optional[str] = None
    prenom: Optional[str] = None

    # Rule: if a field is unreadable in the source, its value MUST be "[UNREADABLE]"
    # Never an invented string. Never None if the field exists in the source document.


class ExtractionResponse(BaseModel):
    success: bool
    language_detected: str  # "fr", "ar", "en"
    records: list[StudentRecord]
    total_records: int
    pages_processed: int
    rejected_fields: int  # Count of [UNREADABLE] fields
    duplicates_removed: Optional[int] = None  # Count of duplicates silently removed
    error: Optional[str] = None


class ConsentLog(BaseModel):
    consented: bool
    timestamp: str
    session_id: str
