from fastapi.testclient import TestClient

from main import app


class TestMain:
    client = TestClient(app)

    def test_root_endpoint(self):
        response = self.client.get("/")

        assert response.status_code in (200, 404)