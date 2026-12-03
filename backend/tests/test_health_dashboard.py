from app.database import get_db
from app.main import app
from tests.helpers import create_app, interview_payload


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json() == {"status": "healthy", "service": "jobtrack-backend"}


def test_database_health_ok(client):
    r = client.get("/api/health/db")
    assert r.status_code == 200 and r.json()["database"] == "connected"


def test_database_health_failure_returns_503_without_details(client):
    class BrokenSession:
        def execute(self, *args, **kwargs):
            raise RuntimeError("secret connection details")

    original = app.dependency_overrides[get_db]

    def broken():
        yield BrokenSession()

    app.dependency_overrides[get_db] = broken
    try:
        r = client.get("/api/health/db")
    finally:
        app.dependency_overrides[get_db] = original
    assert r.status_code == 503
    assert r.json()["status"] == "unhealthy"
    assert "secret" not in r.text


def test_swagger_and_openapi_available(client):
    assert client.get("/docs").status_code == 200
    assert client.get("/openapi.json").status_code == 200


def test_dashboard_requires_auth(client):
    assert client.get("/api/dashboard/stats").status_code == 401


def test_dashboard_stats(client, auth_headers, other_headers):
    a1 = create_app(client, auth_headers, status="SAVED")
    create_app(client, auth_headers, status="APPLIED")
    create_app(client, auth_headers, status="APPLIED")
    create_app(client, auth_headers, status="OFFER")
    create_app(client, other_headers, status="REJECTED")  # must not be counted
    client.post(f"/api/applications/{a1['id']}/interviews", json=interview_payload(), headers=auth_headers)
    client.post(
        f"/api/applications/{a1['id']}/interviews",
        json=interview_payload(interview_date="2001-01-01T10:00:00Z"),  # in the past
        headers=auth_headers,
    )

    r = client.get("/api/dashboard/stats", headers=auth_headers)
    assert r.status_code == 200
    body = r.json()
    assert body["total_applications"] == 4
    assert body["by_status"]["SAVED"] == 1 and body["by_status"]["APPLIED"] == 2
    assert body["by_status"]["OFFER"] == 1 and body["by_status"]["REJECTED"] == 0
    assert set(body["by_status"]) == {"SAVED", "APPLIED", "SCREENING", "INTERVIEW", "OFFER", "REJECTED", "ACCEPTED"}
    assert len(body["recent_applications"]) == 4
    assert len(body["upcoming_interviews"]) == 1
    assert body["upcoming_interviews"][0]["company_name"] == "Acme"
