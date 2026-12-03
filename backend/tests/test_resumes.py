import io
import os
import zipfile
from pathlib import Path

PDF = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF\n"


def make_docx() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        zf.writestr("[Content_Types].xml", "<Types/>")
        zf.writestr("word/document.xml", "<w:document/>")
    return buf.getvalue()


def upload(client, headers, name="cv.pdf", data=PDF, content_type="application/pdf"):
    return client.post("/api/resumes", files={"file": (name, data, content_type)}, headers=headers)


def test_upload_pdf_and_docx(client, auth_headers):
    r = upload(client, auth_headers)
    assert r.status_code == 201
    body = r.json()
    assert body["filename"] == "cv.pdf" and body["file_size"] == len(PDF) and body["content_type"] == "application/pdf"
    assert "storage_key" not in body  # internal path never exposed
    d = upload(client, auth_headers, "cv.docx", make_docx(), "application/octet-stream")
    assert d.status_code == 201


def test_list_download_delete(client, auth_headers):
    rid = upload(client, auth_headers).json()["id"]
    assert [r["id"] for r in client.get("/api/resumes", headers=auth_headers).json()] == [rid]
    dl = client.get(f"/api/resumes/{rid}", headers=auth_headers)
    assert dl.status_code == 200 and dl.content == PDF
    assert "attachment" in dl.headers["content-disposition"]
    assert client.delete(f"/api/resumes/{rid}", headers=auth_headers).status_code == 204
    assert client.get(f"/api/resumes/{rid}", headers=auth_headers).status_code == 404
    assert client.get("/api/resumes", headers=auth_headers).json() == []


def test_invalid_file_type(client, auth_headers):
    assert upload(client, auth_headers, "evil.exe", b"MZ...", "application/octet-stream").status_code == 415
    assert upload(client, auth_headers, "notes.txt", b"hello", "text/plain").status_code == 415
    assert upload(client, auth_headers, "noextension", PDF).status_code == 415


def test_content_must_match_extension(client, auth_headers):
    assert upload(client, auth_headers, "fake.pdf", b"<html>not a pdf</html>").status_code == 400
    assert upload(client, auth_headers, "fake.docx", b"PK\x03\x04junk").status_code == 400


def test_empty_and_oversized_files(client, auth_headers):
    assert upload(client, auth_headers, data=b"").status_code == 400
    too_big = b"%PDF-" + b"0" * (5 * 1024 * 1024)
    assert upload(client, auth_headers, data=too_big).status_code == 413


def test_path_traversal_filename_is_neutralised(client, auth_headers):
    r = upload(client, auth_headers, "../../etc/passwd.pdf")
    assert r.status_code == 201
    assert r.json()["filename"] == "passwd.pdf"
    upload_dir = Path(os.environ["UPLOAD_DIR"]).resolve()
    stored = [p for p in upload_dir.rglob("*") if p.is_file()]
    assert stored and all(upload_dir in p.resolve().parents for p in stored)
    assert all(p.name != "passwd.pdf" for p in stored)  # disk name is server-generated


def test_unauthorized_access(client, auth_headers):
    assert client.post("/api/resumes", files={"file": ("cv.pdf", PDF, "application/pdf")}).status_code == 401
    assert client.get("/api/resumes").status_code == 401
    rid = upload(client, auth_headers).json()["id"]
    assert client.get(f"/api/resumes/{rid}").status_code == 401
    assert client.delete(f"/api/resumes/{rid}").status_code == 401


def test_user_isolation(client, auth_headers, other_headers):
    rid = upload(client, auth_headers).json()["id"]
    assert client.get("/api/resumes", headers=other_headers).json() == []
    assert client.get(f"/api/resumes/{rid}", headers=other_headers).status_code == 404
    assert client.delete(f"/api/resumes/{rid}", headers=other_headers).status_code == 404
    assert client.get(f"/api/resumes/{rid}", headers=auth_headers).status_code == 200
