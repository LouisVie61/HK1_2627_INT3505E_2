import os

from flask import Flask, jsonify, request
from prometheus_flask_exporter import PrometheusMetrics


def create_app():
    app = Flask(__name__)
    PrometheusMetrics(app, group_by="endpoint")

    @app.get("/healthz")
    def healthz():
        return jsonify(status="ok")

    @app.get("/items/<int:item_id>")
    def get_item(item_id):
        if item_id == 404:
            return jsonify(error="item not found"), 404
        return jsonify(id=item_id, name="book")

    @app.post("/items")
    def create_item():
        body = request.get_json(silent=True)
        name = body.get("name") if isinstance(body, dict) else None
        if not isinstance(name, str) or not 1 <= len(name) <= 64:
            return jsonify(error="name must be a string of 1 to 64 characters"), 400
        return jsonify(id=42, name=name), 201

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "5000")))
