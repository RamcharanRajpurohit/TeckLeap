import pytest
from pydantic import ValidationError

from app.models import CandidateCreate, StatusUpdate, Candidate, Status, doc_to_candidate


class TestCandidateCreate:
    def test_valid(self):
        c = CandidateCreate(name="Alice", email="alice@example.com", skill="Python")
        assert c.name == "Alice"
        assert c.status == Status.applied

    def test_default_status_is_applied(self):
        c = CandidateCreate(name="Bob", email="bob@example.com", skill="Go")
        assert c.status == Status.applied

    def test_name_stripped(self):
        c = CandidateCreate(name="  Alice  ", email="alice@example.com", skill="Python")
        assert c.name == "Alice"

    def test_skill_stripped(self):
        c = CandidateCreate(name="Alice", email="alice@example.com", skill="  Python  ")
        assert c.skill == "Python"

    def test_empty_name_raises(self):
        with pytest.raises(ValidationError, match="name must not be empty"):
            CandidateCreate(name="   ", email="alice@example.com", skill="Python")

    def test_empty_skill_raises(self):
        with pytest.raises(ValidationError, match="skill must not be empty"):
            CandidateCreate(name="Alice", email="alice@example.com", skill="   ")

    def test_invalid_email_raises(self):
        with pytest.raises(ValidationError):
            CandidateCreate(name="Alice", email="not-an-email", skill="Python")

    def test_invalid_status_raises(self):
        with pytest.raises(ValidationError):
            CandidateCreate(name="Alice", email="alice@example.com", skill="Python", status="promoted")


class TestStatusUpdate:
    def test_valid(self):
        s = StatusUpdate(status=Status.interview)
        assert s.status == Status.interview

    def test_invalid_status_raises(self):
        with pytest.raises(ValidationError):
            StatusUpdate(status="unknown")


class TestDocToCandidate:
    def test_with_underscore_id(self):
        doc = {"_id": "abc", "name": "Alice", "email": "alice@example.com", "skill": "Python", "status": "applied"}
        c = doc_to_candidate(doc)
        assert c.id == "abc"

    def test_with_plain_id(self):
        doc = {"id": "xyz", "name": "Bob", "email": "bob@example.com", "skill": "Go", "status": "interview"}
        c = doc_to_candidate(doc)
        assert c.id == "xyz"
