# Ledger consumer, proposed in the same PR.
HANDLERS = {
    "points_earned": apply_earn,
    "points_redeemed": apply_redeem,
    "points_expired": apply_expiry,
}

def on_message(msg):
    event = msg.value
    handler = HANDLERS.get(event["type"])
    if handler is None:
        raise ValueError(f"unknown event type {event['type']}")
    handler(event)
    msg.commit()
