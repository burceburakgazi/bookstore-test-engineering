
from copy import deepcopy

import pytest

from bookstore.orders import Bookstore


@pytest.fixture
def shop():
    """Create an isolated bookstore."""
    return Bookstore({"A": 5, "B": 10})


@pytest.fixture
def placed_shop(shop):
    """Create a bookstore containing one placed order."""
    shop.place("O1", "A", 2, 2000)
    return shop


def test_place_creates_order(shop):
    """ST-01: IN-01, IN-09, IN-10, IN-11."""
    total = shop.place("O1", "A", 2, 2000)

    assert total == 5000
    assert shop.stock == {"A": 3, "B": 10}

    assert shop.orders == {
        "O1": {
            "sku": "A",
            "quantity": 2,
            "total": 5000,
            "status": "PLACED",
        }
    }


def test_ship_placed_order(placed_shop):
    """ST-05, SQ-01: LC-01, LC-02, LC-03."""
    initial_stock = deepcopy(placed_shop.stock)
    expected_orders = deepcopy(placed_shop.orders)
    expected_orders["O1"]["status"] = "SHIPPED"

    placed_shop.ship("O1")

    assert placed_shop.stock == initial_stock
    assert placed_shop.orders == expected_orders


def test_cancel_placed_order(placed_shop):
    """ST-06, SQ-02: LC-04, LC-05, LC-06."""
    expected_orders = deepcopy(placed_shop.orders)
    expected_orders["O1"]["status"] = "CANCELLED"

    placed_shop.cancel("O1")

    assert placed_shop.stock == {"A": 5, "B": 10}
    assert placed_shop.orders == expected_orders


# Unknown order ID transitions
@pytest.mark.parametrize(
    "operation",
    [
        pytest.param("ship", id="ST-02"),
        pytest.param("cancel", id="ST-03"),
    ],
)
def test_unknown_order_transition(shop, operation):
    """LC-11, LC-12: Unknown order IDs raise KeyError."""
    initial_stock = deepcopy(shop.stock)
    initial_orders = deepcopy(shop.orders)

    with pytest.raises(KeyError):
        getattr(shop, operation)("UNKNOWN")

    assert shop.stock == initial_stock
    assert shop.orders == initial_orders


# Invalid operations on terminal states
@pytest.mark.parametrize(
    "terminal_operation, expected_status, invalid_operation",
    [
        pytest.param(
            "ship", "SHIPPED", "ship", id="ST-08"
        ),
        pytest.param(
            "ship", "SHIPPED", "cancel", id="ST-09"
        ),
        pytest.param(
            "cancel", "CANCELLED", "ship", id="ST-11"
        ),
        pytest.param(
            "cancel", "CANCELLED", "cancel", id="ST-12"
        ),
    ],
)
def test_terminal_state_transition(
    placed_shop,
    terminal_operation,
    expected_status,
    invalid_operation,
):
    """LC-06 through LC-10: Reject terminal transitions."""
    getattr(placed_shop, terminal_operation)("O1")

    assert placed_shop.orders["O1"]["status"] == expected_status

    initial_stock = deepcopy(placed_shop.stock)
    initial_orders = deepcopy(placed_shop.orders)

    with pytest.raises(ValueError):
        getattr(placed_shop, invalid_operation)("O1")

    assert placed_shop.stock == initial_stock
    assert placed_shop.orders == initial_orders


# Order IDs cannot be reused in any existing state
@pytest.mark.parametrize(
    "initial_operation, expected_status",
    [
        pytest.param(None, "PLACED", id="ST-04"),
        pytest.param("ship", "SHIPPED", id="ST-07"),
        pytest.param("cancel", "CANCELLED", id="ST-10"),
    ],
)
def test_duplicate_order_id_across_states(
    placed_shop, initial_operation, expected_status
):
    """IN-01, IN-07, IN-08."""
    if initial_operation is not None:
        getattr(placed_shop, initial_operation)("O1")

    assert placed_shop.orders["O1"]["status"] == expected_status

    initial_stock = deepcopy(placed_shop.stock)
    initial_orders = deepcopy(placed_shop.orders)

    with pytest.raises(ValueError):
        placed_shop.place("O1", "B", 1, 3000)

    assert placed_shop.stock == initial_stock
    assert placed_shop.orders == initial_orders


def test_cancellation_restores_stock_exactly_once(placed_shop):
    """SQ-03: LC-05, LC-06, LC-08 through LC-10."""
    assert placed_shop.stock["A"] == 3

    placed_shop.cancel("O1")

    assert placed_shop.stock["A"] == 5
    assert placed_shop.orders["O1"]["status"] == "CANCELLED"

    initial_stock = deepcopy(placed_shop.stock)
    initial_orders = deepcopy(placed_shop.orders)

    with pytest.raises(ValueError):
        placed_shop.cancel("O1")

    assert placed_shop.stock == initial_stock
    assert placed_shop.orders == initial_orders


def test_cancel_does_not_affect_other_orders(shop):
    """LC-05, LC-06: Verify independent order state."""
    shop.place("O1", "A", 2, 2000)
    shop.place("O2", "A", 1, 2000)
    shop.place("O3", "B", 3, 2000)

    expected_orders = deepcopy(shop.orders)
    expected_orders["O1"]["status"] = "CANCELLED"

    shop.cancel("O1")

    assert shop.stock == {"A": 4, "B": 7}
    assert shop.orders == expected_orders


def test_ship_does_not_affect_other_orders(shop):
    """LC-02, LC-03: Verify independent order state."""
    shop.place("O1", "A", 2, 2000)
    shop.place("O2", "B", 3, 2000)

    initial_stock = deepcopy(shop.stock)
    expected_orders = deepcopy(shop.orders)
    expected_orders["O1"]["status"] = "SHIPPED"

    shop.ship("O1")

    assert shop.stock == initial_stock
    assert shop.orders == expected_orders


def test_cancel_releases_stock_for_new_order(placed_shop):
    """LC-06, IN-01, IN-09: Verify inventory reuse."""
    placed_shop.cancel("O1")

    total = placed_shop.place("O2", "A", 4, 2000)

    assert total == 9000
    assert placed_shop.stock == {"A": 1, "B": 10}
    assert placed_shop.orders["O1"]["status"] == "CANCELLED"
    assert placed_shop.orders["O2"]["status"] == "PLACED"


@pytest.mark.parametrize("operation", ["ship", "cancel"])
def test_unknown_order_preserves_existing_records(
    placed_shop, operation
):
    """LC-11, LC-12: Verify unknown-order integrity."""
    initial_stock = deepcopy(placed_shop.stock)
    initial_orders = deepcopy(placed_shop.orders)

    with pytest.raises(KeyError):
        getattr(placed_shop, operation)("UNKNOWN")

    assert placed_shop.stock == initial_stock
    assert placed_shop.orders == initial_orders
