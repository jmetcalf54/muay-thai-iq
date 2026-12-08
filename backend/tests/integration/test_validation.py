from fastapi.testclient import TestClient

from app.main import create_app


def test_standard_http_validation() -> None:
    app = create_app()

    # A test-only route exercises framework validation without expanding the API.
    @app.get("/validation-example")
    def validation_example(count: int) -> dict[str, int]:
        return {"count": count}

    with TestClient(app) as client:
        assert client.get("/validation-example?count=2").json() == {"count": 2}
        response = client.get("/validation-example?count=invalid")

    assert response.status_code == 422
    assert response.headers["content-type"] == "application/json"
    error = response.json()["detail"][0]
    assert error["loc"] == ["query", "count"]
    assert error["type"] == "int_parsing"
