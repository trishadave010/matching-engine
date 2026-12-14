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

        if order.side == Side.BUY:
            # match against the cheapest sells, while their price <= my price
            while self.ask_prices and self.ask_prices[0] <= order.price and order.quantity > 0:
                best_price = self.ask_prices[0]
                queue = self.asks[best_price]
                resting = queue[0]                      # oldest sell at this price

                qty = min(order.quantity, resting.quantity)
                trades.append(Trade(buy_id=order.id, sell_id=resting.id,
                                    price=best_price, quantity=qty))

                order.quantity -= qty
                resting.quantity -= qty

                if resting.quantity == 0:
                    queue.popleft()
                if not queue:
                    del self.asks[best_price]
                    heapq.heappop(self.ask_prices)

        else:
            # match against the highest buys, while their price >= my price
            while self.bid_prices and -self.bid_prices[0] >= order.price and order.quantity > 0:
                best_price = -self.bid_prices[0]        # heap stores negatives
                queue = self.bids[best_price]
                resting = queue[0]                      # oldest buy at this price

                qty = min(order.quantity, resting.quantity)
                trades.append(Trade(buy_id=resting.id, sell_id=order.id,
                                    price=best_price, quantity=qty))

                order.quantity -= qty
                resting.quantity -= qty

                if resting.quantity == 0:
                    queue.popleft()
                if not queue:
                    del self.bids[best_price]
                    heapq.heappop(self.bid_prices)

        if order.quantity > 0:                          # leftover waits in the book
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