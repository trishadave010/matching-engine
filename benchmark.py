import random
import time

from engine.order import Order, Side
from engine.order_book import OrderBook


def make_order():
    """Mostly passive orders that build a deep book, plus a few aggressive ones that trade."""
    side = random.choice([Side.BUY, Side.SELL])
    aggressive = random.random() < 0.10
    if side == Side.BUY:
        price = random.randint(101, 110) if aggressive else random.randint(90, 99)
    else:
        price = random.randint(90, 99) if aggressive else random.randint(101, 110)
    return Order(side, price, random.randint(1, 100))


def run(operations=50_000, cancel_ratio=0.2, seed=42):
    random.seed(seed)
    book = OrderBook()
    resting_ids = []
    trades = 0
    cancels = 0

    start = time.perf_counter()
    for _ in range(operations):
        if resting_ids and random.random() < cancel_ratio:
            i = random.randrange(len(resting_ids))
            resting_ids[i], resting_ids[-1] = resting_ids[-1], resting_ids[i]
            if book.cancel_order(resting_ids.pop()):
                cancels += 1
        else:
            order = make_order()
            trades += len(book.add_order(order))
            if order.quantity > 0:
                resting_ids.append(order.id)
    elapsed = time.perf_counter() - start

    print(f"Operations:      {operations:,}")
    print(f"Time:            {elapsed:.2f} s")
    print(f"Throughput:      {operations / elapsed:,.0f} operations/s")
    print(f"Trades made:     {trades:,}")
    print(f"Cancels done:    {cancels:,}")
    print(f"Resting orders:  {len(book.orders):,}")


if __name__ == "__main__":
    run()