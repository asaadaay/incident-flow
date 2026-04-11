from datetime import datetime

from pydantic import BaseModel

from src.models.enums import CollectorType, EvidenceType


class Evidence(BaseModel):
    evidence_id: str
    incident_id: str
    org_id: str
    evidence_type: EvidenceType
    collector_type: CollectorType
    source_name: str
    occurred_at: datetime
    summary: str
    raw_data: dict
    schema_version: int = 1

    @property
    def pk(self) -> str:
        return f"INC#{self.incident_id}"

    @property
    def sk(self) -> str:
        return f"EV#{self.evidence_id}"
