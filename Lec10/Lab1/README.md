# Lec10/Lab1 - CI/CD cho Flask API trên VM Ubuntu

Ứng dụng có `GET /healthz` và trả HTTP 200 với JSON `{"status":"ok"}`.

## Chạy local

```bash
cd Lec10/Lab1
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pytest -q
python app.py
curl http://localhost:8000/healthz
```

## Chạy bằng Docker

```bash
docker build -t flask-api:local .
docker run --rm -p 8000:8000 flask-api:local
```

Workflow `.github/workflows/ci.yml` chạy test, build/push image lên GHCR theo commit SHA, rồi SSH vào VM để chạy `deploy.sh`. Cần tạo các GitHub Actions secrets `PROD_HOST`, `PROD_USER`, `SSH_KEY`; user trên VM cần quyền Docker và quyền đọc package GHCR.
