from fastapi.testclient import TestClient

from server import create_app


def make_client():
    return TestClient(create_app())


def test_place_resting_order_and_read_book():
    client = make_client()

    response = client.post("/orders", json={"side": "buy", "price": 100, "quantity": 10})

    assert response.status_code == 200
    assert response.json()["resting"] is True
    book = client.get("/book").json()["book"]
    assert book["bids"] == [{"price": 100, "quantity": 10}]


def test_matching_through_the_api():
    client = make_client()
    client.post("/orders", json={"side": "sell", "price": 100, "quantity": 5})

    response = client.post("/orders", json={"side": "buy", "price": 100, "quantity": 5})

    trades = response.json()["trades"]
    assert len(trades) == 1
    assert trades[0]["price"] == 100
    assert trades[0]["quantity"] == 5
    assert client.get("/book").json()["book"] == {"bids": [], "asks": []}


def test_market_order_through_the_api():
    client = make_client()
    client.post("/orders", json={"side": "sell", "price": 100, "quantity": 3})
    client.post("/orders", json={"side": "sell", "price": 101, "quantity": 5})

    response = client.post("/orders", json={"side": "buy", "quantity": 6})

    assert [(t["price"], t["quantity"]) for t in response.json()["trades"]] == [(100, 3), (101, 3)]


def test_cancel_through_the_api():
    client = make_client()
    order_id = client.post("/orders", json={"side": "buy", "price": 100, "quantity": 10}).json()["id"]

    assert client.delete(f"/orders/{order_id}").status_code == 200
    assert client.delete(f"/orders/{order_id}").status_code == 404
    assert client.get("/book").json()["book"]["bids"] == []


def test_invalid_orders_are_rejected():
    client = make_client()

    assert client.post("/orders", json={"side": "buy", "price": 100, "quantity": 0}).status_code == 422
    assert client.post("/orders", json={"side": "buy", "price": -5, "quantity": 1}).status_code == 422
    assert client.post("/orders", json={"side": "hold", "price": 100, "quantity": 1}).status_code == 422


def test_websocket_pushes_updates():
    client = make_client()

    with client.websocket_connect("/ws") as ws:
        first = ws.receive_json()
        assert first["book"] == {"bids": [], "asks": []}

        client.post("/orders", json={"side": "buy", "price": 100, "quantity": 10})
        update = ws.receive_json()

        assert update["book"]["bids"] == [{"price": 100, "quantity": 10}]