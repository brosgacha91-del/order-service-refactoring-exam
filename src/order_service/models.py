from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import StrEnum


class DeliveryMethod(StrEnum):
    STANDARD = "standard"
    EXPRESS = "express"
    SAME_DAY = "same_day"
    PICKUP = "pickup"


class CustomerType(StrEnum):
    REGULAR = "regular"
    MEMBER = "member"
    VIP = "vip"


class OrderStatus(StrEnum):
    CREATED = "created"
    CANCELLED = "cancelled"
    DELIVERED = "delivered"


@dataclass(frozen=True)
class OrderRequest:
    customer_name: str
    quantity: int
    unit_price: Decimal
    delivery_method: DeliveryMethod
    customer_type: CustomerType


@dataclass(frozen=True)
class OrderQuote:
    customer_name: str
    quantity: int
    unit_price: Decimal
    delivery_method: DeliveryMethod
    customer_type: CustomerType
    subtotal: Decimal
    discount_amount: Decimal
    delivery_fee: Decimal
    total: Decimal


@dataclass(frozen=True)
class OrderRecord:
    order_id: str
    quote: OrderQuote
    status: OrderStatus
    created_at: datetime
