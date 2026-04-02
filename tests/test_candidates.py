import pytest


VALID_PAYLOAD = {"name": "Alice", "email": "alice@example.com", "skill": "Python"}


# ── POST /candidates ──────────────────────────────────────────────────────────

class TestCreateCandidate:
    def test_creates_and_returns_candidate(self, client):
        res = client.post("/candidates", json=VALID_PAYLOAD)
        assert res.status_code == 201
        body = res.json()
        assert body["name"] == "Alice"
        assert body["email"] == "alice@example.com"
        assert body["skill"] == "Python"
        assert body["status"] == "applied"
        assert "id" in body

    def test_default_status_is_applied(self, client):
        res = client.post("/candidates", json=VALID_PAYLOAD)
        assert res.json()["status"] == "applied"

    def test_explicit_status(self, client):
        res = client.post("/candidates", json={**VALID_PAYLOAD, "status": "interview"})
        assert res.status_code == 201
        assert res.json()["status"] == "interview"

    def test_duplicate_email_returns_409(self, client):
        client.post("/candidates", json=VALID_PAYLOAD)
        res = client.post("/candidates", json=VALID_PAYLOAD)
        assert res.status_code == 409
        assert "already exists" in res.json()["detail"]

    def test_missing_name_returns_422(self, client):
        res = client.post("/candidates", json={"email": "alice@example.com", "skill": "Python"})
        assert res.status_code == 422

    def test_missing_skill_returns_422(self, client):
        res = client.post("/candidates", json={"name": "Alice", "email": "alice@example.com"})
        assert res.status_code == 422

    def test_invalid_email_returns_422(self, client):
        res = client.post("/candidates", json={"name": "Alice", "email": "bad", "skill": "Python"})
        assert res.status_code == 422

    def test_empty_name_returns_422(self, client):
        res = client.post("/candidates", json={"name": "  ", "email": "alice@example.com", "skill": "Python"})
        assert res.status_code == 422

    def test_empty_skill_returns_422(self, client):
        res = client.post("/candidates", json={"name": "Alice", "email": "alice@example.com", "skill": "  "})
        assert res.status_code == 422

    def test_invalid_status_returns_422(self, client):
        res = client.post("/candidates", json={**VALID_PAYLOAD, "status": "promoted"})
        assert res.status_code == 422


# ── GET /candidates ───────────────────────────────────────────────────────────

class TestGetCandidates:
    def test_empty_list(self, client):
        res = client.get("/candidates")
        assert res.status_code == 200
        assert res.json() == []

    def test_returns_all_candidates(self, client):
        client.post("/candidates", json=VALID_PAYLOAD)
        client.post("/candidates", json={"name": "Bob", "email": "bob@example.com", "skill": "Go"})
        res = client.get("/candidates")
        assert res.status_code == 200
        assert len(res.json()) == 2

    def test_filter_by_status(self, client):
        client.post("/candidates", json=VALID_PAYLOAD)
        bob = client.post("/candidates", json={"name": "Bob", "email": "bob@example.com", "skill": "Go"}).json()
        client.put(f"/candidates/{bob['id']}/status", json={"status": "interview"})

        res = client.get("/candidates?status=interview")
        assert res.status_code == 200
        names = [c["name"] for c in res.json()]
        assert names == ["Bob"]

    def test_filter_returns_empty_when_no_match(self, client):
        client.post("/candidates", json=VALID_PAYLOAD)
        res = client.get("/candidates?status=selected")
        assert res.status_code == 200
        assert res.json() == []

    def test_invalid_status_filter_returns_422(self, client):
        res = client.get("/candidates?status=promoted")
        assert res.status_code == 422


# ── PUT /candidates/{id}/status ───────────────────────────────────────────────

class TestUpdateStatus:
    def test_updates_status(self, client):
        candidate = client.post("/candidates", json=VALID_PAYLOAD).json()
        res = client.put(f"/candidates/{candidate['id']}/status", json={"status": "selected"})
        assert res.status_code == 200
        assert res.json()["status"] == "selected"

    def test_all_valid_status_transitions(self, client):
        for status in ("applied", "interview", "selected", "rejected"):
            client.post("/candidates", json={**VALID_PAYLOAD, "email": f"{status}@example.com"})

        candidates = client.get("/candidates").json()
        for candidate, status in zip(candidates, ("applied", "interview", "selected", "rejected")):
            res = client.put(f"/candidates/{candidate['id']}/status", json={"status": status})
            assert res.status_code == 200

    def test_unknown_id_returns_404(self, client):
        res = client.put("/candidates/nonexistent-id/status", json={"status": "selected"})
        assert res.status_code == 404
        assert "not found" in res.json()["detail"]

    def test_invalid_status_returns_422(self, client):
        candidate = client.post("/candidates", json=VALID_PAYLOAD).json()
        res = client.put(f"/candidates/{candidate['id']}/status", json={"status": "promoted"})
        assert res.status_code == 422

    def test_missing_status_field_returns_422(self, client):
        candidate = client.post("/candidates", json=VALID_PAYLOAD).json()
        res = client.put(f"/candidates/{candidate['id']}/status", json={})
        assert res.status_code == 422
