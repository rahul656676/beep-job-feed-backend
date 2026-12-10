import pytest

from jobfeed.api import create_app
from jobfeed.feed import load, search


@pytest.fixture
def client():
    app = create_app()
    app.config.update(TESTING=True)
    return app.test_client()


@pytest.mark.parametrize("url, filters", [
    ("/jobs", {}),
    ("/jobs?city=Pune&q=analyst", {"city": "Pune", "role_contains": "analyst"}),
    ("/jobs?city=BANGALORE", {"city": "Bengaluru"}),
    ("/jobs?fresher_only=false", {"fresher_only": False}),
    ("/jobs?fresher_only=0", {"fresher_only": False}),
    ("/jobs?fresher_only=TRUE", {}),
    ("/jobs?fresher_only=1", {}),
    ("/jobs?city=unknown", {"city": "unknown"}),
    ("/jobs?q=nonexistent", {"role_contains": "nonexistent"}),
])
def test_search_endpoint(client, url, filters):
    response = client.get(url)
    assert response.status_code == 200
    assert response.is_json
    assert response.get_json() == search(load(), **filters)


@pytest.mark.parametrize("value", ["", "yes", "2", "tru"])
def test_invalid_boolean_returns_json_400(client, value):
    response = client.get("/jobs", query_string={"fresher_only": value})
    assert response.status_code == 400
    assert "fresher_only" in response.get_json()["error"]


def test_health_and_json_errors(client):
    assert client.get("/health").get_json() == {"status": "ok"}
    assert client.get("/unknown").status_code == 404
    assert client.get("/unknown").is_json
    assert client.post("/jobs").status_code == 405
    assert client.post("/jobs").is_json


def test_empty_feed():
    app = create_app([])
    assert app.test_client().get("/jobs").get_json() == []
