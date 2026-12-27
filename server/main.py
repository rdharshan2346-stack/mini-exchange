"""Web server: each visitor gets a private practice market over a WebSocket."""
import asyncio
import contextlib
import json
from pathlib import Path

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.staticfiles import StaticFiles

from engine.market import Market

TICK_SECONDS = 0.7
MAX_VISITORS = 60
visitors = 0

app = FastAPI(title="Mini Exchange")


@app.get("/health")
def health():
    return {"ok": True}


def handle(market: Market, raw: str) -> tuple[Market, dict]:
    """Run one command from the browser and describe what happened."""
    try:
        if len(raw) > 500:
            raise ValueError("Message too long.")
        data = json.loads(raw)
        kind = data.get("type")
        if kind == "order":
            price = data.get("price")
            if data.get("kind") == "limit" and price is None:
                raise ValueError("Enter a price for a limit order.")
            if data.get("kind") == "market":
                price = None
            return market, {"ok": True, "text": market.place(data.get("side"), data.get("qty"), price)}
        if kind == "cancel":
            return market, {"ok": True, "text": market.cancel(data.get("id"))}
        if kind == "reset":
            return Market(), {"ok": True, "text": "Started again with fresh practice money."}
        raise ValueError("Unknown command.")
    except ValueError as err:
        return market, {"ok": False, "text": str(err)}
    except (TypeError, AttributeError):
        return market, {"ok": False, "text": "That request was not understood."}


@app.websocket("/ws")
async def trade(ws: WebSocket):
    global visitors
    await ws.accept()
    if visitors >= MAX_VISITORS:
        await ws.close(code=1013)
        return
    visitors += 1
    inbox: asyncio.Queue[str | None] = asyncio.Queue(maxsize=20)

    async def read():
        try:
            while True:
                await inbox.put(await ws.receive_text())
        except (WebSocketDisconnect, KeyError, RuntimeError):
            await inbox.put(None)

    reader = asyncio.create_task(read())
    market = Market()
    loop = asyncio.get_running_loop()
    next_tick = loop.time()
    try:
        while True:
            try:
                raw = await asyncio.wait_for(inbox.get(), max(0, next_tick - loop.time()))
            except asyncio.TimeoutError:
                market.step()
                next_tick = loop.time() + TICK_SECONDS
                await ws.send_json({"type": "market", **market.snapshot()})
                continue
            if raw is None:
                break
            market, result = handle(market, raw)
            await ws.send_json({"type": "market", **market.snapshot()})
            await ws.send_json({"type": "result", **result})
            await asyncio.sleep(0.05)    # slows down anyone flooding orders
    except (WebSocketDisconnect, RuntimeError):
        pass
    finally:
        visitors -= 1
        reader.cancel()
        with contextlib.suppress(asyncio.CancelledError):
            await reader


dist = Path(__file__).resolve().parent.parent / "web" / "dist"
if dist.is_dir():
    app.mount("/", StaticFiles(directory=dist, html=True), name="web")
