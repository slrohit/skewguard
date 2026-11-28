"""Settlement worker, corrected: accepts both shapes. Deploy this before switching producers."""

from decimal import Decimal


def process(event: dict, ledger: list) -> None:
    if "amount" in event:
        amount_minor = int(Decimal(event["amount"]["value"]) * 100)
    else:
        amount_minor = event["amount_minor"]
    ledger.append((event["payment_id"], amount_minor))
