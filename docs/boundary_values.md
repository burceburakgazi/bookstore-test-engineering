
# Boundary Value Analysis

## 1. Objective

Boundary Value Analysis targets values immediately below,
at, and immediately above critical input boundaries.

A three-point boundary strategy is used for integer
inputs where the selected values are within the required
input domain.

## 2. Pricing Boundaries

### 2.1 Subtotal Validity

| Case ID | Subtotal | Expected behavior | Requirements |
|---|---:|---|---|
| BVA-01 | -1 | ValueError | PR-01 |
| BVA-02 | 0 | Valid subtotal | PR-02 |
| BVA-03 | 1 | Valid subtotal | PR-02 |

These values are applied to discount_rate, shipping_fee,
and order_total as appropriate.

### 2.2 Premium Discount Threshold

Preconditions: premium=True, coupon=False.

| Case ID | Subtotal | Expected discount | Requirements |
|---|---:|---:|---|
| BVA-04 | 9999 | 10% | PR-04 |
| BVA-05 | 10000 | 15% | PR-03 |
| BVA-06 | 10001 | 15% | PR-03 |

### 2.3 Free Shipping Threshold

Preconditions: premium=False, express=False.

| Case ID | Subtotal | Expected shipping | Requirements |
|---|---:|---:|---|
| BVA-07 | 14999 | 1000 | PR-11 |
| BVA-08 | 15000 | 0 | PR-08 |
| BVA-09 | 15001 | 0 | PR-08 |

Additional flag combinations verify that free shipping
takes precedence over premium and express shipping.

### 2.4 Discount Rounding

Preconditions: premium=False, coupon=True, express=False.

| Case ID | Subtotal | Discount amount | Expected total |
|---|---:|---:|---:|
| BVA-10 | 19 | 0 | 1019 |
| BVA-11 | 20 | 1 | 1019 |
| BVA-12 | 21 | 1 | 1020 |

These cases verify the integer-cent rounding behavior
specified by PR-12 and PR-13.

## 3. Inventory Boundaries

### 3.1 Minimum Order Quantity

Preconditions: existing SKU, stock=5, unit_price=2000,
unique order ID.

| Case ID | Quantity | Expected behavior | Requirements |
|---|---:|---|---|
| BVA-13 | -1 | ValueError | IN-03, IN-07, IN-08 |
| BVA-14 | 0 | ValueError | IN-03, IN-07, IN-08 |
| BVA-15 | 1 | Accepted; stock=4 | IN-03, IN-09 |

### 3.2 Minimum Unit Price

Preconditions: existing SKU, stock=5, quantity=1,
unique order ID, standard customer, no coupon or express.

| Case ID | Unit price | Expected behavior | Requirements |
|---|---:|---|---|
| BVA-16 | -1 | ValueError | IN-04, IN-07, IN-08 |
| BVA-17 | 0 | ValueError | IN-04, IN-07, IN-08 |
| BVA-18 | 1 | Accepted; total=1001 | IN-04, IN-10 |

### 3.3 Available Stock Boundary

Preconditions: existing SKU, stock=5, unit_price=2000,
unique order ID.

| Case ID | Quantity | Expected behavior | Requirements |
|---|---:|---|---|
| BVA-19 | 4 | Accepted; stock=1 | IN-05, IN-09 |
| BVA-20 | 5 | Accepted; stock=0 | IN-06, IN-09 |
| BVA-21 | 6 | ValueError; stock=5 | IN-05, IN-07, IN-08 |

### 3.4 Minimum Initial Stock

Preconditions: quantity=1, unit_price=2000, existing SKU,
unique order ID.

| Case ID | Initial stock | Expected behavior | Requirements |
|---|---:|---|---|
| BVA-22 | 0 | ValueError; stock=0 | IN-05, IN-07, IN-08 |
| BVA-23 | 1 | Accepted; stock=0 | IN-06, IN-09 |

Negative initial stock is outside the specified domain.
Therefore, a two-point in-domain boundary strategy is
used for the minimum initial stock.

## 4. Assertion Strategy

Valid cases verify exact return values and resulting
application state where applicable.

Invalid cases verify both exception types and the
preservation of inventory and order records.

## 5. Boundary Selection Rationale

The selected values target:

- Invalid-to-valid input transitions.
- Discount rate changes.
- Free shipping eligibility.
- Integer discount rounding transitions.
- Minimum valid order quantity and unit price.
- Exact-stock acceptance.
- Insufficient-stock rejection.

All expected results are derived from the functional
specification rather than the current implementation.
