"""In-memory order store, seeded with sample data (the demo has no database)."""
from datetime import date, timedelta
from decimal import Decimal
from threading import Lock

from app.models import Order, OrderCreate, OrderLine

_SKUS = [("ANL-PLAT", Decimal("1200.00")), ("PROP-DATA", Decimal("450.00")), ("MKT-INS", Decimal("300.00"))]
_CUSTOMERS = ["Harbor Point REIT", "Atlas Office Trust", "Cedar Residential", "Summit Hotels", "Granite Retail"]


def _total(lines: list[OrderLine]) -> Decimal:
    return sum((l.unit_price * l.quantity for l in lines), Decimal("0")).quantize(Decimal("0.01"))


class Store:
    def __init__(self) -> None:
        self._lock = Lock()
        self._orders: dict[int, Order] = {}
        start = date(2026, 9, 1)
        for i in range(1, 41):
            sku, price = _SKUS[i % 3]
            lines = [OrderLine(sku=sku, quantity=1 + i % 4, unit_price=price)]
            self._orders[i] = Order(id=i, customer=_CUSTOMERS[i % 5], currency="USD", lines=lines,
                                    placed_on=start + timedelta(days=2 * i), status="shipped" if i % 3 else "open",
                                    total=_total(lines))

    def list(self, status: str | None = None, placed_from: date | None = None, placed_to: date | None = None) -> list[Order]:
        out = list(self._orders.values())
        if status:
            out = [o for o in out if o.status == status]
        if placed_from:
            out = [o for o in out if o.placed_on >= placed_from]
        if placed_to:
            out = [o for o in out if o.placed_on <= placed_to]
        return sorted(out, key=lambda o: o.id)

    def get(self, order_id: int) -> Order | None:
        return self._orders.get(order_id)

    def create(self, body: OrderCreate) -> Order:
        with self._lock:
            new_id = max(self._orders, default=0) + 1
            order = Order(id=new_id, placed_on=date.today(), status="open", total=_total(body.lines), **body.model_dump())
            self._orders[new_id] = order
            return order


STORE = Store()
