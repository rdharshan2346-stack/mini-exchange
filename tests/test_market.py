"""Your account must stay correct whatever you click."""
import random
import unittest

from engine.market import START_CASH, Market


class AccountTests(unittest.TestCase):
    def test_random_clicking_never_breaks_the_account(self):
        for seed in range(100):
            rng, m = random.Random(seed), Market(seed)
            for _ in range(300):
                r = rng.random()
                try:
                    if r < 0.35:
                        m.step()
                    elif r < 0.9:
                        price = None if rng.random() < 0.5 else m.last + rng.randint(-10, 10) * 5
                        m.place(rng.choice(["buy", "sell"]), rng.randint(1, 120), price)
                    elif m.my_orders():
                        m.cancel(rng.choice(m.my_orders()).id)
                except ValueError:
                    pass
                self.assertGreaterEqual(m.cash, 0, f"seed {seed}")
                self.assertGreaterEqual(m.shares, 0, f"seed {seed}")
                a = m.snapshot()["account"]
                self.assertEqual(a["total"] - START_CASH,
                                 a["realized"] + a["unrealized"], f"seed {seed}")

    def test_cannot_sell_what_you_do_not_own(self):
        with self.assertRaises(ValueError):
            Market(1).place("sell", 1)

    def test_queue_position_shrinks_to_zero_at_a_new_best_price(self):
        m = Market(2)
        best_bid = m.book.depth(1)["bids"][0][0]
        best_ask = m.book.depth(1)["asks"][0][0]
        if best_ask - best_bid > 5:
            m.place("buy", 1, best_bid + 5)
            self.assertEqual(m.snapshot()["orders"][0]["ahead"], 0)

    def test_rejects_strange_input(self):
        m = Market(3)
        for args in (("buy", True), ("buy", 1.5), ("buy", 0), ("buy", "5"),
                     ("buy", 1, 0), ("buy", 1, 1.5), ("x", 1)):
            with self.assertRaises(ValueError):
                m.place(*args)


if __name__ == "__main__":
    unittest.main()
