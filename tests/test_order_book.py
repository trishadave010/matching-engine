from engine.order import Order, Side
from engine.order_book import OrderBook


def test_buy_with_no_sells_rests_in_book():
    book = OrderBook()
    buy = Order(Side.BUY, price=100, quantity=10)

    trades = book.add_order(buy)

    assert trades == []
    assert list(book.bids[100]) == [buy]