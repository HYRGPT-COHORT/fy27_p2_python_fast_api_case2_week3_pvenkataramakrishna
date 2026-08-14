import os
import time
from decimal import Decimal
from enum import Enum

import httpx

from app.utils.exceptions import BadRequestError


PAYMENT_SERVICE_URL = os.getenv(
    "PAYMENT_SERVICE_URL",
    "http://127.0.0.1:9000",
)


class CircuitState(str, Enum):
    CLOSED = "closed"
    OPEN = "open"
    HALF_OPEN = "half_open"


class CircuitBreaker:
    def __init__(
        self,
        failure_threshold: int = 3,
        recovery_timeout: float = 10,
    ):
        self.failure_threshold = failure_threshold
        self.recovery_timeout = recovery_timeout
        self.failure_count = 0
        self.state = CircuitState.CLOSED
        self.opened_at: float | None = None

    def allow_request(self) -> bool:
        if self.state != CircuitState.OPEN:
            return True

        if self.opened_at is None:
            return False

        elapsed = time.monotonic() - self.opened_at

        if elapsed >= self.recovery_timeout:
            self.state = CircuitState.HALF_OPEN
            return True

        return False

    def record_success(self) -> None:
        self.failure_count = 0
        self.state = CircuitState.CLOSED
        self.opened_at = None

    def record_failure(self) -> None:
        self.failure_count += 1

        if self.failure_count >= self.failure_threshold:
            self.state = CircuitState.OPEN
            self.opened_at = time.monotonic()

    def seconds_until_retry(self) -> float:
        if self.state != CircuitState.OPEN or self.opened_at is None:
            return 0.0

        elapsed = time.monotonic() - self.opened_at
        return max(0.0, self.recovery_timeout - elapsed)


breaker = CircuitBreaker()


async def charge_payment(
    amount: Decimal,
    token: str,
    currency: str = "INR",
) -> dict:
    if not breaker.allow_request():
        raise BadRequestError(
            "Payment service is temporarily unavailable. "
            "Please try again later."
        )

    amount = int(amount * 100)

    payment_data = {
        # The mock payment service expects amount
        "amount": amount,
        "currency": currency,
        "token": token,
    }

    try:
        async with httpx.AsyncClient(timeout=2.0) as client:
            response = await client.post(
                f"{PAYMENT_SERVICE_URL}/charge",
                json=payment_data,
            )

            response.raise_for_status()

    except (httpx.RequestError, httpx.HTTPStatusError) as exc:
        breaker.record_failure()

        raise BadRequestError(
            "Payment service is unavailable"
        ) from exc

    payment_result = response.json()

    # A declined payment means the service responded successfully.
    # Therefore, it should not open the circuit.
    breaker.record_success()

    return payment_result


def get_breaker_status() -> dict:
    return {
        "state": breaker.state.value,
        "failure_count": breaker.failure_count,
        "failure_threshold": breaker.failure_threshold,
        "try_again_in_seconds": round(
            breaker.seconds_until_retry(),
            1,
        ),
    }