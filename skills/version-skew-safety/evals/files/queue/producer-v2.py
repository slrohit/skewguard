# New producer payload shape.
def payment_authorized(payment_id: str, amount: float, currency: str) -> dict:
    return {
        "event_type": "payment_authorized",
        "event_version": 2,
        "payment_id": payment_id,
        "amount": {"value": amount, "currency": currency},
    }
