from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from app.services.payment_client import (
    get_breaker_status,
    charge_payment,
)

router = APIRouter(
    prefix="/api/payments",
    tags=["Payments"],
)


class PaymentRequest(BaseModel):
    amount_cents: int = Field(gt=0)
    currency: str = "INR"
    token: str


@router.post("/process")
async def make_payment(request: PaymentRequest):
    try:
        result = await charge_payment(request.model_dump())
        return {
            "message": "Payment processed",
            "payment": result,
        }

    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail="Payment service unavailable",
        ) from exc


@router.get("/breaker_status")
async def breaker_status():
    return {
        "state": get_breaker_status.state.value,
        "failure_count": get_breaker_status.failure_count,
        "failure_threshold": get_breaker_status.failure_threshold,
        "try_again_in_seconds": round(
            get_breaker_status.seconds_until_retry(),
            1,
        ),
    }