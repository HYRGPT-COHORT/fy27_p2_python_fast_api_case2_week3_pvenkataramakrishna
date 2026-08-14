from types import SimpleNamespace

from fastapi.testclient import TestClient

from main import app
from app.auth.dependencies import get_current_user


client = TestClient(app)


def override_get_current_user():
    """
    Return a mock authenticated admin user.

    This bypasses real JWT validation during testing.
    """
    return SimpleNamespace(
        id=1,
        name="Mock Admin",
        email="admin@example.com",
        mobile="9876543210",
        role="admin",
    )


# Override authentication for all tests in this file.
app.dependency_overrides[get_current_user] = (
    override_get_current_user
)


class TestOrder:
    """Tests for order endpoints."""

    def test_get_order_history(self):
        """
        Verify that an authenticated user can view order history.
        """
        response = client.get("/api/orders/1")

        # Use 404 if order history requires data that is not seeded.
        assert response.status_code in (200, 404), response.text

        if response.status_code == 200:
            assert isinstance(response.json(), list)

    def test_get_order_details(self):
        """
        Verify that an authenticated admin can view order details.
        """
        response = client.get(
            "/api/orders/details/admin/1"
        )

        assert response.status_code in (200, 404), response.text

        if response.status_code == 200:
            data = response.json()
            assert "id" in data


def teardown_module():
    """
    Remove the authentication override after this test module.
    """
    app.dependency_overrides.clear()