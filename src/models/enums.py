from enum import StrEnum


class IncidentStatus(StrEnum):
    OPEN = "open"
    COLLECTING = "collecting"
    TIMELINE_BUILT = "timeline_built"
    RESOLVED = "resolved"
    CLOSED = "closed"


class EvidenceType(StrEnum):
    ALARM_STATE_CHANGE = "alarm_state_change"
    LOG_INSIGHT = "log_insight"
    ECS_EVENT = "ecs_event"
    DEPLOYMENT = "deployment"


class CollectorType(StrEnum):
    CLOUDWATCH_ALARMS = "cloudwatch_alarms"
    CLOUDWATCH_LOGS = "cloudwatch_logs"
    ECS_EVENTS = "ecs_events"
    CODEDEPLOY = "codedeploy"
