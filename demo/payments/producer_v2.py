"""Producer, proposed release: structured amount with currency."""

from decimal import Decimal


def payment_authorized(payment_id: str, amount_minor: int, currency: str = "USD") -> dict:
    value = (Decimal(amount_minor) / 100).quantize(Decimal("0.01"))
    return {"type": "payment_authorized", "payment_id": payment_id,
            "amount": {"value": str(value), "currency": currency}}
