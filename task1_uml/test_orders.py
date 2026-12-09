from decimal import Decimal
import pytest
from orders import Order, OrderItem, Product

def test_order_total_is_sum_of_line_totals() -> None:
    book = Product(1, "Python", Decimal("12.50"))
    pen = Product(2, "Ручка", Decimal("2.00"))
    order = Order(100)
    order.add_item(OrderItem(book, 2))
    order.add_item(OrderItem(pen, 3))
    assert order.total == Decimal("31.00")

def test_empty_order_total_is_zero() -> None:
    assert Order(101).total == Decimal("0")

@pytest.mark.parametrize("quantity", [0, -1])
def test_order_item_rejects_non_positive_quantity(quantity: int) -> None:
    product = Product(1, "Книга", Decimal("10.00"))
    with pytest.raises(ValueError, match="Количество"):
        OrderItem(product, quantity)

def test_product_rejects_negative_price() -> None:
    with pytest.raises(ValueError, match="Цена"):
        Product(1, "Книга", Decimal("-0.01"))