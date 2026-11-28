# Weekly CSV export for the fulfilment partner (runs from the v1 image until the batch cluster is upgraded).
def export(conn, out):
    for row in conn.execute("SELECT id, customer_id, shipping_notes FROM orders WHERE created_at > now() - interval '7 days'"):
        out.writerow(row)
