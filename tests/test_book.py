"""Compare the fast engine with a slow, obviously correct one."""
import random
import unittest

from engine import Order, OrderBook


class SlowBook:
    """Keeps every waiting order in a list and searches it each time."""

    def __init__(self):
        self.waiting = []   # arrival order: [id, side, qty, price]

    def submit(self, oid, side, qty, price):
        trades = []
        while qty > 0:
            other = [w for w in self.waiting if w[1] != side and (
                price is None or
                (w[3] <= price if side == "buy" else w[3] >= price))]
            if not other:
                break
            pick = min if side == "buy" else max
            best = pick(other, key=lambda w: w[3])   # ties: first = oldest
            n = min(qty, best[2])
            trades.append((oid, best[0], best[3], n))
            qty -= n
            best[2] -= n
            if best[2] == 0:
                self.waiting.remove(best)
        if qty > 0 and price is not None:
            self.waiting.append([oid, side, qty, price])
        return trades

    def cancel(self, oid):
        for w in self.waiting:
            if w[0] == oid:
                self.waiting.remove(w)
                return True
        return False


class MatchingTests(unittest.TestCase):
    def test_older_order_fills_first_at_its_price(self):
        b = OrderBook()
        b.submit(Order(1, "sell", 5, 100))
        b.submit(Order(2, "sell", 5, 100))
        trades = b.submit(Order(3, "buy", 7, 120))
        self.assertEqual([(t.maker_id, t.price, t.qty) for t in trades],
                         [(1, 100, 5), (2, 100, 2)])

    def test_market_leftover_is_dropped(self):
        b = OrderBook()
        b.submit(Order(1, "sell", 2, 100))
        b.submit(Order(2, "buy", 10, None))
        self.assertEqual(b.depth(), {"bids": [], "asks": []})

    def test_bad_orders_are_rejected(self):
        for bad in (Order(1, "buy", 0, 10), Order(1, "buy", 1, -5),
                    Order(1, "hold", 1, 5)):
            with self.assertRaises(ValueError):
                OrderBook().submit(bad)

    def test_matches_slow_engine_on_random_orders(self):
        for seed in range(500):
            rng = random.Random(seed)
            fast, slow = OrderBook(), SlowBook()
            for i in range(1, 301):
                if rng.random() < 0.15:
                    victim = rng.randint(1, i)
                    self.assertEqual(fast.cancel(victim), slow.cancel(victim),
                                     f"seed {seed}")
                    continue
                side = rng.choice(["buy", "sell"])
                qty = rng.randint(1, 20)
                price = None if rng.random() < 0.1 else rng.randint(95, 105)
                got = [(t.taker_id, t.maker_id, t.price, t.qty)
                       for t in fast.submit(Order(i, side, qty, price))]
                self.assertEqual(got, slow.submit(i, side, qty, price),
                                 f"seed {seed}, order {i}")


if __name__ == "__main__":
    unittest.main()
