from decimal import Decimal, ROUND_HALF_UP

from order_service.models import (
    CustomerType,
    DeliveryMethod,
    OrderQuote,
    OrderRequest,
)

CENT = Decimal("0.01")
DELIVERY_FEES = {
    DeliveryMethod.STANDARD: Decimal("5.00"),
    DeliveryMethod.EXPRESS: Decimal("12.00"),
    DeliveryMethod.SAME_DAY: Decimal("20.00"),
    DeliveryMethod.PICKUP: Decimal("0.00"),
}
DISCOUNT_RATES = {
    CustomerType.REGULAR: Decimal("0.00"),
    CustomerType.MEMBER: Decimal("0.05"),
    CustomerType.VIP: Decimal("0.10"),
}


class OrderService:
    def quote(self, request: OrderRequest) -> OrderQuote:
        self._validate(request)
        subtotal = (request.unit_price * request.quantity).quantize(CENT)
        discount = (subtotal * DISCOUNT_RATES[request.customer_type]).quantize(
            CENT,
            rounding=ROUND_HALF_UP,
        )
        delivery_fee = DELIVERY_FEES[request.delivery_method]
        total = subtotal - discount + delivery_fee
        return OrderQuote(
            customer_name=request.customer_name.strip(),
            quantity=request.quantity,
            unit_price=request.unit_price,
            delivery_method=request.delivery_method,
            customer_type=request.customer_type,
            subtotal=subtotal,
            discount_amount=discount,
            delivery_fee=delivery_fee,
            total=total,
        )

    @staticmethod
    def _validate(request: OrderRequest) -> None:
        if not request.customer_name.strip():
            raise ValueError("Customer name is required")
        if request.quantity <= 0:
            raise ValueError("Quantity must be greater than zero")
        if not request.unit_price.is_finite() or request.unit_price <= 0:
            raise ValueError("Price must be greater than zero")
        if not isinstance(request.delivery_method, DeliveryMethod):
            raise ValueError("Unknown delivery method")
        if not isinstance(request.customer_type, CustomerType):
            raise ValueError("Unknown customer type")
