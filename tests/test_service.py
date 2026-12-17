from decimal import Decimal
from typing import cast

import pytest

from order_service.models import CustomerType, DeliveryMethod, OrderRequest
from order_service.service import OrderService


@pytest.fixture
def service() -> OrderService:
    return OrderService()


def make_request(
    *,
    customer_name: str = "Amina",
    quantity: int = 1,
    unit_price: Decimal = Decimal("10.00"),
    delivery_method: DeliveryMethod = DeliveryMethod.STANDARD,
    customer_type: CustomerType = CustomerType.REGULAR,
) -> OrderRequest:
    return OrderRequest(
        customer_name=customer_name,
        quantity=quantity,
        unit_price=unit_price,
        delivery_method=delivery_method,
        customer_type=customer_type,
    )


@pytest.mark.parametrize(
    ("method", "fee"),
    [
        (DeliveryMethod.STANDARD, Decimal("5.00")),
        (DeliveryMethod.EXPRESS, Decimal("12.00")),
        (DeliveryMethod.SAME_DAY, Decimal("20.00")),
        (DeliveryMethod.PICKUP, Decimal("0.00")),
    ],
)
def test_delivery_method_sets_expected_fee(
    service: OrderService,
    method: DeliveryMethod,
    fee: Decimal,
) -> None:
    quote = service.quote(make_request(delivery_method=method))

    assert quote.delivery_fee == fee
    assert quote.total == Decimal("10.00") + fee


@pytest.mark.parametrize(
    ("customer_type", "discount"),
    [
        (CustomerType.REGULAR, Decimal("0.00")),
        (CustomerType.MEMBER, Decimal("0.50")),
        (CustomerType.VIP, Decimal("1.00")),
    ],
)
def test_customer_type_applies_expected_discount(
    service: OrderService,
    customer_type: CustomerType,
    discount: Decimal,
) -> None:
    quote = service.quote(make_request(customer_type=customer_type))

    assert quote.discount_amount == discount


def test_quote_multiplies_quantity_and_applies_discount_and_delivery(
    service: OrderService,
) -> None:
    quote = service.quote(
        make_request(
            quantity=3,
            unit_price=Decimal("12.50"),
            delivery_method=DeliveryMethod.EXPRESS,
            customer_type=CustomerType.VIP,
        )
    )

    assert quote.subtotal == Decimal("37.50")
    assert quote.discount_amount == Decimal("3.75")
    assert quote.delivery_fee == Decimal("12.00")
    assert quote.total == Decimal("45.75")


def test_quote_rounds_discount_to_cents(service: OrderService) -> None:
    quote = service.quote(
        make_request(unit_price=Decimal("0.99"), customer_type=CustomerType.MEMBER)
    )

    assert quote.discount_amount == Decimal("0.05")
    assert quote.total == Decimal("5.94")


def test_quote_trims_customer_name(service: OrderService) -> None:
    request = make_request(customer_name="  Amina  ")
    quote = service.quote(request)

    assert request.customer_name == "  Amina  "
    assert quote.customer_name == "Amina"


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"customer_name": "  "}, "Customer name is required"),
        ({"quantity": 0}, "Quantity must be greater than zero"),
        ({"quantity": -1}, "Quantity must be greater than zero"),
        ({"unit_price": Decimal("0")}, "Price must be greater than zero"),
        ({"unit_price": Decimal("-1")}, "Price must be greater than zero"),
        ({"unit_price": Decimal("NaN")}, "Price must be greater than zero"),
    ],
)
def test_invalid_order_values_are_rejected(
    service: OrderService,
    changes: dict[str, object],
    message: str,
) -> None:
    with pytest.raises(ValueError, match=message):
        service.quote(make_request(**changes))


def test_unknown_delivery_method_is_rejected(service: OrderService) -> None:
    request = make_request(delivery_method=cast(DeliveryMethod, "drone"))

    with pytest.raises(ValueError, match="Unknown delivery method"):
        service.quote(request)


def test_unknown_customer_type_is_rejected(service: OrderService) -> None:
    request = make_request(customer_type=cast(CustomerType, "gold"))

    with pytest.raises(ValueError, match="Unknown customer type"):
        service.quote(request)
