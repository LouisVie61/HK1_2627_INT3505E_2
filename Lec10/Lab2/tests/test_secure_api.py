import jwt

from app_secure import create_app


def make_client(limit="10 per minute"):
    app = create_app({
        "TESTING": True,
        "ITEMS_RATE_LIMIT": limit,
        "RATELIMIT_STORAGE_URI": "memory://",
        "TALISMAN_FORCE_HTTPS": False,
    })
    return app.test_client()


def token(client):
    response = client.post(
        "/auth/login", json={"username": "alice", "password": "alice123"}
    )
    return response.get_json()["access_token"]


def test_missing_token_is_rejected():
    response = make_client().post("/items", json={"name": "book"})
    assert response.status_code == 401


def test_valid_token_and_input_return_201():
    client = make_client()
    response = client.post(
        "/items", json={"name": "book"},
        headers={"Authorization": f"Bearer {token(client)}"},
    )
    assert response.status_code == 201
    assert response.get_json()["name"] == "book"


def test_invalid_input_is_rejected():
    client = make_client()
    response = client.post(
        "/items", json={"name": ""},
        headers={"Authorization": f"Bearer {token(client)}"},
    )
    assert response.status_code == 400


def test_rate_limit_is_per_user():
    client = make_client("2 per minute")
    headers = {"Authorization": f"Bearer {token(client)}"}
    assert client.post("/items", json={"name": "one"}, headers=headers).status_code == 201
    assert client.post("/items", json={"name": "two"}, headers=headers).status_code == 201
    assert client.post("/items", json={"name": "three"}, headers=headers).status_code == 429


def test_expired_token_is_rejected():
    client = make_client()
    expired = jwt.encode({"sub": "alice", "exp": 1}, "dev-secret-change-me-please-32-chars", algorithm="HS256")
    response = client.post(
        "/items", json={"name": "book"},
        headers={"Authorization": f"Bearer {expired}"},
    )
    assert response.status_code == 401
