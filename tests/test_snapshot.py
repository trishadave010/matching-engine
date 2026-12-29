from engine.order import Order, Side
from engine.order_book import OrderBook
from engine.snapshot import snapshot


def test_empty_book_snapshot():
    assert snapshot(OrderBook()) == {"bids": [], "asks": []}


def test_snapshot_sums_quantity_and_orders_levels():
    book = OrderBook()
    book.add_order(Order(Side.BUY, price=99, quantity=5))
    book.add_order(Order(Side.BUY, price=99, quantity=3))
    book.add_order(Order(Side.BUY, price=98, quantity=7))
    book.add_order(Order(Side.SELL, price=101, quantity=4))
    book.add_order(Order(Side.SELL, price=102, quantity=6))

    snap = snapshot(book)

    assert snap["bids"] == [{"price": 99, "quantity": 8}, {"price": 98, "quantity": 7}]
    assert snap["asks"] == [{"price": 101, "quantity": 4}, {"price": 102, "quantity": 6}]


def test_snapshot_ignores_cancelled_orders():
    book = OrderBook()
    first = Order(Side.SELL, price=100, quantity=5)
    second = Order(Side.SELL, price=100, quantity=3)
    book.add_order(first)
    book.add_order(second)
    book.cancel_order(first.id)

    assert snapshot(book)["asks"] == [{"price": 100, "quantity": 3}]


def test_snapshot_respects_depth():
    book = OrderBook()
    for price in range(90, 100):
        book.add_order(Order(Side.BUY, price=price, quantity=1))

    bids = snapshot(book, depth=3)["bids"]

    assert [level["price"] for level in bids] == [99, 98, 97]