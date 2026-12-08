
from copy import deepcopy

import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    """Create an isolated bookstore for each test case."""
    return Bookstore({"A": 5, "B": 10, "C": 0})


# Valid quantity boundaries
@pytest.mark.parametrize(
    "quantity, expected_stock, expected_total",
    [
        pytest.param(1, 4, 3000, id="BVA-15"),
        pytest.param(2, 3, 5000, id="EP-Q03"),
        pytest.param(4, 1, 9000, id="BVA-19"),
        pytest.param(5, 0, 11000, id="BVA-20"),
    ],
)
def test_valid_order_quantities(
    shop, quantity, expected_stock, expected_total
):
    """IN-03, IN-05, IN-06, IN-09 through IN-11."""
    total = shop.place("O1", "A", quantity, 2000)

    assert total == expected_total
    assert shop.stock["A"] == expected_stock
    assert shop.stock["B"] == 10
    assert shop.stock["C"] == 0

    assert shop.orders == {
        "O1": {
            "sku": "A",
            "quantity": quantity,
            "total": expected_total,
            "status": "PLACED",
        }
    }


# Invalid quantity boundaries and equivalence partitions
@pytest.mark.parametrize(
    "quantity",
    [
        pytest.param(-2, id="EP-Q01"),
        pytest.param(-1, id="BVA-13"),
        pytest.param(0, id="BVA-14"),
        pytest.param(6, id="BVA-21"),
        pytest.param(8, id="EP-Q05"),
    ],
)
def test_invalid_order_quantities(shop, quantity):
    """IN-03, IN-05, IN-07, IN-08."""
    initial_stock = deepcopy(shop.stock)
    initial_orders = deepcopy(shop.orders)

    with pytest.raises(ValueError):
        shop.place("O1", "A", quantity, 2000)

    assert shop.stock == initial_stock
    assert shop.orders == initial_orders


# Invalid unit price partitions and boundaries
@pytest.mark.parametrize(
    "unit_price",
    [
        pytest.param(-100, id="EP-P01"),
        pytest.param(-1, id="BVA-16"),
        pytest.param(0, id="BVA-17"),
    ],
)
def test_invalid_unit_prices(shop, unit_price):
    """IN-04, IN-07, IN-08."""
    initial_stock = deepcopy(shop.stock)
    initial_orders = deepcopy(shop.orders)

    with pytest.raises(ValueError):
        shop.place("O1", "A", 1, unit_price)

    assert shop.stock == initial_stock
    assert shop.orders == initial_orders


def test_minimum_valid_unit_price(shop):
    """BVA-18: IN-04, IN-09, IN-10, IN-11."""
    total = shop.place("O1", "A", 1, 1)

    assert total == 1001
    assert shop.stock["A"] == 4
    assert shop.orders["O1"]["total"] == 1001
    assert shop.orders["O1"]["status"] == "PLACED"


def test_order_from_empty_stock(shop):
    """BVA-22: IN-05, IN-07, IN-08."""
    initial_stock = deepcopy(shop.stock)
    initial_orders = deepcopy(shop.orders)

    with pytest.raises(ValueError):
        shop.place("O1", "C", 1, 2000)

    assert shop.stock == initial_stock
    assert shop.orders == initial_orders


def test_order_from_single_unit_stock():
    """BVA-23: IN-06, IN-09, IN-10, IN-11."""
    shop = Bookstore({"A": 1})

    total = shop.place("O1", "A", 1, 2000)

    assert total == 3000
    assert shop.stock["A"] == 0
    assert shop.orders["O1"]["status"] == "PLACED"


def test_unknown_sku_rejected(shop):
    """EP-I05: IN-02, IN-07, IN-08."""
    initial_stock = deepcopy(shop.stock)
    initial_orders = deepcopy(shop.orders)

    with pytest.raises(ValueError):
        shop.place("O1", "UNKNOWN", 1, 2000)

    assert shop.stock == initial_stock
    assert shop.orders == initial_orders


def test_duplicate_order_id_rejected(shop):
    """EP-I07, ST-04: IN-01, IN-07, IN-08."""
    shop.place("O1", "A", 1, 2000)

    initial_stock = deepcopy(shop.stock)
    initial_orders = deepcopy(shop.orders)

    with pytest.raises(ValueError):
        shop.place("O1", "B", 2, 3000)

    assert shop.stock == initial_stock
    assert shop.orders == initial_orders


def test_invalid_order_preserves_existing_orders(shop):
    """IN-08: Verify inventory and order atomicity."""
    shop.place("O1", "A", 1, 2000)

    initial_stock = deepcopy(shop.stock)
    initial_orders = deepcopy(shop.orders)

    with pytest.raises(ValueError):
        shop.place("O2", "B", 11, 2000)

    assert shop.stock == initial_stock
    assert shop.orders == initial_orders
    assert "O2" not in shop.orders


# Integration between inventory and pricing
@pytest.mark.parametrize(
    "premium, coupon, express, expected_total",
    [
        pytest.param(
            False, False, False, 7000, id="INV-P01"
        ),
        pytest.param(
            False, True, False, 6700, id="INV-P02"
        ),
        pytest.param(
            False, False, True, 7500, id="INV-P03"
        ),
        pytest.param(
            True, False, False, 5900, id="INV-P04"
        ),
        pytest.param(
            True, True, True, 5900, id="INV-P05"
        ),
    ],
)
def test_order_pricing_integration(
    shop, premium, coupon, express, expected_total
):
    """IN-09 through IN-11, PR-07, PR-12."""
    total = shop.place(
        "O1",
        "A",
        2,
        3000,
        premium=premium,
        coupon=coupon,
        express=express,
    )

    assert total == expected_total
    assert shop.stock["A"] == 3
    assert shop.orders["O1"]["total"] == expected_total
    assert shop.orders["O1"]["status"] == "PLACED"


def test_multiple_orders_same_sku(shop):
    """IN-01, IN-09, IN-10, IN-11."""
    first_total = shop.place("O1", "A", 1, 2000)
    second_total = shop.place("O2", "A", 2, 2000)

    assert first_total == 3000
    assert second_total == 5000
    assert shop.stock["A"] == 2
    assert len(shop.orders) == 2

    assert shop.orders["O1"]["status"] == "PLACED"
    assert shop.orders["O2"]["status"] == "PLACED"


def test_orders_for_different_skus(shop):
    """IN-02, IN-09: Verify SKU-level stock isolation."""
    shop.place("O1", "A", 2, 2000)
    shop.place("O2", "B", 3, 1000)

    assert shop.stock == {
        "A": 3,
        "B": 7,
        "C": 0,
    }

    assert shop.orders["O1"]["sku"] == "A"
    assert shop.orders["O2"]["sku"] == "B"
    assert len(shop.orders) == 2


def test_insufficient_remaining_stock(shop):
    """IN-05, IN-07, IN-08."""
    shop.place("O1", "A", 3, 2000)

    initial_stock = deepcopy(shop.stock)
    initial_orders = deepcopy(shop.orders)

    with pytest.raises(ValueError):
        shop.place("O2", "A", 3, 2000)

    assert shop.stock == initial_stock
    assert shop.orders == initial_orders
