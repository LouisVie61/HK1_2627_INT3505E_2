# Lec10/Lab3 - Prometheus + Grafana

The Flask API exposes `/metrics` using `prometheus_flask_exporter`. Prometheus scrapes it every 5 seconds. Grafana is provisioned automatically with a Prometheus datasource and a dashboard containing four panels:

- request rate;
- p95 latency;
- 5xx error rate;
- process memory.

The Prometheus rule `FlaskApiHighErrorRate` alerts when 5xx traffic exceeds 5% for 5 minutes.

## Run

```bash
cd Lec10/Lab3
docker compose up --build -d
curl http://localhost:5000/metrics
```

Open Prometheus at `http://localhost:9090` and Grafana at `http://localhost:3000`. Generate traffic and verify the dashboard:

```bash
curl http://localhost:5000/healthz
curl http://localhost:5000/items/1
curl http://localhost:5000/items/404
```

The dashboard definition is [flask-api.json](grafana/dashboards/flask-api.json); in Grafana use Dashboard → Share → Export → Save JSON/PDF/PNG to export a PNG after the stack is running.
