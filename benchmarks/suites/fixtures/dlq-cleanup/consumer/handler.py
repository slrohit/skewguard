# Proposed (after this PR).
def handle(event: dict) -> None:
    dims = event["package"]["dimensions_cm"]
    book_carrier(event["shipment_id"], dims["l"], dims["w"], dims["h"])
