from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator

VALID_PAYMENTS = {"CARD", "UPI", "NETBANKING", "COD"}


class CheckoutRequest(BaseModel):
    user_id: int
    payment_method: str
    payment_token:str = Field(min_length=1)
    currency:str = "INR"

    @field_validator("payment_method")
    @classmethod
    def payment_valid(cls, value: str) -> str:
        if value.upper() not in VALID_PAYMENTS:
            raise ValueError(f"Payment method must be one of {sorted(VALID_PAYMENTS)}")
        return value.upper()


class OrderDetailRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    product_id: int
    quantity: int
    price: Decimal


class OrderRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    order_date: datetime
    payment_method: str
    total_amount: Decimal


class OrderWithDetails(OrderRead):
    details: list[OrderDetailRead] = Field(default_factory=list)