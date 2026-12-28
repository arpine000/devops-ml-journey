# tests/test_api.py  (uses the real processed file; Stretch goal removes that dependency)
from fastapi.testclient import TestClient

from app.main import app


def test_health_and_churn_rate():
    with TestClient(app) as client:          # "with" runs the lifespan startup, like WebApplicationFactory
        assert client.get("/health").json() == {"status": "ok", "rows": 7043}
        body = client.get("/churn-rate", params={"by": "Contract"}).json()
        assert body["rates"]["Month-to-month"] > body["rates"]["Two year"]


def test_unknown_column_is_422():
    with TestClient(app) as client:
        assert client.get("/churn-rate", params={"by": "gender"}).status_code == 422