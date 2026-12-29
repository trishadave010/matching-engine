import heapq
from collections import deque

from engine.order import Order, Side, Trade


class OrderBook:
    def __init__(self):
        self.bids = {}        # price -> queue of waiting buy orders
        self.asks = {}        # price -> queue of waiting sell orders
        self.bid_prices = []  # heap of -price, so the highest bid comes out first
        self.ask_prices = []  # heap of price, so the lowest ask comes out first
        self.orders = {}      # order id -> order, only while resting in the book
        self.bid_live = {}    # price -> number of live (not cancelled) buy orders
        self.ask_live = {}    # price -> number of live (not cancelled) sell orders

    def add_order(self, order):
        trades = []

        if order.side == Side.BUY:
            # match against the cheapest sells, while their price <= my price
            while order.quantity > 0:
                best_price = self._best_ask()
                if best_price is None:
                    break
                if not order.is_market and best_price > order.price:
                    break

                queue = self.asks[best_price]
                resting = self._front(queue)            # oldest live sell at this price

                qty = min(order.quantity, resting.quantity)
                trades.append(Trade(buy_id=order.id, sell_id=resting.id,
                                    price=best_price, quantity=qty))

                order.quantity -= qty
                resting.quantity -= qty

                if resting.quantity == 0:
                    queue.popleft()
                    del self.orders[resting.id]
                    self.ask_live[best_price] -= 1
                    if self.ask_live[best_price] == 0:
                        del self.asks[best_price]
                        del self.ask_live[best_price]
                        heapq.heappop(self.ask_prices)

        else:
            # match against the highest buys, while their price >= my price
            while order.quantity > 0:
                best_price = self._best_bid()
                if best_price is None:
                    break
                if not order.is_market and best_price < order.price:
                    break

                queue = self.bids[best_price]
                resting = self._front(queue)            # oldest live buy at this price

                qty = min(order.quantity, resting.quantity)
                trades.append(Trade(buy_id=resting.id, sell_id=order.id,
                                    price=best_price, quantity=qty))

                order.quantity -= qty
                resting.quantity -= qty

                if resting.quantity == 0:
                    queue.popleft()
                    del self.orders[resting.id]
                    self.bid_live[best_price] -= 1
                    if self.bid_live[best_price] == 0:
                        del self.bids[best_price]
                        del self.bid_live[best_price]
                        heapq.heappop(self.bid_prices)

        # leftover limit orders wait in the book; leftover market orders are dropped
        if order.quantity > 0 and not order.is_market:
            self._rest(order)

        return trades

    def cancel_order(self, order_id):
        """Cancel a resting order in constant time. Returns True if cancelled."""
        order = self.orders.pop(order_id, None)
        if order is None:
            return False

        order.cancelled = True          # lazy: it stays in its queue and is skipped later
        if order.side == Side.BUY:
            book, live = self.bids, self.bid_live
        else:
            book, live = self.asks, self.ask_live

        live[order.price] -= 1
        if live[order.price] == 0:      # no live orders left at this price
            del book[order.price]       # its price stays in the heap and is skipped later
            del live[order.price]
        return True

    @staticmethod
    def _front(queue):
        """Oldest live order in a queue, dropping cancelled ones in front of it."""
        while queue[0].cancelled:
            queue.popleft()
        return queue[0]

    def _best_ask(self):
        """Lowest sell price in the book, skipping stale heap entries."""
        while self.ask_prices and self.ask_prices[0] not in self.asks:
            heapq.heappop(self.ask_prices)
        return self.ask_prices[0] if self.ask_prices else None

    def _best_bid(self):
        """Highest buy price in the book, skipping stale heap entries."""
        while self.bid_prices and -self.bid_prices[0] not in self.bids:
            heapq.heappop(self.bid_prices)
        return -self.bid_prices[0] if self.bid_prices else None

    def _rest(self, order):
        """Put an unmatched order into the book to wait."""
        if order.side == Side.BUY:
            book, heap, key, live = self.bids, self.bid_prices, -order.price, self.bid_live
        else:
            book, heap, key, live = self.asks, self.ask_prices, order.price, self.ask_live

        if order.price not in book:
            book[order.price] = deque()
            live[order.price] = 0
            heapq.heappush(heap, key)
        book[order.price].append(order)
        live[order.price] += 1
        self.orders[order.id] = order