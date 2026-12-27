# Mini Exchange

Practice trading on a live order book. You get ₹1,00,000 of practice money and a
made-up stock, with simulated traders on the other side.

**Live demo:** https://mini-exchange-hiz5.onrender.com
(free hosting, so the first visit after a quiet spell can take about a minute)

This is a learning project. It is not connected to any real market or broker.

## What it does

- Market orders, limit orders and cancellations
- Price-time priority: best price first, and at the same price the oldest order first
- Shows how many shares are ahead of your waiting order
- Cash, shares, average price, and booked and open profit or loss
- Each visitor gets a private market over a WebSocket

## How it works

| Part | Where | Notes |
|---|---|---|
| Matching engine | `engine/book.py` | Two heaps; cancelled orders are removed lazily |
| Market and account rules | `engine/market.py` | Money is whole paise, never floats |
| Server | `server/main.py` | FastAPI and WebSocket |
| Screen | `web/src` | React, built with Vite |

The engine is tested against a slow, simple reference engine on 500 random
sequences of 300 orders each, including cancellations and market orders.

## Run it

```bash
pip install -r requirements.txt
uvicorn server.main:app --port 8000
```

Open http://127.0.0.1:8000. The built screen is in `web/dist`; after changing
`web/src`, run `npm install && npm run build` inside `web`.

Tests: `python -m unittest tests.test_book tests.test_market`

## Not done yet

- Trades are kept in memory, so a refresh starts a new market
- No database, options pricing or live price feed
- No short selling
