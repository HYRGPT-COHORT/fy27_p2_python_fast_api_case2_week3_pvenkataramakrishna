from decimal import Decimal
from pydantic import BaseModel, ConfigDict,Field,field_validator


class CategoryRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str

class CategoryCreate(BaseModel):
    name: str

class ProductUpdate(BaseModel):
    price :Decimal
    available_quantity: int

    @field_validator("price")
    @classmethod
    def price_positive(cls, value:Decimal)->Decimal:
        if value <= Decimal("0.00"):
            raise ValueError("Price must be greater than 0.00")
        return value

    @field_validator("available_quantity")
    @classmethod
    def available_quantity_positive(cls, value:int)->int:
        if value <= 0:
            raise ValueError("Quantity must be greather than 0")
        return value

class CategoryUpdate(BaseModel):
    name:str

    @field_validator("name")
    @classmethod
    def Validate_name(cls, value:str)-> str:
        value = value.strip()
        if not value:
            raise ValueError("Category name must conatin at least one letter.")
        return value


class ProductRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    description: str | None = None
    category_id: int
    price: Decimal
    available_quantity: int
    product_url: str | None = None

class ProductCreate(BaseModel):
    name: str
    description: str | None = None
    category_id: int
    price: Decimal
    available_quantity: int = 0
    product_url: str | None = None

