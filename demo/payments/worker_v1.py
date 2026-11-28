"""Settlement worker, current release."""


def process(event: dict, ledger: list) -> None:
    ledger.append((event["payment_id"], event["amount_minor"]))
