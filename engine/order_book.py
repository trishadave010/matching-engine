import heapq
from collections import deque

from engine.order import Order, Side, Trade


class OrderBook:
    def __init__(self):
        self.bids = {}        # price -> queue of waiting buy orders
        self.asks = {}        # price -> queue of waiting sell orders
        self.bid_prices = []  # heap of -price, so the highest bid comes out first
        self.ask_prices = []  # heap of price, so the lowest ask comes out first

    def add_order(self, order):
        trades = []
        # TODO: matching logic goes here (next step)
        self._rest(order)
        return trades

    def _rest(self, order):
        """Put an unmatched order into the book to wait."""
        if order.side == Side.BUY:
            book, heap, key = self.bids, self.bid_prices, -order.price
        else:
            book, heap, key = self.asks, self.ask_prices, order.price

        if order.price not in book:
            book[order.price] = deque()
            heapq.heappush(heap, key)
        book[order.price].append(order)