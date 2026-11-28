def load_invoice(row):
    return {"id": row["id"], "amount_minor": row["amount_minor"]}
