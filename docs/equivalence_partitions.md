
# Equivalence Partitioning

## 1. Objective

Equivalence Partitioning divides input domains into
classes whose members are expected to exhibit similar
behavior according to the functional specification.

Representative values are selected from valid and
invalid partitions to reduce redundant testing while
maintaining systematic functional coverage.

## 2. Pricing Partitions

### 2.1 Discount Subtotal

| Partition ID | Input domain | Validity | Representative | Expected behavior |
|---|---|---|---:|---|
| EP-D01 | subtotal < 0 | Invalid | -500 | ValueError |
| EP-D02 | subtotal = 0 | Valid | 0 | Apply applicable discount rate |
| EP-D03 | 0 < subtotal < 10000 | Valid | 5000 | Premium rate is 10% |
| EP-D04 | subtotal >= 10000 | Valid | 20000 | Premium rate is 15% |

### 2.2 Customer and Coupon Flags

| Partition ID | Condition | Validity | Expected behavior |
|---|---|---|---|
| EP-D05 | premium = True | Valid | Premium discount rules |
| EP-D06 | premium = False | Valid | Non-premium discount rules |
| EP-D07 | coupon = True | Valid | Coupon discount for non-premium customers |
| EP-D08 | coupon = False | Valid | No coupon discount |

The interaction between these conditions is examined
using complete and reduced decision tables.

### 2.3 Shipping Subtotal

| Partition ID | Input domain | Validity | Representative | Expected behavior |
|---|---|---|---:|---|
| EP-S01 | subtotal < 0 | Invalid | -500 | ValueError |
| EP-S02 | subtotal = 0 | Valid | 0 | Apply applicable paid shipping rule |
| EP-S03 | 0 < subtotal < 15000 | Valid | 7500 | Apply applicable paid shipping rule |
| EP-S04 | subtotal >= 15000 | Valid | 20000 | Free shipping |

### 2.4 Shipping Flags

| Partition ID | Condition | Validity | Expected behavior below threshold |
|---|---|---|---|
| EP-S05 | premium = True | Valid | Shipping costs 500 cents |
| EP-S06 | premium = False | Valid | Standard or express shipping |
| EP-S07 | express = True | Valid | Non-premium shipping costs 1500 cents |
| EP-S08 | express = False | Valid | Non-premium shipping costs 1000 cents |

## 3. Inventory Partitions

### 3.1 Order Quantity

Assume an existing SKU with five units in stock
and all other order parameters valid.

| Partition ID | Input domain | Validity | Representative | Expected behavior |
|---|---|---|---:|---|
| EP-Q01 | quantity < 0 | Invalid | -2 | ValueError |
| EP-Q02 | quantity = 0 | Invalid | 0 | ValueError |
| EP-Q03 | 0 < quantity < stock | Valid | 2 | Order accepted |
| EP-Q04 | quantity = stock | Valid | 5 | Order accepted; stock becomes zero |
| EP-Q05 | quantity > stock | Invalid | 8 | ValueError |

### 3.2 Unit Price

| Partition ID | Input domain | Validity | Representative | Expected behavior |
|---|---|---|---:|---|
| EP-P01 | unit_price < 0 | Invalid | -100 | ValueError |
| EP-P02 | unit_price = 0 | Invalid | 0 | ValueError |
| EP-P03 | unit_price > 0 | Valid | 2000 | Order accepted if other inputs are valid |

### 3.3 Initial Stock

| Partition ID | Input domain | Validity | Representative | Expected behavior |
|---|---|---|---:|---|
| EP-I01 | stock = 0 | Valid | 0 | Positive orders rejected |
| EP-I02 | stock > 0 | Valid | 5 | Orders accepted up to available stock |
| EP-I03 | stock < 0 | Out of scope | -1 | No required behavior specified |

### 3.4 SKU Existence

| Partition ID | Condition | Validity | Expected behavior |
|---|---|---|---|
| EP-I04 | Existing SKU | Valid | Continue order validation |
| EP-I05 | Unknown SKU | Invalid | ValueError |

### 3.5 Order ID Uniqueness

| Partition ID | Condition | Validity | Expected behavior |
|---|---|---|---|
| EP-I06 | Unique order ID | Valid | Continue order validation |
| EP-I07 | Duplicate order ID | Invalid | ValueError |

## 4. Invalid Order Side Effects

Every invalid order test must verify:

1. The expected ValueError is raised.
2. Inventory remains unchanged.
3. Existing order records remain unchanged.
4. No unintended order record is created.

## 5. Partition Refinement

Zero values and exact-stock quantities are deliberately
separated from their broader equivalence classes.

This refinement supports explicit testing of important
validity and business-rule boundaries.

Boolean interactions are addressed through decision
tables rather than treating individual flag partitions
as sufficient coverage.

## 6. Scope Limitations

Non-integer monetary values, non-Boolean flags, non-string
identifiers, and negative initial inventory are outside
the authoritative functional requirements.

No unsupported behavior is assumed for these inputs.
