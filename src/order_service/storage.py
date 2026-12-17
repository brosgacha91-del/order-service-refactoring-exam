import json
from datetime import datetime, timezone
from decimal import Decimal
from pathlib import Path
from uuid import uuid4

from order_service.models import (
    CustomerType,
    DeliveryMethod,
    OrderQuote,
    OrderRecord,
    OrderStatus,
)


class JsonOrderRepository:
    def __init__(self, path: Path) -> None:
        self.path = path

    def add(self, quote: OrderQuote) -> OrderRecord:
        record = OrderRecord(
            order_id=uuid4().hex[:8],
            quote=quote,
            status=OrderStatus.CREATED,
            created_at=datetime.now(timezone.utc),
        )
        orders = self.list_orders()
        orders.append(record)
        self._write(self.path, orders)
        return record

    def list_orders(self) -> list[OrderRecord]:
        if not self.path.exists():
            return []
        with self.path.open(encoding="utf-8") as file:
            data = json.load(file)
        return [self._from_dict(item) for item in data]

    def cancel(self, order_id: str) -> OrderRecord:
        orders = self.list_orders()
        for index, record in enumerate(orders):
            if record.order_id == order_id:
                if record.status is not OrderStatus.CREATED:
                    raise ValueError(f"Order {order_id} cannot be cancelled")
                cancelled = OrderRecord(
                    order_id=record.order_id,
                    quote=record.quote,
                    status=OrderStatus.CANCELLED,
                    created_at=record.created_at,
                )
                orders[index] = cancelled
                self._write(self.path, orders)
                return cancelled
        raise LookupError(f"Order {order_id} was not found")

    def export(self, destination: Path) -> None:
        self._write(destination, self.list_orders())

    @staticmethod
    def _write(path: Path, orders: list[OrderRecord]) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8") as file:
            json.dump(
                [JsonOrderRepository._to_dict(order) for order in orders],
                file,
                indent=2,
            )

    @staticmethod
    def _to_dict(record: OrderRecord) -> dict[str, str | int]:
        quote = record.quote
        return {
            "id": record.order_id,
            "customer": quote.customer_name,
            "quantity": quote.quantity,
            "price": str(quote.unit_price),
            "delivery": quote.delivery_method.value,
            "customer_type": quote.customer_type.value,
            "subtotal": str(quote.subtotal),
            "discount": str(quote.discount_amount),
            "delivery_cost": str(quote.delivery_fee),
            "total": str(quote.total),
            "status": record.status.value,
            "created_at": record.created_at.isoformat(),
        }

    @staticmethod
    def _from_dict(data: dict[str, str | int]) -> OrderRecord:
        quote = OrderQuote(
            customer_name=str(data["customer"]),
            quantity=int(data["quantity"]),
            unit_price=Decimal(str(data["price"])),
            delivery_method=DeliveryMethod(str(data["delivery"])),
            customer_type=CustomerType(str(data["customer_type"])),
            subtotal=Decimal(str(data["subtotal"])),
            discount_amount=Decimal(str(data["discount"])),
            delivery_fee=Decimal(str(data["delivery_cost"])),
            total=Decimal(str(data["total"])),
        )
        return OrderRecord(
            order_id=str(data["id"]),
            quote=quote,
            status=OrderStatus(str(data["status"])),
            created_at=datetime.fromisoformat(str(data["created_at"])),
        )
