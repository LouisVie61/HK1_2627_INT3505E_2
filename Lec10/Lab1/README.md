# Lec10 - Bài 1: Dockerfile và GitHub Actions

## Mục tiêu

Đóng gói một Flask API bằng Docker và xây dựng workflow GitHub Actions để:

1. Chạy test tự động.
2. Build Docker image.
3. Push image lên GitHub Container Registry (GHCR) với tag bằng Git SHA.
4. SSH vào VM Ubuntu và triển khai image mới.

Ứng dụng mẫu cung cấp endpoint `GET /healthz`, trả về HTTP `200` và JSON `{"status":"ok"}`.

## Cấu trúc chính

- `app.py`: Flask API.
- `Dockerfile`: multi-stage build, chạy bằng user không có quyền root.
- `.github/workflows/ci.yml`: test, build/push image và deploy.
- `deploy.sh`: script chạy container trên VM.
- `tests/test_health.py`: test endpoint health check.

## Chạy và kiểm tra local

```bash
cd Lec10/Lab1
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
pytest -q
python app.py
curl http://localhost:8000/healthz
```

Kết quả mong đợi:

```json
{"status":"ok"}
```

## Build và chạy Docker

```bash
docker build -t flask-api:local .
docker run --rm -p 8000:8000 flask-api:local
curl http://localhost:8000/healthz
```

Image dùng `gunicorn`, expose port `8000` và có Docker `HEALTHCHECK` gọi `/healthz`.

## GitHub Actions và tag image

Workflow chỉ chạy khi push lên nhánh `main`. Image được đặt theo mẫu:

```text
ghcr.io/<github-owner>/<repository>:<github.sha>
```

Tag bằng `github.sha` giúp mỗi lần deploy trỏ tới đúng phiên bản source, tránh nhầm lẫn giữa các image có cùng tag như `latest`.

Để job deploy hoạt động, repository cần các secrets:

- `PROD_HOST`: địa chỉ VM Ubuntu.
- `PROD_USER`: user SSH trên VM.
- `SSH_KEY`: private key dùng để SSH.

VM cần cài Docker; user deploy cần quyền chạy Docker và quyền pull package private trên GHCR nếu image không public. File workflow cần được nộp tại `.github/workflows/ci.yml`.

## Checklist nộp bài

- [ ] Có `Dockerfile` build được image.
- [ ] `pytest -q` chạy thành công.
- [ ] `docker run` truy cập được `/healthz`.
- [ ] Workflow nằm trong `.github/workflows/`.
- [ ] Image được push lên GHCR với tag Git SHA.
- [ ] Có log deploy thành công trên VM Ubuntu.
