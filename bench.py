"""How many orders per second can the engine alone match?"""
import random
import time

from engine import Order, OrderBook

N = 200_000
rng = random.Random(1)
orders = [Order(i, rng.choice(["buy", "sell"]), rng.randint(1, 20),
                rng.randint(9950, 10050)) for i in range(N)]
book = OrderBook()
start = time.perf_counter()
for o in orders:
    book.submit(o)
print(f"{N / (time.perf_counter() - start):,.0f} orders per second")
