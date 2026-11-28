from src.events import product_updated

def test_shape(product):
    e = product_updated(product)
    assert e["price"]["amount_minor"] == product.price_minor
