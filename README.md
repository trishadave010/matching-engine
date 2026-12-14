# Matching Engine

A stock exchange order matching engine written in Python. It matches buy and sell limit orders using **price-time priority**, the same rule real exchanges use.

## How it works

- Buy orders match against the **lowest-priced** sell orders, and sell orders against the **highest-priced** buy orders.
- At the same price, the **oldest order is filled first**.
- Trades happen at the price of the order already resting in the book.
- Partially filled orders keep their remaining quantity in the book.

### Data structures

| Need | Structure |
|---|---|
| Best price instantly | Heap (`heapq`) |
| Orders at one price, oldest first | Queue (`collections.deque`) |
| Orders grouped by price | Dictionary |

## Run it

```bash
git clone https://github.com/trishadave010/matching-engine.git
cd matching-engine
python -m venv venv
venv\Scripts\activate        # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
python main.py
```

## Run the tests

```bash
python -m pytest
```

## Roadmap

- [x] v0.1: Order book with limit orders, price-time priority, partial fills
- [ ] v0.2: Market orders, cancellations, CI with GitHub Actions
- [ ] v0.3: Benchmarks and profiling
- [ ] v1.0: Live order book over WebSockets (FastAPI)