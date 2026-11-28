"""Settlement worker, proposed release (as first written: new shape only)."""

from decimal import Decimal


def process(event: dict, ledger: list) -> None:
    amount_minor = int(Decimal(event["amount"]["value"]) * 100)
    ledger.append((event["payment_id"], amount_minor))
