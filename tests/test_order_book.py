from engine.order import Order, Side
from engine.order_book import OrderBook


def test_buy_with_no_sells_rests_in_book():
    book = OrderBook()
    buy = Order(Side.BUY, price=100, quantity=10)

    trades = book.add_order(buy)

    assert trades == []
    assert list(book.bids[100]) == [buy]


def test_buy_matches_sell_at_same_price():
    book = OrderBook()
    sell = Order(Side.SELL, price=100, quantity=10)
    buy = Order(Side.BUY, price=100, quantity=10)

    book.add_order(sell)
    trades = book.add_order(buy)

    assert len(trades) == 1
    assert trades[0].price == 100
    assert trades[0].quantity == 10
    assert trades[0].buy_id == buy.id
    assert trades[0].sell_id == sell.id
    assert 100 not in book.asks


def test_no_trade_when_prices_do_not_cross():
    book = OrderBook()
    book.add_order(Order(Side.SELL, price=100, quantity=10))
    trades = book.add_order(Order(Side.BUY, price=99, quantity=10))
    assert trades == []


def test_partial_fill_leaves_remainder_in_book():
    book = OrderBook()
    book.add_order(Order(Side.SELL, price=100, quantity=4))
    buy = Order(Side.BUY, price=100, quantity=10)
    trades = book.add_order(buy)
    assert len(trades) == 1
    assert trades[0].quantity == 4
    assert list(book.bids[100]) == [buy]
    assert buy.quantity == 6


def test_older_order_matches_first():
    book = OrderBook()
    first = Order(Side.SELL, price=100, quantity=5)
    second = Order(Side.SELL, price=100, quantity=5)
    book.add_order(first)
    book.add_order(second)
    trades = book.add_order(Order(Side.BUY, price=100, quantity=5))
    assert trades[0].sell_id == first.id


def test_sell_matches_resting_buy():
    book = OrderBook()
    buy = Order(Side.BUY, price=101, quantity=10)
    book.add_order(buy)
    trades = book.add_order(Order(Side.SELL, price=100, quantity=10))
    assert trades[0].price == 101
    assert trades[0].buy_id == buy.id