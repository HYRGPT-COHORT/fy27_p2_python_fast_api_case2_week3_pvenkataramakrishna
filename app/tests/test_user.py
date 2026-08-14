import pytest
from types import SimpleNamespace

from fastapi.testclient import TestClient

from app.auth.dependencies import get_current_user
from main import app


def override_get_current_user():
    """
    Return a mock authenticated customer.
    """
    return SimpleNamespace(
        id=1,
        name="Mock Customer",
        email="mockcustomer@example.com",
        mobile="9876543210",
        role="customer",
    )


@pytest.fixture
def client():
    """
    Create a TestClient for each test.
    """
    app.dependency_overrides[get_current_user] = (
        override_get_current_user
    )

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.pop(
            get_current_user,
            None,
        )


def create_user_payload() -> dict:
    """
    Return fixed test-user data.
    """
    return {
        "name": "Test Customer",
        "email": "testcustomer@example.com",
        "password": "Test@12345",
        "mobile": "9876543210",
        "role": "customer",
    }


class TestUser:
    """Tests for user endpoints."""

    def test_register_user(self, client):
        """
        Verify that a user can register.
        """
        payload = create_user_payload()

        response = client.post(
            "/api/users/register",
            json=payload,
        )

        assert response.status_code in (
            200,
            201,
            400,
        ), response.text

    def test_login_user(self, client):
        """
        Verify that a user can log in.
        """
        payload = create_user_payload()

        register_response = client.post(
            "/api/users/register",
            json=payload,
        )

        assert register_response.status_code in (
            200,
            201,
            400,
        ), register_response.text

        login_response = client.post(
            "/api/users/login",
            json={
                "email": payload["email"],
                "password": payload["password"],
            },
        )

        assert login_response.status_code == 200, (
            login_response.text
        )

        data = login_response.json()

        assert "access_token" in data
        assert data["token_type"].lower() == "bearer"

    def test_get_current_user(self, client):
        """
        Verify that the protected /me endpoint works.
        """
        response = client.get("/api/users/me")

        assert response.status_code == 200, response.text

        data = response.json()

        assert data["id"] == 1
        assert data["name"] == "Mock Customer"
        assert data["email"] == "mockcustomer@example.com"
        assert data["role"] == "customer"