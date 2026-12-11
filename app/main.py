"""AnyCompany orders API."""
import csv
import io
import json
import logging
import os
from datetime import date

from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import Response

from app.models import Order, OrderCreate
from app.store import STORE


class JsonFormatter(logging.Formatter):
    def format(self, record):
        return json.dumps({"level": record.levelname, "logger": record.name, "msg": record.getMessage()})


_handler = logging.StreamHandler()
_handler.setFormatter(JsonFormatter())
logging.basicConfig(level=logging.INFO, handlers=[_handler])
log = logging.getLogger("orders-api")

app = FastAPI(title="AnyCompany orders API", version=os.environ.get("SERVICE_SHA", "dev")[:12])


@app.get("/healthz")
def healthz() -> dict:
    return {"ok": True, "stage": os.environ.get("SERVICE_STAGE", "local"), "sha": os.environ.get("SERVICE_SHA", "local")}


@app.get("/orders", response_model=list[Order])
def list_orders(status: str | None = None, placed_from: date | None = None, placed_to: date | None = None) -> list[Order]:
    return STORE.list(status=status, placed_from=placed_from, placed_to=placed_to)


@app.get("/orders/export")
def export_orders(placed_from: date = Query(...), placed_to: date = Query(...)) -> Response:
    """CSV of orders placed in [placed_from, placed_to] for Finance (ANY-101)."""
    if placed_to < placed_from:
        raise HTTPException(status_code=400, detail="placed_to must be on or after placed_from")
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["id", "placed_on", "customer", "currency", "status", "total"])
    rows = STORE.list(placed_from=placed_from, placed_to=placed_to)
    for o in rows:
        writer.writerow([o.id, o.placed_on.isoformat(), o.customer, o.currency, o.status, f"{o.total:.2f}"])
    log.info("orders exported from=%s to=%s rows=%s", placed_from, placed_to, len(rows))
    return Response(content=buf.getvalue(), media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="orders-{placed_from}-{placed_to}.csv"'})


@app.get("/orders/{order_id}", response_model=Order)
def get_order(order_id: int) -> Order:
    order = STORE.get(order_id)
    if order is None:
        raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
    return order


@app.post("/orders", response_model=Order, status_code=201)
def create_order(body: OrderCreate) -> Order:
    order = STORE.create(body)
    log.info("order created id=%s customer=%s total=%s", order.id, order.customer, order.total)
    return order
