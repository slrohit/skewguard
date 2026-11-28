# inventory v1 (current)
def on_reserve(msg):
    for item in msg["items"]:
        reserve(item["sku"], item["qty"], msg["order_id"])
