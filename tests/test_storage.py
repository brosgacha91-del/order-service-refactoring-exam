import json
from decimal import Decimal
from pathlib import Path

import pytest

from order_service.models import (
    CustomerType,
    DeliveryMethod,
    OrderQuote,
    OrderRequest,
    OrderStatus,
)
from order_service.service import OrderService
from order_service.storage import JsonOrderRepository


def make_quote() -> OrderQuote:
    request = OrderRequest(
        customer_name="Amina",
        quantity=2,
        unit_price=Decimal("10.00"),
        delivery_method=DeliveryMethod.EXPRESS,
        customer_type=CustomerType.MEMBER,
    )
    return OrderService().quote(request)


def test_add_persists_order_and_reads_it_back(tmp_path: Path) -> None:
    repository = JsonOrderRepository(tmp_path / "orders.json")
    created = repository.add(make_quote())

    loaded = repository.list_orders()

    assert len(loaded) == 1
    assert loaded[0] == created
    assert loaded[0].quote.total == Decimal("31.00")
    assert loaded[0].status is OrderStatus.CREATED


def test_missing_storage_file_starts_with_no_orders(tmp_path: Path) -> None:
    repository = JsonOrderRepository(tmp_path / "not-created-yet.json")

    assert repository.list_orders() == []


def test_cancel_updates_order_status(tmp_path: Path) -> None:
    repository = JsonOrderRepository(tmp_path / "orders.json")
    created = repository.add(make_quote())

    cancelled = repository.cancel(created.order_id)

    assert cancelled.status is OrderStatus.CANCELLED
    assert repository.list_orders()[0].status is OrderStatus.CANCELLED


def test_cancel_rejects_missing_or_already_cancelled_order(tmp_path: Path) -> None:
    repository = JsonOrderRepository(tmp_path / "orders.json")
    created = repository.add(make_quote())
    repository.cancel(created.order_id)

    with pytest.raises(LookupError, match="was not found"):
        repository.cancel("missing")
    with pytest.raises(ValueError, match="cannot be cancelled"):
        repository.cancel(created.order_id)


def test_export_writes_orders_to_requested_path(tmp_path: Path) -> None:
    repository = JsonOrderRepository(tmp_path / "orders.json")
    repository.add(make_quote())
    destination = tmp_path / "exports" / "orders.json"

    repository.export(destination)

    exported = json.loads(destination.read_text(encoding="utf-8"))
    assert len(exported) == 1
    assert exported[0]["customer"] == "Amina"
    assert exported[0]["total"] == "31.00"


def test_corrupt_json_is_reported_instead_of_silently_discarded(
    tmp_path: Path,
) -> None:
    path = tmp_path / "orders.json"
    path.write_text("{", encoding="utf-8")
    repository = JsonOrderRepository(path)

    with pytest.raises(json.JSONDecodeError):
        repository.list_orders()
