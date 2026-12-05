# Lec10 - Bài 3: Prometheus và Grafana

## Mục tiêu

Instrument Flask API bằng `prometheus_flask_exporter`, để Prometheus scrape metric thật và hiển thị trên Grafana. Bài gồm dashboard 4 panel, một alert rule và ảnh PNG dashboard.

## Thành phần

- `app.py`: Flask API và endpoint metric `/metrics`.
- `docker-compose.yml`: chạy API, Prometheus và Grafana trên cùng network.
- `prometheus/prometheus.yml`: cấu hình scrape API mỗi 5 giây.
- `prometheus/rules.yml`: alert `FlaskApiHighErrorRate`.
- `grafana/dashboards/flask-api.json`: dashboard được provision tự động.
- `grafana/dashboard-preview.png`: ảnh PNG dashboard để nộp bài.

## Khởi động

```bash
cd Lec10/Lab3
docker compose up --build -d
```

Kiểm tra API và metric:

```bash
curl http://localhost:5000/healthz
curl http://localhost:5000/metrics
```

Mở các giao diện:

- API: `http://localhost:5000`
- Prometheus: `http://localhost:9090`
- Grafana: `http://localhost:3000`

Dashboard được nạp tự động với datasource Prometheus. Grafana trong bài demo cho phép anonymous Viewer; không dùng cấu hình này cho production.

## Bốn panel Grafana

1. **Request rate:** số request mỗi giây.
2. **p95 latency:** phân vị 95 của thời gian xử lý request.
3. **5xx error rate:** tỷ lệ response lỗi server.
4. **Process memory:** bộ nhớ resident của process Flask.

## Tạo traffic để kiểm tra

```bash
curl http://localhost:5000/healthz
curl http://localhost:5000/items/1
curl http://localhost:5000/items/404
```

Lặp lại các request trong khoảng 1–2 phút, sau đó refresh dashboard. Request `/items/404` tạo traffic `404`; để kiểm tra alert 5xx cần tạo request gây lỗi server hoặc dùng môi trường test phù hợp. Alert `FlaskApiHighErrorRate` được cấu hình khi tỷ lệ 5xx vượt 5% trong 5 phút.

## Xuất ảnh dashboard

Trong Grafana chọn dashboard **Flask API observability**, sau đó dùng **Dashboard → Share → Export → Save PNG**. Lưu ảnh vào `grafana/dashboard-preview.png` để nộp cùng bài.

## Dừng hệ thống

```bash
docker compose down
```

## Checklist nộp bài

- [ ] `/metrics` trả về metric Prometheus.
- [ ] Prometheus scrape được target API.
- [ ] Dashboard có đủ 4 panel RED/monitoring theo yêu cầu.
- [ ] Có alert rule `FlaskApiHighErrorRate`.
- [ ] Có ảnh PNG dashboard.
- [ ] Có thể khởi động toàn bộ stack bằng `docker compose up --build -d`.
