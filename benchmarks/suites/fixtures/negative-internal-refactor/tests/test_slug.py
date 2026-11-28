from src.slug import slugify

def test_basic():
    assert slugify("Héllo, World!") == "hello-world"
