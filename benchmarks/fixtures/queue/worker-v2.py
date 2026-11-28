# New worker supports only the new shape in this proposed change.
def process(event: dict) -> None:
    amount = event["amount"]
    amount_minor = int(round(amount["value"] * 100))
    settle(event["payment_id"], amount_minor)
