from datetime import datetime

from pydantic import BaseModel

from src.models.enums import EvidenceType


class TimelineEntry(BaseModel):
    occurred_at: datetime
    evidence_type: EvidenceType
    source_name: str
    summary: str
    evidence_id: str


class Timeline(BaseModel):
    timeline_id: str
    incident_id: str
    org_id: str
    entries: list[TimelineEntry]
    built_at: datetime
    is_complete: bool
    schema_version: int = 1

    @property
    def pk(self) -> str:
        return f"INC#{self.incident_id}"

    @property
    def sk(self) -> str:
        return f"TIMELINE#{self.timeline_id}"
