from tests.helpers import create_app, interview_payload


def _create(client, headers, app_id, **overrides):
    r = client.post(f"/api/applications/{app_id}/interviews", json=interview_payload(**overrides), headers=headers)
    assert r.status_code == 201, r.text
    return r.json()


def test_create_and_list(client, auth_headers):
    app = create_app(client, auth_headers)
    created = _create(client, auth_headers, app["id"])
    assert created["interview_type"] == "TECHNICAL" and created["result"] == "PENDING"
    listed = client.get(f"/api/applications/{app['id']}/interviews", headers=auth_headers)
    assert listed.status_code == 200 and [i["id"] for i in listed.json()] == [created["id"]]


def test_update(client, auth_headers):
    app = create_app(client, auth_headers)
    iv = _create(client, auth_headers, app["id"])
    r = client.put(
        f"/api/applications/{app['id']}/interviews/{iv['id']}",
        json=interview_payload(result="PASSED", interview_type="FINAL", interviewer="Ravi"),
        headers=auth_headers,
    )
    assert r.status_code == 200
    assert r.json()["result"] == "PASSED" and r.json()["interview_type"] == "FINAL" and r.json()["interviewer"] == "Ravi"


def test_delete(client, auth_headers):
    app = create_app(client, auth_headers)
    iv = _create(client, auth_headers, app["id"])
    assert client.delete(f"/api/applications/{app['id']}/interviews/{iv['id']}", headers=auth_headers).status_code == 204
    assert client.get(f"/api/applications/{app['id']}/interviews", headers=auth_headers).json() == []


def test_short_routes_used_by_frontend(client, auth_headers):
    app = create_app(client, auth_headers)
    iv = _create(client, auth_headers, app["id"])
    assert client.put(f"/api/interviews/{iv['id']}", json=interview_payload(result="FAILED"), headers=auth_headers).json()["result"] == "FAILED"
    assert client.delete(f"/api/interviews/{iv['id']}", headers=auth_headers).status_code == 204


def test_validation(client, auth_headers):
    app = create_app(client, auth_headers)
    url = f"/api/applications/{app['id']}/interviews"
    assert client.post(url, json=interview_payload(interview_type="CASUAL"), headers=auth_headers).status_code == 422
    assert client.post(url, json=interview_payload(result="MAYBE"), headers=auth_headers).status_code == 422
    assert client.post(url, json=interview_payload(meeting_link="ftp://x"), headers=auth_headers).status_code == 422
    assert client.post(url, json=interview_payload(interview_date="nope"), headers=auth_headers).status_code == 422


def test_requires_auth_and_isolation(client, auth_headers, other_headers):
    app = create_app(client, auth_headers)
    iv = _create(client, auth_headers, app["id"])
    base = f"/api/applications/{app['id']}/interviews"
    assert client.get(base).status_code == 401
    assert client.get(base, headers=other_headers).status_code == 404
    assert client.post(base, json=interview_payload(), headers=other_headers).status_code == 404
    assert client.put(f"{base}/{iv['id']}", json=interview_payload(), headers=other_headers).status_code == 404
    assert client.delete(f"{base}/{iv['id']}", headers=other_headers).status_code == 404
    assert client.put(f"/api/interviews/{iv['id']}", json=interview_payload(), headers=other_headers).status_code == 404
    assert client.delete(f"/api/interviews/{iv['id']}", headers=other_headers).status_code == 404


def test_interview_must_belong_to_application_in_url(client, auth_headers):
    a1 = create_app(client, auth_headers)
    a2 = create_app(client, auth_headers, company_name="Other Co")
    iv = _create(client, auth_headers, a1["id"])
    assert client.delete(f"/api/applications/{a2['id']}/interviews/{iv['id']}", headers=auth_headers).status_code == 404


def test_deleting_application_removes_interviews(client, auth_headers):
    from app.models import Interview
    from tests.conftest import TestingSession

    app = create_app(client, auth_headers)
    _create(client, auth_headers, app["id"])
    client.delete(f"/api/applications/{app['id']}", headers=auth_headers)
    with TestingSession() as db:
        assert db.query(Interview).count() == 0
