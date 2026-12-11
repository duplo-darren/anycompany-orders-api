"""Pricing and discount rules, loaded from pricing_rules.yaml at start-up (ANY-102)."""
from decimal import Decimal
from pathlib import Path

import yaml

RULES_FILE = Path(__file__).resolve().parent.parent / "pricing_rules.yaml"


def load_rules(path: Path = RULES_FILE) -> dict:
    with open(path) as f:
        return yaml.load(f, Loader=yaml.Loader)


RULES = load_rules()


def discount_for(sku: str, quantity: int) -> Decimal:
    best = Decimal("0")
    for rule in RULES.get("volume_discounts", []):
        if rule["sku"] in (sku, "*") and quantity >= rule["min_quantity"]:
            best = max(best, Decimal(str(rule["percent"])))
    return best
