
import pytest

from bookstore.pricing import order_total


# Representative order total calculations
@pytest.mark.parametrize(
    "subtotal, premium, coupon, express, expected",
    [
        pytest.param(
            5000, False, False, False, 6000, id="OT-01"
        ),
        pytest.param(
            5000, False, True, False, 5750, id="OT-02"
        ),
        pytest.param(
            5000, False, False, True, 6500, id="OT-03"
        ),
        pytest.param(
            5000, True, False, False, 5000, id="OT-04"
        ),
        pytest.param(
            5000, True, True, True, 5000, id="OT-05"
        ),
        pytest.param(
            12000, True, False, False, 10700, id="OT-06"
        ),
        pytest.param(
            20000, True, True, True, 17000, id="OT-07"
        ),
        pytest.param(
            20000, False, True, True, 19000, id="OT-08"
        ),
        pytest.param(
            20000, False, False, False, 20000, id="OT-09"
        ),
    ],
)
def test_order_total_calculation(
    subtotal, premium, coupon, express, expected
):
    """PR-07, PR-12: Verify integrated pricing calculations."""
    assert order_total(
        subtotal, premium, coupon, express
    ) == expected


# Discount rounding boundaries
@pytest.mark.parametrize(
    "subtotal, expected",
    [
        pytest.param(19, 1019, id="BVA-10"),
        pytest.param(20, 1019, id="BVA-11"),
        pytest.param(21, 1020, id="BVA-12"),
    ],
)
def test_discount_rounding(subtotal, expected):
    """PR-13: Verify that discount amounts are rounded down."""
    assert order_total(subtotal, False, True, False) == expected


# Shipping must use the original subtotal
@pytest.mark.parametrize(
    "subtotal, premium, coupon, express, expected",
    [
        (15000, True, False, False, 12750),
        (15000, True, True, True, 12750),
        (15000, False, True, False, 14250),
        (15000, False, True, True, 14250),
    ],
)
def test_shipping_uses_original_subtotal(
    subtotal, premium, coupon, express, expected
):
    """PR-14: Verify shipping eligibility before discount."""
    assert order_total(
        subtotal, premium, coupon, express
    ) == expected


# Invalid subtotal boundaries
@pytest.mark.parametrize("subtotal", [-500, -1])
def test_negative_order_total_subtotal(subtotal):
    """PR-01: Reject negative subtotals."""
    with pytest.raises(ValueError):
        order_total(subtotal, False, False, False)


# Minimum valid subtotal boundaries
@pytest.mark.parametrize(
    "subtotal, expected",
    [
        (0, 1000),
        (1, 1001),
    ],
)
def test_minimum_valid_order_total(subtotal, expected):
    """PR-02, PR-12: Verify the minimum valid subtotal."""
    assert order_total(
        subtotal, False, False, False
    ) == expected

@pytest.mark.parametrize(
    "subtotal, expected_total",
    [
        pytest.param(5000, 6250, id="M17-01"),
        pytest.param(14999, 15750, id="M17-02"),
        pytest.param(15000, 14250, id="M17-03"),
    ],
)
def test_coupon_preserves_express_shipping(
    subtotal, expected_total
):
    """PR-05, PR-08, PR-10, PR-12: Verify coupon and express interaction."""
    assert order_total(
        subtotal,
        False,
        True,
        True,
    ) == expected_total