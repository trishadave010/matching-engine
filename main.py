from engine.order import Order, Side
from engine.order_book import OrderBook

book = OrderBook()

book.add_order(Order(Side.SELL, price=101, quantity=5))
book.add_order(Order(Side.SELL, price=100, quantity=3))
trades = book.add_order(Order(Side.BUY, price=101, quantity=6))

for t in trades:
    print(f"Trade: {t.quantity} @ {t.price} (buy #{t.buy_id}, sell #{t.sell_id})")