from tests.helpers import app_payload, create_app


def test_requires_authentication(client):
    assert client.get("/api/applications").status_code == 401
    assert client.post("/api/applications", json=app_payload()).status_code == 401


def test_create_and_read(client, auth_headers):
    created = create_app(client, auth_headers)
    assert created["id"] and created["company_name"] == "Acme" and created["status"] == "APPLIED"
    r = client.get(f"/api/applications/{created['id']}", headers=auth_headers)
    assert r.status_code == 200 and r.json()["job_title"] == "Backend Developer"


def test_create_defaults_and_blank_optionals(client, auth_headers):
    r = client.post(
        "/api/applications",
        json={"company_name": "  Beta  ", "job_title": "QA", "application_date": "2026-01-01", "location": "  ", "notes": None},
        headers=auth_headers,
    )
    assert r.status_code == 201
    assert r.json()["company_name"] == "Beta" and r.json()["status"] == "SAVED" and r.json()["location"] is None


def test_create_validation(client, auth_headers):
    for bad in (
        {"status": "UNKNOWN"},
        {"job_type": "WEEKENDS"},
        {"company_name": ""},
        {"job_url": "javascript:alert(1)"},
        {"application_date": "not-a-date"},
    ):
        r = client.post("/api/applications", json=app_payload(**bad), headers=auth_headers)
        assert r.status_code == 422, bad


def test_update(client, auth_headers):
    created = create_app(client, auth_headers)
    r = client.put(
        f"/api/applications/{created['id']}",
        json=app_payload(status="OFFER", company_name="Acme Corp"),
        headers=auth_headers,
    )
    assert r.status_code == 200
    assert r.json()["status"] == "OFFER" and r.json()["company_name"] == "Acme Corp"


def test_delete(client, auth_headers):
    created = create_app(client, auth_headers)
    assert client.delete(f"/api/applications/{created['id']}", headers=auth_headers).status_code == 204
    assert client.get(f"/api/applications/{created['id']}", headers=auth_headers).status_code == 404
    assert client.delete(f"/api/applications/{created['id']}", headers=auth_headers).status_code == 404


def test_not_found(client, auth_headers):
    assert client.get("/api/applications/99999", headers=auth_headers).status_code == 404


def test_search_filter_and_sort(client, auth_headers):
    create_app(client, auth_headers, company_name="Google", job_title="SRE", location="Bangalore", status="SAVED", application_date="2026-01-10")
    create_app(client, auth_headers, company_name="Zoho", job_title="Developer", location="Chennai", status="APPLIED", application_date="2026-02-10")
    create_app(client, auth_headers, company_name="Freshworks", job_title="Developer", location="Chennai", status="REJECTED", application_date="2026-03-10")

    def names(**params):
        r = client.get("/api/applications", params=params, headers=auth_headers)
        assert r.status_code == 200
        return [a["company_name"] for a in r.json()["items"]]

    assert names(search="goo") == ["Google"]
    assert sorted(names(search="developer")) == ["Freshworks", "Zoho"]
    assert names(status="APPLIED") == ["Zoho"]
    assert sorted(names(location="chen")) == ["Freshworks", "Zoho"]
    assert names() == ["Freshworks", "Zoho", "Google"]  # newest first by default
    assert names(sort_order="asc") == ["Google", "Zoho", "Freshworks"]
    assert names(sort_by="company_name", sort_order="asc") == ["Freshworks", "Google", "Zoho"]


def test_search_treats_wildcards_literally(client, auth_headers):
    create_app(client, auth_headers, company_name="Acme")
    r = client.get("/api/applications", params={"search": "%"}, headers=auth_headers)
    assert r.json()["total"] == 0


def test_pagination(client, auth_headers):
    for i in range(5):
        create_app(client, auth_headers, company_name=f"Company {i}", application_date=f"2026-01-0{i + 1}")
    r = client.get("/api/applications", params={"page": 1, "page_size": 2}, headers=auth_headers).json()
    assert r["total"] == 5 and r["total_pages"] == 3 and len(r["items"]) == 2
    last = client.get("/api/applications", params={"page": 3, "page_size": 2}, headers=auth_headers).json()
    assert len(last["items"]) == 1
    beyond = client.get("/api/applications", params={"page": 9, "page_size": 2}, headers=auth_headers).json()
    assert beyond["items"] == []


def test_pagination_validation(client, auth_headers):
    assert client.get("/api/applications", params={"page": 0}, headers=auth_headers).status_code == 422
    assert client.get("/api/applications", params={"page_size": 1000}, headers=auth_headers).status_code == 422
    assert client.get("/api/applications", params={"status": "NOPE"}, headers=auth_headers).status_code == 422


def test_user_isolation(client, auth_headers, other_headers):
    mine = create_app(client, auth_headers)
    url = f"/api/applications/{mine['id']}"
    assert client.get(url, headers=other_headers).status_code == 404
    assert client.put(url, json=app_payload(company_name="Hacked"), headers=other_headers).status_code == 404
    assert client.delete(url, headers=other_headers).status_code == 404
    assert client.get("/api/applications", headers=other_headers).json()["total"] == 0
    # untouched for the owner
    assert client.get(url, headers=auth_headers).json()["company_name"] == "Acme"
