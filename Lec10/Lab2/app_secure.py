import os
import time
from functools import wraps

import jwt
from flask import Flask, g, jsonify, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_talisman import Talisman

JWT_SECRET = os.getenv("JWT_SECRET", "dev-secret-change-me-please-32-chars")
JWT_ALGORITHM = "HS256"
JWT_TTL = int(os.getenv("JWT_TTL_SECONDS", "1800"))
RATE_LIMIT = os.getenv("ITEMS_RATE_LIMIT", "10 per minute")


def error(message: str, status: int):
    return jsonify(error=message), status


def create_token(subject: str) -> str:
    now = int(time.time())
    return jwt.encode(
        {"sub": subject, "iat": now, "exp": now + JWT_TTL},
        JWT_SECRET,
        algorithm=JWT_ALGORITHM,
    )


def jwt_required(handler):
    @wraps(handler)
    def wrapped(*args, **kwargs):
        authorization = request.headers.get("Authorization", "")
        if not authorization.startswith("Bearer "):
            return error("missing or invalid Authorization header", 401)
        try:
            claims = jwt.decode(
                authorization[7:], JWT_SECRET, algorithms=[JWT_ALGORITHM]
            )
            g.user = claims["sub"]
        except (jwt.PyJWTError, KeyError):
            return error("invalid or expired token", 401)
        return handler(*args, **kwargs)

    return wrapped


def rate_limit_key():
    authorization = request.headers.get("Authorization", "")
    if authorization.startswith("Bearer "):
        try:
            claims = jwt.decode(
                authorization[7:], JWT_SECRET, algorithms=[JWT_ALGORITHM],
                options={"verify_exp": False},
            )
            if claims.get("sub"):
                return f"user:{claims['sub']}"
        except jwt.PyJWTError:
            pass
    return f"ip:{get_remote_address()}"


def create_app(test_config=None):
    app = Flask(__name__)
    app.config.update(
        JWT_SECRET=JWT_SECRET,
        RATELIMIT_STORAGE_URI=os.getenv("RATELIMIT_STORAGE_URI", "memory://"),
        RATELIMIT_HEADERS_ENABLED=True,
        TALISMAN_FORCE_HTTPS=os.getenv("TALISMAN_FORCE_HTTPS", "0") == "1",
        ITEMS_RATE_LIMIT=RATE_LIMIT,
    )
    if test_config:
        app.config.update(test_config)

    Talisman(
        app,
        force_https=app.config["TALISMAN_FORCE_HTTPS"],
        content_security_policy={"default-src": "'self'"},
    )
    limiter = Limiter(
        key_func=rate_limit_key,
        app=app,
        storage_uri=app.config["RATELIMIT_STORAGE_URI"],
        headers_enabled=True,
    )

    @app.post("/auth/login")
    @limiter.limit("10 per minute")
    def login():
        body = request.get_json(silent=True)
        if not isinstance(body, dict) or not isinstance(body.get("username"), str):
            return error("username is required", 400)
        # Demo authentication for the lab. A real application must query a DB.
        if body["username"] != "alice" or body.get("password") != "alice123":
            return error("invalid credentials", 401)
        return jsonify(access_token=create_token("alice"), token_type="Bearer")

    @app.post("/items")
    @limiter.limit(lambda: app.config["ITEMS_RATE_LIMIT"])
    @jwt_required
    def create_item():
        body = request.get_json(silent=True)
        name = body.get("name") if isinstance(body, dict) else None
        if not isinstance(name, str) or not 1 <= len(name) <= 64:
            return error("name must be a string of 1 to 64 characters", 400)
        return jsonify(id=42, name=name), 201

    @app.get("/healthz")
    def healthz():
        return jsonify(status="ok")

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
