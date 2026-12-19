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


def test_cancel_resting_order():
    book = OrderBook()
    buy = Order(Side.BUY, price=100, quantity=10)
    book.add_order(buy)

    assert book.cancel_order(buy.id) is True
    assert 100 not in book.bids


def test_cancel_unknown_order_returns_false():
    book = OrderBook()
    assert book.cancel_order(999) is False


def test_cancelled_order_does_not_match():
    book = OrderBook()
    sell = Order(Side.SELL, price=100, quantity=10)
    book.add_order(sell)
    book.cancel_order(sell.id)

    trades = book.add_order(Order(Side.BUY, price=100, quantity=10))
    assert trades == []


def test_cancel_keeps_other_orders_and_their_priority():
    book = OrderBook()
    first = Order(Side.SELL, price=100, quantity=5)
    second = Order(Side.SELL, price=100, quantity=5)
    third = Order(Side.SELL, price=100, quantity=5)
    book.add_order(first)
    book.add_order(second)
    book.add_order(third)

    book.cancel_order(first.id)
    trades = book.add_order(Order(Side.BUY, price=100, quantity=5))
    assert trades[0].sell_id == second.id


def test_cannot_cancel_a_filled_order():
    book = OrderBook()
    sell = Order(Side.SELL, price=100, quantity=5)
    book.add_order(sell)
    book.add_order(Order(Side.BUY, price=100, quantity=5))

    assert book.cancel_order(sell.id) is False


def test_stale_price_is_skipped_after_cancel():
    book = OrderBook()
    cheap = Order(Side.SELL, price=100, quantity=5)
    dear = Order(Side.SELL, price=101, quantity=5)
    book.add_order(cheap)
    book.add_order(dear)
    book.cancel_order(cheap.id)          # 100 is now stale in the heap

    trades = book.add_order(Order(Side.BUY, price=101, quantity=5))
    assert len(trades) == 1
    assert trades[0].price == 101
    assert trades[0].sell_id == dear.id


def test_market_buy_walks_up_the_book():
    book = OrderBook()
    book.add_order(Order(Side.SELL, price=100, quantity=3))
    book.add_order(Order(Side.SELL, price=101, quantity=5))

    trades = book.add_order(Order(Side.BUY, price=None, quantity=6))

    assert [(t.price, t.quantity) for t in trades] == [(100, 3), (101, 3)]
    assert book.asks[101][0].quantity == 2


def test_market_order_leftover_is_dropped():
    book = OrderBook()
    book.add_order(Order(Side.SELL, price=100, quantity=4))

    trades = book.add_order(Order(Side.BUY, price=None, quantity=10))

    assert len(trades) == 1
    assert trades[0].quantity == 4
    assert book.bids == {}        # the unfilled 6 did not rest
    assert book.orders == {}


def test_market_order_on_empty_book_does_nothing():
    book = OrderBook()
    trades = book.add_order(Order(Side.BUY, price=None, quantity=5))
    assert trades == []
    assert book.bids == {}


def test_market_sell_hits_highest_bid_first():
    book = OrderBook()
    book.add_order(Order(Side.BUY, price=99, quantity=5))
    book.add_order(Order(Side.BUY, price=100, quantity=5))

    trades = book.add_order(Order(Side.SELL, price=None, quantity=5))

    assert len(trades) == 1
    assert trades[0].price == 100
    assert 99 in book.bids        # the lower bid is untouched