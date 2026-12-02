from dataclasses import dataclass


@dataclass(frozen=True)
class Notice:
    recipient: str
    message: str


@dataclass(frozen=True)
class AuditEvent:
    action: str
    subject_id: str
