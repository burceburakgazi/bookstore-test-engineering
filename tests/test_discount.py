
import pytest

from bookstore.pricing import discount_rate


# Complete decision table: D1-D8
@pytest.mark.parametrize(
    "subtotal, premium, coupon, expected",
    [
        pytest.param(12000, True, True, 15, id="DT-D01"),
        pytest.param(12000, True, False, 15, id="DT-D02"),
        pytest.param(12000, False, True, 5, id="DT-D03"),
        pytest.param(12000, False, False, 0, id="DT-D04"),
        pytest.param(5000, True, True, 10, id="DT-D05"),
        pytest.param(5000, True, False, 10, id="DT-D06"),
        pytest.param(5000, False, True, 5, id="DT-D07"),
        pytest.param(5000, False, False, 0, id="DT-D08"),
    ],
)
def test_discount_decision_table(subtotal, premium, coupon, expected):
    """PR-03 through PR-07: Verify all discount decision rules."""
    assert discount_rate(subtotal, premium, coupon) == expected


# Boundary value analysis: premium discount threshold
@pytest.mark.parametrize(
    "subtotal, expected",
    [
        pytest.param(9999, 10, id="BVA-04"),
        pytest.param(10000, 15, id="BVA-05"),
        pytest.param(10001, 15, id="BVA-06"),
    ],
)
def test_premium_discount_threshold(subtotal, expected):
    """PR-03, PR-04: Verify the inclusive discount threshold."""
    assert discount_rate(subtotal, True, False) == expected


# Negative subtotal partition
@pytest.mark.parametrize("subtotal", [-500, -1])
@pytest.mark.parametrize(
    "premium, coupon",
    [
        (True, True),
        (True, False),
        (False, True),
        (False, False),
    ],
)
def test_negative_discount_subtotal(subtotal, premium, coupon):
    """PR-01: Reject negative subtotals regardless of flags."""
    with pytest.raises(ValueError):
        discount_rate(subtotal, premium, coupon)


# Minimum valid subtotal boundary
@pytest.mark.parametrize("subtotal", [0, 1])
@pytest.mark.parametrize(
    "premium, coupon, expected",
    [
        (True, True, 10),
        (True, False, 10),
        (False, True, 5),
        (False, False, 0),
    ],
)
def test_minimum_valid_discount_subtotal(
    subtotal, premium, coupon, expected
):
    """PR-02, PR-04 through PR-07: Verify valid lower boundaries."""
    assert discount_rate(subtotal, premium, coupon) == expected
