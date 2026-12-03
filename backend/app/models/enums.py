from enum import Enum


class ApplicationStatus(str, Enum):
    SAVED = "SAVED"
    APPLIED = "APPLIED"
    SCREENING = "SCREENING"
    INTERVIEW = "INTERVIEW"
    OFFER = "OFFER"
    REJECTED = "REJECTED"
    ACCEPTED = "ACCEPTED"


class JobType(str, Enum):
    FULL_TIME = "FULL_TIME"
    PART_TIME = "PART_TIME"
    CONTRACT = "CONTRACT"
    INTERNSHIP = "INTERNSHIP"
    FREELANCE = "FREELANCE"


class InterviewType(str, Enum):
    HR = "HR"
    TECHNICAL = "TECHNICAL"
    MANAGERIAL = "MANAGERIAL"
    FINAL = "FINAL"


class InterviewResult(str, Enum):
    PENDING = "PENDING"
    PASSED = "PASSED"
    FAILED = "FAILED"


def sql_in(enum_cls: type[Enum]) -> str:
    """'A','B','C' for use inside CHECK constraints (values come from code, never from users)."""
    return ",".join(f"'{e.value}'" for e in enum_cls)
