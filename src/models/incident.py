from datetime import datetime

from pydantic import BaseModel, Field

from src.models.enums import IncidentStatus


class Incident(BaseModel):
    incident_id: str
    org_id: str
    service: str
    environment: str
    status: IncidentStatus = IncidentStatus.OPEN
    trigger_alarm_arn: str
    trigger_alarm_name: str
    opened_at: datetime
    resolved_at: datetime | None = None
    closed_at: datetime | None = None
    time_window_start: datetime
    time_window_end: datetime
    expected_evidence_count: int = Field(default=0, ge=0)
    collected_evidence_count: int = Field(default=0, ge=0)
    schema_version: int = 1

    @property
    def pk(self) -> str:
        return f"ORG#{self.org_id}"

    @property
    def sk(self) -> str:
        return f"INC#{self.incident_id}"

    @property
    def gsi1pk(self) -> str:
        return f"ORG#{self.org_id}#SERVICE#{self.service}"

    @property
    def gsi1sk(self) -> str:
        return self.opened_at.isoformat()

    @property
    def is_evidence_complete(self) -> bool:
        return (
            self.expected_evidence_count > 0
            and self.collected_evidence_count >= self.expected_evidence_count
        )
