"""One practice market: a made-up stock, simulated traders and your account.

All money is in whole paise.
"""
import random
from collections import deque

from .book import Order, OrderBook

START_CASH = 1_00_000 * 100      # ₹1,00,000 of practice money
START_PRICE = 500 * 100          # ₹500
TICK = 5                         # prices move in steps of 5 paise
MAX_QTY = 1000
MAX_OPEN_ORDERS = 20


class Market:
    def __init__(self, seed=None):
        self.rng = random.Random(seed)
        self.book = OrderBook()
        self.next_id = 1
        self.fair = START_PRICE
        self.last = START_PRICE
        self.cash = START_CASH
        self.shares = 0
        self.cost = 0                 # what the shares you hold cost you
        self.realized = 0             # profit or loss already booked
        self.history = deque([START_PRICE], maxlen=120)
        self.tape = deque(maxlen=12)  # recent trades
        self.bot_ids = deque()
        for _ in range(120):
            self._bot_limit()
        for _ in range(40):
            self.step()

    # ---------- simulated traders ----------
    def step(self):
        self.fair = max(5000, self.fair + self.rng.choice((-3, -2, -1, 0, 1, 2, 3)) * TICK)
        for _ in range(self.rng.randint(2, 5)):
            self._bot_limit()
        if self.rng.random() < 0.7:
            side = self.rng.choice(("buy", "sell"))
            self._send(Order(self._id(), side, self.rng.randint(1, 30), None))
        while len(self.bot_ids) > 160:
            self.book.cancel(self.bot_ids.popleft())
        self.history.append(self._mid())

    def _mid(self):
        """Halfway between the best buy and sell: smoother than the last trade."""
        depth = self.book.depth(1)
        if depth["bids"] and depth["asks"]:
            return (depth["bids"][0][0] + depth["asks"][0][0]) // 2
        return self.last

    def _bot_limit(self):
        side = self.rng.choice(("buy", "sell"))
        away = self.rng.randint(-1, 12) * TICK
        price = self.fair - away if side == "buy" else self.fair + away
        order = Order(self._id(), side, self.rng.randint(1, 40), price)
        self._send(order)
        if order.id in self.book.orders:
            self.bot_ids.append(order.id)

    def _id(self):
        self.next_id += 1
        return self.next_id

    def _send(self, order):
        trades = self.book.submit(order)
        for t in trades:
            self.last = t.price
            mine = None
            if t.taker_owner == "you":
                mine = t.taker_side
            elif t.maker_owner == "you":
                mine = "sell" if t.taker_side == "buy" else "buy"
            if mine:
                self._book_fill(mine, t.qty, t.price)
            self.tape.appendleft({"price": t.price, "qty": t.qty,
                                  "side": t.taker_side, "yours": mine})
        return trades

    # ---------- your account ----------
    def _book_fill(self, side, qty, price):
        if side == "buy":
            self.cash -= qty * price
            self.shares += qty
            self.cost += qty * price
        else:
            removed = self.cost * qty // self.shares
            self.cash += qty * price
            self.shares -= qty
            self.cost -= removed
            self.realized += qty * price - removed

    def my_orders(self):
        return [o for o in self.book.orders.values() if o.owner == "you"]

    def place(self, side, qty, price=None):
        """Place your order. Returns a message; raises ValueError if refused."""
        if side not in ("buy", "sell"):
            raise ValueError("Choose buy or sell.")
        if type(qty) is not int or not 1 <= qty <= MAX_QTY:
            raise ValueError(f"Quantity must be a whole number from 1 to {MAX_QTY}.")
        if price is not None:
            if type(price) is not int or not 100 <= price <= 10_000_000:
                raise ValueError("Enter a price between ₹1 and ₹1,00,000.")
            if len(self.my_orders()) >= MAX_OPEN_ORDERS:
                raise ValueError("Cancel an open order first.")
        opposite = "sell" if side == "buy" else "buy"
        for o in self.my_orders():
            if o.side == opposite and (
                price is None
                or (price >= o.price if side == "buy" else price <= o.price)
            ):
                raise ValueError("That would trade with your own waiting order. Cancel it first.")

        if side == "sell":
            free = self.shares - sum(o.qty for o in self.my_orders() if o.side == "sell")
            if qty > free:
                raise ValueError(f"You only have {free} shares free to sell.")
        else:
            held = sum(o.qty * o.price for o in self.my_orders() if o.side == "buy")
            if self._buy_cost(qty, price) > self.cash - held:
                raise ValueError("Not enough practice cash for that order.")

        order = Order(self._id(), side, qty, price, owner="you")
        filled = sum(t.qty for t in self._send(order))
        verb = "Bought" if side == "buy" else "Sold"
        if filled == qty:
            return f"{verb} {filled} shares."
        if price is None:
            return f"{verb} {filled} of {qty}. The rest had no seller or buyer."
        if filled:
            return f"{verb} {filled}. {qty - filled} are waiting in the book."
        return "Order is waiting in the book."

    def _buy_cost(self, qty, price):
        """Most this buy order could cost."""
        if price is not None:
            return qty * price
        total = 0
        for level_price, level_qty in self.book.depth(10_000)["asks"]:
            n = min(qty, level_qty)
            total += n * level_price
            qty -= n
            if not qty:
                break
        return total

    def cancel(self, order_id):
        o = self.book.orders.get(order_id)
        if o is None or o.owner != "you":
            raise ValueError("That order is no longer waiting.")
        self.book.cancel(order_id)
        return "Order cancelled."

    # ---------- what the screen shows ----------
    def _ahead(self):
        """For each of your waiting orders: shares that will fill before it."""
        out = {}
        for heap in (self.book.bids, self.book.asks):
            total = 0
            for _, _, o in sorted(heap, key=lambda e: (e[0], e[1])):
                if o.active:
                    if o.owner == "you":
                        out[o.id] = total
                    total += o.qty
        return out

    def snapshot(self):
        depth = self.book.depth(8)
        ahead = self._ahead() if self.my_orders() else {}
        return {
            "last": self.last,
            "start": START_PRICE,
            "bids": depth["bids"],
            "asks": depth["asks"],
            "history": list(self.history),
            "tape": list(self.tape),
            "account": {
                "cash": self.cash,
                "shares": self.shares,
                "average": self.cost // self.shares if self.shares else 0,
                "realized": self.realized,
                "unrealized": self.shares * self.last - self.cost,
                "total": self.cash + self.shares * self.last,
                "startCash": START_CASH,
            },
            "orders": [
                {"id": o.id, "side": o.side, "qty": o.qty, "price": o.price,
                 "ahead": ahead[o.id]}
                for o in self.my_orders()
            ],
        }
