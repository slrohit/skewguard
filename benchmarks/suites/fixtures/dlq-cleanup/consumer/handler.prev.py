# Current release.
def handle(event: dict) -> None:
    if event.get("schema_version", 1) >= 2:
        dims = event["package"]["dimensions_cm"]
        return book_carrier(event["shipment_id"], dims["l"], dims["w"], dims["h"])
    # v1 payload: flat inch dimensions
    return book_carrier(event["shipment_id"],
                        event["length_in"] * 2.54, event["width_in"] * 2.54, event["height_in"] * 2.54)
