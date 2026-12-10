from datetime import date
from decimal import Decimal

from pydantic import BaseModel, Field


class OrderLine(BaseModel):
    sku: str = Field(min_length=1, max_length=40)
    quantity: int = Field(gt=0, le=10_000)
    unit_price: Decimal = Field(gt=0, max_digits=12, decimal_places=2)


class OrderCreate(BaseModel):
    customer: str = Field(min_length=1, max_length=120)
    currency: str = Field(pattern="^(USD|EUR|GBP)$")
    lines: list[OrderLine] = Field(min_length=1, max_length=200)


class Order(OrderCreate):
    id: int
    placed_on: date
    status: str
    total: Decimal
