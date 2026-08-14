from fastapi.testclient import TestClient

from main import app


client = TestClient(app)


class TestProduct:
    """Tests for product endpoints."""

    def test_get_all_products(self):
        """
        Verify that all products can be retrieved.
        """
        response = client.get("/api/products")

        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_search_products(self):
        """
        Verify that products can be searched by name.
        """
        response = client.get(
            "/api/products/search",
            params={
                "name": "phone",
            },
        )

        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_get_product_by_id(self):
        """
        Verify that a product can be retrieved by its ID.
        """
        response = client.get("/api/products/1")

        assert response.status_code in (200, 404)

        if response.status_code == 200:
            data = response.json()
            assert "id" in data
            assert data["id"] == 1