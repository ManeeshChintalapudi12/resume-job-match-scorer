"""API tests for the FastAPI app, using FastAPI's TestClient."""

from fastapi.testclient import TestClient

from app.main import app
from tests.test_scorer import JOB_DESCRIPTION, RESUME

client = TestClient(app)


def test_health():
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert body["skills_in_taxonomy"] > 50


def test_index_serves_ui():
    resp = client.get("/")
    assert resp.status_code == 200
    assert "Resume" in resp.text and "Score my resume" in resp.text


def test_skills_endpoint():
    resp = client.get("/skills")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_skills"] > 50
    assert "C#" in body["categories"]["Languages"]
    assert "RAG" in body["categories"]["AI & Data"]


def test_score_happy_path():
    resp = client.post(
        "/score",
        json={"resume_text": RESUME, "job_description": JOB_DESCRIPTION},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert 0 <= body["overall_score"] <= 100
    assert body["verdict"] in {"Strong match", "Good match", "Partial match", "Weak match"}
    matched = {s["skill"] for s in body["matched_skills"]}
    assert "C#" in matched and "FastAPI" in matched
    missing = {s["skill"] for s in body["missing_skills"]}
    assert "Kubernetes" in missing
    assert len(body["sections"]) == 6
    assert body["tips"]


def test_score_whitespace_only_resume_is_422():
    resp = client.post(
        "/score",
        json={"resume_text": "     \n\t  ", "job_description": JOB_DESCRIPTION},
    )
    assert resp.status_code == 422


def test_score_short_resume_is_422():
    resp = client.post(
        "/score",
        json={"resume_text": "I write code.", "job_description": JOB_DESCRIPTION},
    )
    assert resp.status_code == 422


def test_score_short_job_description_is_422():
    resp = client.post(
        "/score",
        json={"resume_text": RESUME, "job_description": "Hiring now!"},
    )
    assert resp.status_code == 422


def test_score_missing_field_is_422():
    resp = client.post("/score", json={"resume_text": RESUME})
    assert resp.status_code == 422


def test_score_empty_body_is_422():
    resp = client.post("/score", json={})
    assert resp.status_code == 422
