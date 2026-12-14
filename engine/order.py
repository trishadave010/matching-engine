from dataclasses import dataclass, field
from enum import Enum
import itertools, time

class Side(Enum):
    BUY = "buy"
    SELL = "sell"

_ids = itertools.count(1)

@dataclass
class Order:
    side: Side
    price: float
    quantity: int
    id: int = field(default_factory=lambda: next(_ids))
    timestamp: float = field(default_factory=time.time)

@dataclass
class Trade:
    buy_id: int
    sell_id: int
    price: float
    quantity: int