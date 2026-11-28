def product_updated(product):
    return {
        "product_id": product.id,
        "price_cents": product.price_minor,  # deprecated 2025-03
        "price": {"amount_minor": product.price_minor, "currency": product.currency},
        "updated_at": product.updated_at.isoformat(),
    }
