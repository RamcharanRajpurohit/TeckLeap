from pydantic import BaseModel, EmailStr, field_validator
from enum import Enum


class Status(str, Enum):
    applied = "applied"
    interview = "interview"
    selected = "selected"
    rejected = "rejected"


class CandidateCreate(BaseModel):
    name: str
    email: EmailStr
    skill: str
    status: Status = Status.applied

    @field_validator("name")
    @classmethod
    def name_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("name must not be empty")
        return v.strip()

    @field_validator("skill")
    @classmethod
    def skill_must_not_be_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("skill must not be empty")
        return v.strip()

    @field_validator("email", mode="before")
    @classmethod
    def normalise_email(cls, v: str) -> str:
        return v.lower() if isinstance(v, str) else v


class StatusUpdate(BaseModel):
    status: Status


class Candidate(CandidateCreate):
    id: str


def doc_to_candidate(doc: dict) -> Candidate:
    return Candidate(
        id=doc["_id"] if "_id" in doc else doc["id"],
        name=doc["name"],
        email=doc["email"],
        skill=doc["skill"],
        status=doc["status"],
    )
