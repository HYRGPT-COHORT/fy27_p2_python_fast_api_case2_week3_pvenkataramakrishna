from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field, field_validator


class CartAdd(BaseModel):
    product_id: int
    quantity: int

    @field_validator("quantity")
    @classmethod
    def quantity_positive(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("Quantity must be greater than 0")
        return value


class CartUpdate(BaseModel):
    quantity: int

    @field_validator("quantity")
    @classmethod
    def quantity_positive(cls, value: int) -> int:
        if value <= 0:
            raise ValueError("Quantity must be greater than 0")
        return value


class CartItemRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    product_id: int
    quantity: int


class CartLine(BaseModel):
    product_id: int
    product_name: str
    quantity: int
    price: Decimal
    line_total: Decimal


class CartSummary(BaseModel):
    user_id: int
    items: list[CartLine] = Field(default_factory=list)
    total_items: int
    grand_total: Decimal