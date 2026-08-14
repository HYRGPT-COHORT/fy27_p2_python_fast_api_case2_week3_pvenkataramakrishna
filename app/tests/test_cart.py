import pytest
from fastapi.testclient import TestClient

from main import app

# Create a test client for sending requests to the FastAPI application.
client = TestClient(app)

class TestCart:
    """Test cases for cart-related API endpoints."""
    def test_view_cart(self):
        response = client.get("/api/cart/1")

        assert response.status_code in (200, 404)

        if response.status_code == 200:
            assert isinstance(response.json(), list)