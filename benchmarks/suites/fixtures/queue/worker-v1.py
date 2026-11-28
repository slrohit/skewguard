# Settlement worker (current release).
def process(event: dict) -> None:
    amount_minor = event["amount_minor"]
    settle(event["payment_id"], amount_minor)
