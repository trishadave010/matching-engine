from pathlib import Path
from typing import Literal, Optional

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from engine.order import Order, Side
from engine.order_book import OrderBook
from engine.snapshot import snapshot

STATIC_DIR = Path(__file__).parent / "static"


class OrderIn(BaseModel):
    side: Literal["buy", "sell"]
    price: Optional[float] = Field(default=None, gt=0)   # leave out for a market order
    quantity: int = Field(gt=0)


def create_app():
    app = FastAPI(title="Matching Engine")
    book = OrderBook()
    recent_trades = []      # newest first
    clients = set()         # connected WebSocket clients

    def state():
        return {"book": snapshot(book), "trades": recent_trades[:20]}

    async def broadcast():
        message = state()
        for client in list(clients):
            try:
                await client.send_json(message)
            except Exception:
                clients.discard(client)

    @app.get("/")
    async def index():
        return FileResponse(STATIC_DIR / "index.html")

    @app.get("/book")
    async def get_book():
        return state()

    @app.post("/orders")
    async def place_order(body: OrderIn):
        order = Order(Side(body.side), body.price, body.quantity)
        trades = book.add_order(order)
        trade_dicts = [
            {"buy_id": t.buy_id, "sell_id": t.sell_id, "price": t.price, "quantity": t.quantity}
            for t in trades
        ]
        for trade in trade_dicts:
            recent_trades.insert(0, trade)
        del recent_trades[50:]
        await broadcast()
        return {"id": order.id, "trades": trade_dicts, "resting": order.id in book.orders}

    @app.delete("/orders/{order_id}")
    async def cancel_order(order_id: int):
        if not book.cancel_order(order_id):
            raise HTTPException(status_code=404, detail="Order not found or already filled")
        await broadcast()
        return {"cancelled": True}

    @app.websocket("/ws")
    async def websocket_endpoint(websocket: WebSocket):
        await websocket.accept()
        clients.add(websocket)
        try:
            await websocket.send_json(state())
            while True:
                await websocket.receive_text()      # keeps the connection open
        except WebSocketDisconnect:
            pass
        finally:
            clients.discard(websocket)

    return app


app = create_app()