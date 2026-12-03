def app_payload(**overrides):
    data = {
        "company_name": "Acme",
        "job_title": "Backend Developer",
        "location": "Chennai",
        "job_type": "FULL_TIME",
        "job_url": "https://acme.example/jobs/1",
        "application_date": "2026-03-01",
        "salary_range": "10-14 LPA",
        "status": "APPLIED",
        "notes": "Referred by Sam",
    }
    data.update(overrides)
    return data


def interview_payload(**overrides):
    data = {
        "interview_date": "2099-01-01T10:00:00Z",
        "interview_type": "TECHNICAL",
        "interviewer": "Priya",
        "meeting_link": "https://meet.example/abc",
        "notes": "Bring laptop",
        "result": "PENDING",
    }
    data.update(overrides)
    return data


def create_app(client, headers, **overrides):
    r = client.post("/api/applications", json=app_payload(**overrides), headers=headers)
    assert r.status_code == 201, r.text
    return r.json()
