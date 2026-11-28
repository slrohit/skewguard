# orders v2 (this release)
def request_reservation(order, bus):
    by_wh = {}
    for item in order.items:
        by_wh.setdefault(item.warehouse_id, []).append({"sku": item.sku, "qty": item.qty})
    bus.publish("inventory.reserve", {"version": 2, "order_id": order.id, "warehouses": by_wh})
