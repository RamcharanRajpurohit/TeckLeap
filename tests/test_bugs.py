"""
Regression tests for known bugs. Each test is named after the bug it covers.
Run before fixes → all should FAIL. Run after fixes → all should PASS.
"""
import pytest

ALICE = {"name": "Alice", "email": "alice@example.com", "skill": "Python"}


# ── BUG 1: Email case-sensitivity — duplicate check is bypassed ───────────────

class TestBug1EmailCaseSensitivity:
    def test_uppercase_email_is_treated_as_duplicate(self, client):
        """POST with ALICE@... then alice@... must return 409."""
        client.post("/candidates", json={**ALICE, "email": "ALICE@EXAMPLE.COM"})
        res = client.post("/candidates", json=ALICE)
        assert res.status_code == 409, (
            "BUG 1: uppercase variant slipped past the duplicate check"
        )

    def test_mixed_case_email_is_treated_as_duplicate(self, client):
        """Alice@Example.Com must collide with alice@example.com."""
        client.post("/candidates", json=ALICE)
        res = client.post("/candidates", json={**ALICE, "email": "Alice@Example.Com"})
        assert res.status_code == 409, (
            "BUG 1: mixed-case variant slipped past the duplicate check"
        )

    def test_email_stored_in_lowercase(self, client):
        """Email must be stored normalised (lowercase) regardless of input casing."""
        client.post("/candidates", json={**ALICE, "email": "ALICE@EXAMPLE.COM"})
        candidates = client.get("/candidates").json()
        assert candidates[0]["email"] == "alice@example.com", (
            "BUG 1: email stored as-is instead of normalised to lowercase"
        )


# ── BUG 2: model_dump() stores enum objects, not strings ─────────────────────

class TestBug2EnumSerialization:
    def test_status_in_response_is_string_not_enum(self, client):
        """The JSON response must contain a plain string, not an enum repr."""
        res = client.post("/candidates", json=ALICE)
        status = res.json()["status"]
        assert isinstance(status, str), f"BUG 2: status is {type(status)}, expected str"
        assert status == "applied"

    def test_status_filter_works_after_create(self, client):
        """Filtering by status must work even without an explicit status update."""
        client.post("/candidates", json=ALICE)
        res = client.get("/candidates?status=applied")
        assert len(res.json()) == 1, (
            "BUG 2: status stored as enum breaks string-based filter"
        )


# ── BUG 6: Inconsistent status type after PUT (enum on create, string on update)

class TestBug6InconsistentStatusType:
    def test_status_filter_works_after_update(self, client):
        """After a PUT, the GET filter must still find the candidate."""
        c = client.post("/candidates", json=ALICE).json()
        client.put(f"/candidates/{c['id']}/status", json={"status": "interview"})

        res = client.get("/candidates?status=interview")
        assert len(res.json()) == 1, (
            "BUG 6: status stored inconsistently (enum vs string) breaks filter after PUT"
        )

    def test_original_status_no_longer_matches_after_update(self, client):
        """After PUT to interview, filtering by 'applied' must return 0 results."""
        c = client.post("/candidates", json=ALICE).json()
        client.put(f"/candidates/{c['id']}/status", json={"status": "interview"})

        res = client.get("/candidates?status=applied")
        assert len(res.json()) == 0, (
            "BUG 6: old status still matches after update due to type mismatch"
        )
