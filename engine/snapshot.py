def snapshot(book, depth=10):
    """A read-only view of the book: total live quantity at each of the best price levels."""

    def levels(side_book, best_first):
        prices = sorted(side_book, reverse=best_first)[:depth]
        return [
            {
                "price": price,
                "quantity": sum(o.quantity for o in side_book[price] if not o.cancelled),
            }
            for price in prices
        ]

    return {
        "bids": levels(book.bids, best_first=True),    # highest price first
        "asks": levels(book.asks, best_first=False),   # lowest price first
    }