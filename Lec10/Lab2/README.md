# Lec10/Lab2 - Flask API security layers

`app_secure.py` demonstrates four protection layers:

1. Secrets come from environment variables (`JWT_SECRET`, `RATELIMIT_STORAGE_URI`).
2. `Flask-Talisman` adds security headers; set `TALISMAN_FORCE_HTTPS=1` in production.
3. `Flask-Limiter` limits `POST /items` by JWT subject, falling back to client IP.
4. `@jwt_required` rejects missing, invalid and expired Bearer tokens.

## Run and test

```bash
cd Lec10/Lab2
pip install -r requirements.txt
pytest -q
python app_secure.py
```

Demo credentials: `alice / alice123`.

```bash
TOKEN=$(curl -s -X POST http://localhost:5000/auth/login \
  -H 'Content-Type: application/json' -d '{"username":"alice","password":"alice123"}' \
  | python -c "import json,sys; print(json.load(sys.stdin)['access_token'])")
curl -i -X POST http://localhost:5000/items \
  -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
  -d '{"name":"book"}'
```

Expected results: no token `401`, valid token and valid JSON `201`, invalid name `400`, and repeated requests over the configured limit `429`.
