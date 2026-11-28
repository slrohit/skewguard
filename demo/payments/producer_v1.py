"""Producer, current release: integer minor units."""


def payment_authorized(payment_id: str, amount_minor: int) -> dict:
    return {"type": "payment_authorized", "payment_id": payment_id, "amount_minor": amount_minor}
