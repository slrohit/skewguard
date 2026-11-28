def list_transactions(account_id, cursor=None, limit=100):
    after = decode(cursor) if cursor else None
    rows = query_page(account_id, after, limit)
    return {"items": rows, "next_cursor": encode_next(rows)}
