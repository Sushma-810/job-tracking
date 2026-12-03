from app.auth.security import create_access_token, hash_password, verify_password

REG = {"full_name": "Asha Rao", "email": "asha@example.com", "password": "Passw0rd123"}


def test_register_success_hides_password(client):
    r = client.post("/api/auth/register", json=REG)
    assert r.status_code == 201
    body = r.json()
    assert body["email"] == "asha@example.com" and body["full_name"] == "Asha Rao"
    assert "password" not in body and "password_hash" not in body


def test_password_is_hashed_in_database(client):
    from app.models import User
    from tests.conftest import TestingSession

    client.post("/api/auth/register", json=REG)
    with TestingSession() as db:
        user = db.query(User).one()
    assert user.password_hash != REG["password"]
    assert user.password_hash.startswith("$argon2")
    assert verify_password(REG["password"], user.password_hash)
    assert not verify_password("wrong", user.password_hash)


def test_duplicate_email_rejected_case_insensitive(client):
    assert client.post("/api/auth/register", json=REG).status_code == 201
    r = client.post("/api/auth/register", json={**REG, "email": "ASHA@Example.com"})
    assert r.status_code == 409


def test_register_validation(client):
    assert client.post("/api/auth/register", json={**REG, "email": "not-an-email"}).status_code == 422
    assert client.post("/api/auth/register", json={**REG, "password": "short1"}).status_code == 422
    assert client.post("/api/auth/register", json={**REG, "password": "onlyletters"}).status_code == 422
    assert client.post("/api/auth/register", json={**REG, "full_name": " "}).status_code == 422


def test_validation_errors_do_not_echo_password(client):
    r = client.post("/api/auth/register", json={**REG, "password": "short1"})
    assert "short1" not in r.text


def test_login_success(client):
    client.post("/api/auth/register", json=REG)
    r = client.post("/api/auth/login", json={"email": "asha@example.com", "password": REG["password"]})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer" and r.json()["access_token"]


def test_login_invalid_password_and_unknown_user(client):
    client.post("/api/auth/register", json=REG)
    bad = client.post("/api/auth/login", json={"email": "asha@example.com", "password": "Wrong12345"})
    unknown = client.post("/api/auth/login", json={"email": "nobody@example.com", "password": "Wrong12345"})
    assert bad.status_code == 401 and unknown.status_code == 401
    assert bad.json() == unknown.json()  # same message: no account enumeration


def test_me_requires_token(client):
    assert client.get("/api/users/me").status_code == 401


def test_me_with_valid_token(client, auth_headers):
    r = client.get("/api/users/me", headers=auth_headers)
    assert r.status_code == 200 and r.json()["email"] == "user@example.com"
    assert "password_hash" not in r.json()


def test_invalid_and_expired_tokens_rejected(client, auth_headers):
    assert client.get("/api/users/me", headers={"Authorization": "Bearer garbage"}).status_code == 401
    expired = create_access_token(1, expires_minutes=-5)
    assert client.get("/api/users/me", headers={"Authorization": f"Bearer {expired}"}).status_code == 401


def test_token_for_deleted_user_rejected(client):
    token = create_access_token(9999)
    assert client.get("/api/users/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401


def test_hash_password_is_salted():
    assert hash_password("Passw0rd123") != hash_password("Passw0rd123")
