# Lec10 - Bài 2: Bảo vệ Flask API

## Mục tiêu

Mở rộng API CRUD từ Buổi 6 bằng bốn lớp bảo vệ: quản lý secret, security headers, rate limiting và xác thực JWT. Code chính nằm trong `app_secure.py`.

## Bốn lớp protection

1. **Secret qua biến môi trường:** `JWT_SECRET`, `JWT_TTL_SECONDS` và `RATELIMIT_STORAGE_URI` không cần hard-code khi chạy production.
2. **Flask-Talisman:** thêm các HTTP security headers. Bật `TALISMAN_FORCE_HTTPS=1` khi chạy sau HTTPS ở production.
3. **Flask-Limiter:** giới hạn request tới `POST /items` theo JWT subject; request không có token được phân biệt theo IP.
4. **JWT:** `POST /items` bắt buộc Bearer token hợp lệ, chưa hết hạn và có claim `sub`.

Ngoài ra, input `name` được validate là chuỗi từ 1 đến 64 ký tự; dữ liệu không hợp lệ trả `400`.

## Chạy test

```bash
cd Lec10/Lab2
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
pytest -q
python app_secure.py
```

API chạy tại `http://localhost:5000`.

## Kiểm tra bằng curl

Tài khoản demo là `alice / alice123`.

```bash
TOKEN=$(curl -s -X POST http://localhost:5000/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"username":"alice","password":"alice123"}' \
  | python -c "import json,sys; print(json.load(sys.stdin)['access_token'])")

curl -i -X POST http://localhost:5000/items \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"name":"book"}'
```

## Bốn trường hợp cần chứng minh

| Trường hợp | Request | Kết quả mong đợi |
|---|---|---|
| Không có token | `POST /items` không có `Authorization` | `401` |
| Token hợp lệ + input hợp lệ | Bearer token và `{"name":"book"}` | `201` |
| Input không hợp lệ | Bearer token và `{"name":""}` | `400` |
| Vượt rate limit | Gửi quá số request cho phép | `429` |

Mặc định giới hạn là `10 per minute`, có thể đổi bằng biến môi trường `ITEMS_RATE_LIMIT`. Khi cần test nhanh, có thể đặt `ITEMS_RATE_LIMIT="2 per minute"`.

## Checklist nộp bài

- [ ] Chạy được `pytest -q`.
- [ ] Có bằng chứng curl cho đủ 4 mã `401`, `201`, `400`, `429`.
- [ ] Không đưa JWT secret production vào source code.
- [ ] Có security headers từ Talisman.
- [ ] Có validate input cho endpoint tạo item.
