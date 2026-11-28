# inventory v2 (this release)
def on_reserve(msg):
    if msg.get("version") == 2:
        for wh, items in msg["warehouses"].items():
            for item in items:
                reserve_at(wh, item["sku"], item["qty"], msg["order_id"])
    else:
        for item in msg["items"]:
            reserve(item["sku"], item["qty"], msg["order_id"])
