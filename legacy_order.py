import datetime
import json
import os
import random
import sys


ORDERS = []
DATA_FILE = "orders.json"


def load_orders():
    global ORDERS
    try:
        file = open(DATA_FILE, "r")
        ORDERS = json.load(file)
        file.close()
    except:
        ORDERS = []
    return ORDERS


def save_orders():
    try:
        file = open(DATA_FILE, "w")
        json.dump(ORDERS, file, indent=2)
        file.close()
    except:
        print("Could not save orders")


def add_order(customer, quantity, price, delivery, customer_type, items=[]):
    if customer == "":
        return "Customer name is required"
    if quantity <= 0:
        return "Quantity must be greater than zero"
    if price <= 0:
        return "Price must be greater than zero"
    if delivery not in ["standard", "express", "same_day", "pickup"]:
        return "Unknown delivery method"
    if customer_type not in ["regular", "member", "vip"]:
        return "Unknown customer type"

    subtotal = quantity * price
    discount = 0
    if customer_type == "regular":
        discount = subtotal * 0
    elif customer_type == "member":
        discount = subtotal * 0.05
    elif customer_type == "vip":
        discount = subtotal * 0.1

    if delivery == "standard":
        delivery_cost = 5
    elif delivery == "express":
        delivery_cost = 12
    elif delivery == "same_day":
        delivery_cost = 20
    elif delivery == "pickup":
        delivery_cost = 0
    else:
        delivery_cost = 999

    total = subtotal - discount + delivery_cost
    order = {
        "id": random.randint(1000, 9999),
        "customer": customer,
        "quantity": quantity,
        "price": price,
        "delivery": delivery,
        "customer_type": customer_type,
        "subtotal": subtotal,
        "discount": discount,
        "delivery_cost": delivery_cost,
        "total": total,
        "status": "created",
        "created_at": str(datetime.datetime.now()),
        "items": items,
    }
    ORDERS.append(order)
    save_orders()
    print("Order created for %s. Total: %.2f" % (customer, total))
    return order


def validate_customer(customer):
    if customer == "":
        print("Customer name is required")
        return False
    if len(customer) < 2:
        print("Customer name is too short")
        return False
    return True


def validate_customer_again(customer):
    if customer == "":
        print("Customer name is required")
        return False
    if len(customer) < 2:
        print("Customer name is too short")
        return False
    return True


def find_order(order_id):
    for order in ORDERS:
        if str(order["id"]) == str(order_id):
            return order
    return None


def cancel_order(order_id):
    order = find_order(order_id)
    if order is None:
        print("Order not found")
        return False
    if order["status"] == "cancelled":
        print("Order is already cancelled")
        return False
    if order["status"] == "delivered":
        print("Delivered order cannot be cancelled")
        return False
    order["status"] = "cancelled"
    save_orders()
    print("Order cancelled")
    return True


def print_orders():
    if len(ORDERS) == 0:
        print("No orders found")
        return
    print("=" * 60)
    print("ORDERS")
    print("=" * 60)
    for order in ORDERS:
        print(
            "ID: %s | Customer: %s | Total: %.2f | Status: %s"
            % (order["id"], order["customer"], order["total"], order["status"])
        )
    print("=" * 60)


def print_menu():
    print("")
    print("1. Create order")
    print("2. List orders")
    print("3. Cancel order")
    print("4. Exit")
    print("")


def create_order_from_input():
    customer = input("Customer name: ")
    if not validate_customer(customer):
        return
    try:
        quantity = int(input("Quantity: "))
        price = float(input("Unit price: "))
    except:
        print("Quantity and price must be numbers")
        return
    delivery = input("Delivery (standard/express/same_day/pickup): ")
    customer_type = input("Customer type (regular/member/vip): ")
    add_order(customer, quantity, price, delivery, customer_type)


def show_statistics():
    total = 0
    count = 0
    for order in ORDERS:
        if order["status"] != "cancelled":
            total = total + order["total"]
            count = count + 1
    if count > 0:
        average = total / count
    else:
        average = 0
    print("Orders: %s, sales: %.2f, average: %.2f" % (count, total, average))


def export_orders():
    name = input("Export file name: ")
    try:
        file = open(name, "w")
        json.dump(ORDERS, file, indent=2)
        file.close()
        print("Orders exported")
    except:
        print("Export failed")


def main():
    load_orders()
    while True:
        print_menu()
        choice = input("Choose an option: ")
        if choice == "1":
            create_order_from_input()
        elif choice == "2":
            print_orders()
        elif choice == "3":
            order_id = input("Order ID: ")
            cancel_order(order_id)
        elif choice == "4":
            print("Goodbye")
            break
        elif choice == "5":
            show_statistics()
        elif choice == "6":
            export_orders()
        else:
            print("Invalid option")


if __name__ == "__main__":
    main()
