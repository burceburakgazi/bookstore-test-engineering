import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    """Create an independent bookstore for each test."""
    return Bookstore({"A": 5})


def test_place_order(shop):
    """Place an order and verify the remaining inventory."""
    total = shop.place("O1", "A", 2, 2000)

    assert total == 5000
    assert shop.stock["A"] == 3
    assert shop.orders["O1"]["status"] == "PLACED"


def test_initial_inventory(shop):
    """Verify the expected initial inventory."""
    assert shop.stock["A"] == 5
    assert shop.orders == {}