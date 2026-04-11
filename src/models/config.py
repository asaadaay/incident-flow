from pydantic import BaseModel, Field

from src.models.enums import CollectorType


class TriggerConfig(BaseModel):
    org_id: str
    alarm_arn: str
    alarm_name: str
    service: str
    environment: str
    evidence_sources: list[CollectorType]
    time_window_minutes: int = Field(default=15, gt=0)
    flap_protection_minutes: int = Field(default=15, gt=0)
    schema_version: int = 1

    @property
    def pk(self) -> str:
        return f"ORG#{self.org_id}"

    @property
    def sk(self) -> str:
        return f"TRIGGER#{self.alarm_arn}"


class EvidenceSourceConfig(BaseModel):
    org_id: str
    service: str
    environment: str
    collector_type: CollectorType
    collector_config: dict
    schema_version: int = 1

    @property
    def pk(self) -> str:
        return f"ORG#{self.org_id}"

    @property
    def sk(self) -> str:
        return f"EVIDENCE_SRC#{self.service}#{self.collector_type}"
