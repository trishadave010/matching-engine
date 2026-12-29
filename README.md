# Matching Engine

![Tests](https://github.com/trishadave010/matching-engine/actions/workflows/tests.yml/badge.svg)

A stock exchange order matching engine in Python, with a live order book in the browser. It matches buy and sell orders by **price-time priority**, the same rule real exchanges use.

![Live order book](docs/screenshot.png)

## Features

- Limit orders matched by best price, then by arrival time
- Partial fills, with the remainder resting in the book
- Market orders that take the best available prices (unfilled quantity is dropped)
- Constant-time order cancellation
- REST API and WebSocket feed (FastAPI), with a live order-book page in the browser
- 28 automated tests, run on every push with GitHub Actions

## Run the live order book

```bash
git clone https://github.com/trishadave010/matching-engine.git
cd matching-engine
python -m venv venv
venv\Scripts\activate        # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python -m uvicorn server:app --reload
```

Open http://127.0.0.1:8000. Place orders from the form, or click **Start random order flow** to watch the book move. Open the page in two tabs and every change shows up in both instantly. Interactive API docs are at http://127.0.0.1:8000/docs.

### API

| Method | Path | What it does |
|---|---|---|
| `POST` | `/orders` | Place an order: `{"side": "buy", "price": 100, "quantity": 10}`. Leave out `price` for a market order |
| `DELETE` | `/orders/{id}` | Cancel a resting order |
| `GET` | `/book` | Current book (best 10 price levels per side) and recent trades |
| `WS` | `/ws` | Pushes the book and recent trades after every change |

## How it works

- Buy orders match against the **lowest-priced** sell orders, and sell orders against the **highest-priced** buy orders.
- At the same price, the **oldest order is filled first**.
- Trades happen at the price of the order already resting in the book.
- Cancelling flags the order and the matcher skips it later, so cancelling takes constant time.

### Data structures

| Need | Structure |
|---|---|
| Best price instantly | Heap (`heapq`) |
| Orders at one price, oldest first | Queue (`collections.deque`) |
| Orders grouped by price | Dictionary |
| Cancel by ID without searching the book | Dictionary of order ID to order |

### Project structure

```
engine/
  order.py          Order, Trade and Side
  order_book.py     matching logic: heaps, queues, lazy cancellation
  snapshot.py       read-only view of the book for the UI
server.py           FastAPI app: REST API and WebSocket
static/index.html   live order-book page
tests/              28 pytest tests
benchmark.py        performance benchmark
main.py             small console demo
```

## Use the engine directly

```python
from engine.order import Order, Side
from engine.order_book import OrderBook

book = OrderBook()
book.add_order(Order(Side.SELL, price=100, quantity=3))
book.add_order(Order(Side.SELL, price=101, quantity=5))

# A market buy takes the cheapest sells first
trades = book.add_order(Order(Side.BUY, price=None, quantity=6))
# -> 3 @ 100, then 3 @ 101

# Cancel a resting order
order = Order(Side.BUY, price=95, quantity=10)
book.add_order(order)
book.cancel_order(order.id)   # True
```

## Run the tests

```bash
python -m pytest
```

## Performance

`benchmark.py` replays 50,000 random operations (80% new orders, 20% cancels) with a fixed random seed, so every run does the same work. Profiling with `cProfile` showed cancellation taking about 60% of the run time: each cancel scanned a queue, and every comparison in that scan used the dataclass's field-by-field `__eq__`.

| Version | Time (best of 5) | Throughput |
|---|---|---|
| Before: queue scan with field-by-field comparison | 0.52 s | ~96,000 ops/s |
| After: identity comparison and lazy cancellation | 0.14 s | ~357,000 ops/s |

Two changes made the difference:

1. `Order` compares by identity (`eq=False`) instead of comparing every field.
2. Cancelling flags the order as cancelled and skips it when it reaches the front of its queue, so cancelling no longer scans the book.

Measured on a laptop, with the old and new code timed back to back. Absolute numbers vary by machine.

## Roadmap

- [x] v0.1: Order book with limit orders, price-time priority, partial fills
- [x] v0.2: Market orders, cancellations, CI with GitHub Actions
- [x] v0.3: Benchmarks and profiling
- [x] v1.0: Live order book over WebSockets (FastAPI)