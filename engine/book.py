"""Order book with price-time priority: best price first, then oldest first.

Prices are whole paise (integers), never floats.
"""
import heapq
import itertools
from dataclasses import dataclass


@dataclass
class Order:
    id: int
    side: str           # "buy" or "sell"
    qty: int
    price: int | None   # paise; None means market order
    owner: str = "bot"
    active: bool = True


@dataclass(frozen=True)
class Trade:
    taker_id: int       # the incoming order
    maker_id: int       # the order that was already waiting
    price: int          # always the waiting order's price
    qty: int
    taker_side: str
    taker_owner: str
    maker_owner: str


class OrderBook:
    def __init__(self):
        # Each heap entry is (key, arrival_number, order).
        # heapq gives the smallest first, so bids use -price.
        self.bids, self.asks = [], []
        self.orders = {}                 # id -> resting order
        self._arrival = itertools.count()

    def submit(self, o: Order) -> list[Trade]:
        if o.side not in ("buy", "sell"):
            raise ValueError("side must be buy or sell")
        if o.qty <= 0 or (o.price is not None and o.price <= 0):
            raise ValueError("quantity and price must be positive")
        buy = o.side == "buy"
        opposite = self.asks if buy else self.bids
        trades = []
        while o.qty > 0 and opposite:
            best = opposite[0][2]
            if not best.active:          # cancelled earlier: drop it now
                heapq.heappop(opposite)
                continue
            if o.price is not None and (
                o.price < best.price if buy else o.price > best.price
            ):
                break                    # prices do not cross
            qty = min(o.qty, best.qty)
            trades.append(Trade(o.id, best.id, best.price, qty,
                                o.side, o.owner, best.owner))
            o.qty -= qty
            best.qty -= qty
            if best.qty == 0:
                heapq.heappop(opposite)
                best.active = False
                del self.orders[best.id]
        # An unfilled limit order waits. A market order's leftover is dropped.
        if o.qty > 0 and o.price is not None:
            key = -o.price if buy else o.price
            heapq.heappush(self.bids if buy else self.asks,
                           (key, next(self._arrival), o))
            self.orders[o.id] = o
        return trades

    def cancel(self, order_id: int) -> bool:
        o = self.orders.pop(order_id, None)
        if o is None:
            return False
        o.active = False                 # removed lazily from the heap
        self._compact()
        return True

    def _compact(self):
        """Rebuild a heap once cancelled entries outnumber live ones."""
        if len(self.bids) + len(self.asks) <= 2 * len(self.orders) + 64:
            return
        for heap in (self.bids, self.asks):
            heap[:] = [e for e in heap if e[2].active]
            heapq.heapify(heap)

    def depth(self, levels: int = 10) -> dict:
        """Total quantity at each of the best price levels."""
        out = {"bids": {}, "asks": {}}
        for o in self.orders.values():
            side = out["bids" if o.side == "buy" else "asks"]
            side[o.price] = side.get(o.price, 0) + o.qty
        return {
            "bids": sorted(out["bids"].items(), reverse=True)[:levels],
            "asks": sorted(out["asks"].items())[:levels],
        }
