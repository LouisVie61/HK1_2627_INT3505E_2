from app import create_app


def test_health_and_metrics_are_exposed():
    client = create_app().test_client()
    assert client.get("/healthz").status_code == 200
    metrics = client.get("/metrics")
    assert metrics.status_code == 200
    assert b"flask_http_request_total" in metrics.data


def test_request_metrics_include_success_and_error_traffic():
    client = create_app().test_client()
    assert client.get("/items/1").status_code == 200
    assert client.get("/items/404").status_code == 404
    body = client.get("/metrics").data
    assert b"flask_http_request_duration_seconds" in body
