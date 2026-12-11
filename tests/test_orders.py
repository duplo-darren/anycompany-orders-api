from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_healthz():
    assert client.get("/healthz").status_code == 200


def test_list_and_get():
    orders = client.get("/orders").json()
    assert len(orders) == 40
    assert client.get(f"/orders/{orders[0]['id']}").status_code == 200
    assert client.get("/orders/9999").status_code == 404


def test_create_validates():
    ok = client.post("/orders", json={"customer": "Test", "currency": "USD",
                                      "lines": [{"sku": "ANL-PLAT", "quantity": 2, "unit_price": "10.00"}]})
    assert ok.status_code == 201 and ok.json()["total"] == "20.00"
    bad = client.post("/orders", json={"customer": "Test", "currency": "XXX", "lines": []})
    assert bad.status_code == 422


def test_export_csv():
    r = client.get("/orders/export", params={"placed_from": "2026-09-01", "placed_to": "2026-09-30"})
    assert r.status_code == 200 and r.headers["content-type"].startswith("text/csv")
    lines = r.text.strip().splitlines()
    assert lines[0] == "id,placed_on,customer,currency,status,total" and len(lines) > 1


def test_export_rejects_reversed_range():
    r = client.get("/orders/export", params={"placed_from": "2026-10-01", "placed_to": "2026-09-01"})
    assert r.status_code == 400
