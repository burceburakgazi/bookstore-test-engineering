from bookstore.orders import Bookstore


shared_shop = Bookstore({"A": 5})


def test_place_order():
    """Place an order and verify the remaining inventory."""
    total = shared_shop.place("O1", "A", 2, 2000)

    assert total == 5000
    assert shared_shop.stock["A"] == 3
    assert shared_shop.orders["O1"]["status"] == "PLACED"


def test_initial_inventory():
    """Verify the expected initial inventory."""
    assert shared_shop.stock["A"] == 5
    assert shared_shop.orders == {}