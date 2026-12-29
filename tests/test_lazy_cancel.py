from engine.order import Order, Side
from engine.order_book import OrderBook


def test_cancelled_front_order_is_skipped_when_matching():
    book = OrderBook()
    first = Order(Side.SELL, price=100, quantity=5)
    second = Order(Side.SELL, price=100, quantity=5)
    book.add_order(first)
    book.add_order(second)
    book.cancel_order(first.id)

    trades = book.add_order(Order(Side.BUY, price=100, quantity=5))

    assert len(trades) == 1
    assert trades[0].sell_id == second.id
    assert 100 not in book.asks


def test_price_level_can_be_reused_after_everything_cancelled():
    book = OrderBook()
    old = Order(Side.BUY, price=100, quantity=5)
    book.add_order(old)
    book.cancel_order(old.id)

    new = Order(Side.BUY, price=100, quantity=7)
    book.add_order(new)
    trades = book.add_order(Order(Side.SELL, price=100, quantity=7))

    assert len(trades) == 1
    assert trades[0].buy_id == new.id
    assert book.bids == {}
    assert book.orders == {}