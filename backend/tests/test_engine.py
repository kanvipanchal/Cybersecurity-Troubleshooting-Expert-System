import pytest
from fastapi.testclient import TestClient

from app.engine import InferenceEngine
from app.knowledge_base import KnowledgeBase
from app.main import app
from app.store import load_incidents

engine = InferenceEngine(KnowledgeBase())
GOALS = ["brute_force_attack", "credential_compromise", "c2_beaconing", "malware_infection", "privilege_escalation"]
EXPECTED = {
    "INC-001": {"brute_force_attack", "credential_compromise"},
    "INC-002": {"c2_beaconing", "malware_infection"},
    "INC-003": {"privilege_escalation"},
    "INC-004": set(),
}


@pytest.mark.parametrize("incident_id", EXPECTED)
def test_expected_diagnoses(incident_id):
    logs = load_incidents()[incident_id]["logs"]
    proven = {g for g in GOALS if engine.diagnose(g, logs)["proven"]}
    assert proven == EXPECTED[incident_id]


def test_trace_and_remediation():
    r = engine.diagnose("malware_infection", load_incidents()["INC-002"]["logs"])
    assert r["rule_applied"] == "R4" and r["remediation"] and r["evidence_event_ids"]
    assert r["trace"][0]["kind"] == "GOAL"


def test_api():
    c = TestClient(app)
    assert c.get("/api/health").json()["status"] == "ok"
    assert c.post("/api/diagnose", json={"incident_id": "INC-003", "goal": "privilege_escalation"}).json()["proven"]
    assert c.post("/api/diagnose", json={"incident_id": "INC-002", "goal": "c2_beaconing"}).json()["proven"]
    assert c.post("/api/diagnose", json={"incident_id": "../etc", "goal": "x"}).status_code == 422
    assert c.post("/api/diagnose", json={"incident_id": "INC-001", "goal": "nope"}).status_code == 400
