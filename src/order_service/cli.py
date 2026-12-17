from collections.abc import Callable
from decimal import Decimal, InvalidOperation
from pathlib import Path

from order_service.models import (
    CustomerType,
    DeliveryMethod,
    OrderRequest,
    OrderStatus,
)
from order_service.service import OrderService
from order_service.storage import JsonOrderRepository

OUTPUT = Callable[[str], None]


def _create_order(
    repository: JsonOrderRepository,
    service: OrderService,
    output: OUTPUT,
) -> None:
    try:
        request = OrderRequest(
            customer_name=input("Customer name: "),
            quantity=int(input("Quantity: ")),
            unit_price=Decimal(input("Unit price: ")),
            delivery_method=DeliveryMethod(input("Delivery method: ")),
            customer_type=CustomerType(input("Customer type: ")),
        )
        quote = service.quote(request)
    except (ValueError, InvalidOperation) as error:
        output(f"Invalid order: {error}")
        return
    record = repository.add(quote)
    output(f"Order {record.order_id} created. Total: {quote.total:.2f}")


def _print_orders(repository: JsonOrderRepository, output: OUTPUT) -> None:
    orders = repository.list_orders()
    if not orders:
        output("No orders found")
        return
    for order in orders:
        output(
            f"ID: {order.order_id} | Customer: {order.quote.customer_name} "
            f"| Total: {order.quote.total:.2f} | Status: {order.status.value}"
        )


def _cancel_order(repository: JsonOrderRepository, output: OUTPUT) -> None:
    order_id = input("Order ID: ")
    try:
        repository.cancel(order_id)
    except (LookupError, ValueError) as error:
        output(str(error))
        return
    output("Order cancelled")


def _show_statistics(repository: JsonOrderRepository, output: OUTPUT) -> None:
    active_orders = [
        order
        for order in repository.list_orders()
        if order.status is not OrderStatus.CANCELLED
    ]
    sales = sum((order.quote.total for order in active_orders), Decimal("0"))
    count = len(active_orders)
    average = sales / count if count else Decimal("0")
    output(f"Orders: {count}, sales: {sales:.2f}, average: {average:.2f}")


def _export_orders(repository: JsonOrderRepository, output: OUTPUT) -> None:
    destination = Path(input("Export file name: "))
    repository.export(destination)
    output("Orders exported")


def _print_menu(output: OUTPUT) -> None:
    output("1. Create order")
    output("2. List orders")
    output("3. Cancel order")
    output("4. Exit")
    output("5. Show statistics")
    output("6. Export orders")


def main() -> None:
    repository = JsonOrderRepository(Path("orders.json"))
    service = OrderService()
    actions = {
        "1": lambda: _create_order(repository, service, print),
        "2": lambda: _print_orders(repository, print),
        "3": lambda: _cancel_order(repository, print),
        "5": lambda: _show_statistics(repository, print),
        "6": lambda: _export_orders(repository, print),
    }
    while True:
        _print_menu(print)
        choice = input("Choose an option: ")
        if choice == "4":
            print("Goodbye")
            return
        action = actions.get(choice)
        if action is None:
            print("Invalid option")
        else:
            action()
