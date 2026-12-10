"""Flask HTTP adapter for the job search function."""

from flask import Flask, jsonify, request
from werkzeug.exceptions import HTTPException

from jobfeed.feed import load, search


def create_app(jobs=None):
    """Create an app with bundled data, or injected records for testing."""
    app = Flask(__name__)
    records = load() if jobs is None else jobs

    @app.get("/jobs")
    def get_jobs():
        value = request.args.get("fresher_only", "true").strip().casefold()
        if value not in {"true", "false", "1", "0"}:
            return jsonify(error="fresher_only must be true, false, 1, or 0"), 400
        return jsonify(search(
            records,
            city=request.args.get("city"),
            role_contains=request.args.get("q"),
            fresher_only=value in {"true", "1"},
        ))

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.errorhandler(HTTPException)
    def http_error(error):
        return jsonify(error=error.description), error.code

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=8000)
