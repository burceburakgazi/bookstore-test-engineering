
import pytest

from bookstore.pricing import shipping_fee


# Complete decision table: S1-S8
@pytest.mark.parametrize(
    "subtotal, premium, express, expected",
    [
        pytest.param(20000, True, True, 0, id="DT-S01"),
        pytest.param(20000, True, False, 0, id="DT-S02"),
        pytest.param(20000, False, True, 0, id="DT-S03"),
        pytest.param(20000, False, False, 0, id="DT-S04"),
        pytest.param(5000, True, True, 500, id="DT-S05"),
        pytest.param(5000, True, False, 500, id="DT-S06"),
        pytest.param(5000, False, True, 1500, id="DT-S07"),
        pytest.param(5000, False, False, 1000, id="DT-S08"),
    ],
)
def test_shipping_decision_table(subtotal, premium, express, expected):
    """PR-08 through PR-11: Verify all shipping decision rules."""
    assert shipping_fee(subtotal, premium, express) == expected


# Boundary value analysis: free shipping threshold
@pytest.mark.parametrize(
    "subtotal, expected",
    [
        pytest.param(14999, 1000, id="BVA-07"),
        pytest.param(15000, 0, id="BVA-08"),
        pytest.param(15001, 0, id="BVA-09"),
    ],
)
def test_standard_shipping_threshold(subtotal, expected):
    """PR-08, PR-11: Verify the inclusive shipping threshold."""
    assert shipping_fee(subtotal, False, False) == expected


# Free shipping takes precedence over customer and express flags
@pytest.mark.parametrize("subtotal", [15000, 15001])
@pytest.mark.parametrize(
    "premium, express",
    [
        (True, True),
        (True, False),
        (False, True),
        (False, False),
    ],
)
def test_free_shipping_precedence(subtotal, premium, express):
    """PR-08: Verify free shipping regardless of other flags."""
    assert shipping_fee(subtotal, premium, express) == 0


# Negative subtotal partition
@pytest.mark.parametrize("subtotal", [-500, -1])
@pytest.mark.parametrize(
    "premium, express",
    [
        (True, True),
        (True, False),
        (False, True),
        (False, False),
    ],
)
def test_negative_shipping_subtotal(subtotal, premium, express):
    """PR-01: Reject negative subtotals regardless of flags."""
    with pytest.raises(ValueError):
        shipping_fee(subtotal, premium, express)


# Minimum valid subtotal boundary
@pytest.mark.parametrize("subtotal", [0, 1])
@pytest.mark.parametrize(
    "premium, express, expected",
    [
        (True, True, 500),
        (True, False, 500),
        (False, True, 1500),
        (False, False, 1000),
    ],
)
def test_minimum_valid_shipping_subtotal(
    subtotal, premium, express, expected
):
    """PR-02, PR-09 through PR-11: Verify valid lower boundaries."""
    assert shipping_fee(subtotal, premium, express) == expected
