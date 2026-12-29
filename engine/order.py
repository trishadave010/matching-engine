from dataclasses import dataclass, field
from enum import Enum
from typing import Optional
import itertools, time


class Side(Enum):
    BUY = "buy"
    SELL = "sell"


_ids = itertools.count(1)


@dataclass(eq=False)            # compare orders by identity, which is much faster
class Order:
    side: Side
    price: Optional[float]      # None means a market order
    quantity: int
    id: int = field(default_factory=lambda: next(_ids))
    timestamp: float = field(default_factory=time.time)
    cancelled: bool = False     # set when the order is cancelled while resting

    @property
    def is_market(self):
        return self.price is None


@dataclass
class Trade:
    buy_id: int
    sell_id: int
    price: float
    quantity: int