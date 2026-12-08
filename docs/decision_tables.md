
# Decision Table Testing

## 1. Objective

Decision Table Testing is used to verify business rules
that depend on combinations of multiple input conditions.

Complete decision tables enumerate all Boolean condition
combinations. Reduced decision tables eliminate redundant
conditions using don't-care symbols while preserving
the required behavior.

## 2. Notation

- T: True
- F: False
- -: Don't care
- R: Decision rule

Negative subtotals are handled separately because they
are invalid and must raise ValueError regardless of
customer, coupon, or express flags.

All other rules assume subtotal >= 0.

## 3. Discount Decision Tables

### 3.1 Conditions

- C1: Subtotal >= 10000 cents
- C2: Premium customer
- C3: Coupon available

### 3.2 Complete Decision Table

Three Boolean conditions produce 2^3 = 8 combinations.

| Condition / Action | D1 | D2 | D3 | D4 | D5 | D6 | D7 | D8 |
|---|---|---|---|---|---|---|---|---|
| C1: Subtotal >= 10000 | T | T | T | T | F | F | F | F |
| C2: Premium | T | T | F | F | T | T | F | F |
| C3: Coupon | T | F | T | F | T | F | T | F |
| Discount rate | 15% | 15% | 5% | 0% | 10% | 10% | 5% | 0% |

### 3.3 Reduced Decision Table

| Condition / Action | DR1 | DR2 | DR3 | DR4 |
|---|---|---|---|---|
| C1: Subtotal >= 10000 | T | F | - | - |
| C2: Premium | T | T | F | F |
| C3: Coupon | - | - | T | F |
| Discount rate | 15% | 10% | 5% | 0% |

### 3.4 Rule Reduction Justification

| Reduced rule | Complete rules | Justification |
|---|---|---|
| DR1 | D1, D2 | Premium customers above or at the threshold receive 15% regardless of coupon availability. |
| DR2 | D5, D6 | Premium customers below the threshold receive 10% regardless of coupon availability. |
| DR3 | D3, D7 | Non-premium customers with a coupon receive 5% regardless of the threshold. |
| DR4 | D4, D8 | Non-premium customers without a coupon receive 0% regardless of the threshold. |

Premium and coupon discounts are mutually exclusive.
The coupon condition is irrelevant for premium customers.

The subtotal threshold does not affect discount rates
for non-premium customers.

The four reduced rules collectively represent all eight
complete rules without ambiguity or overlap.

### 3.5 Representative Test Cases

| Test Case ID | Subtotal | Premium | Coupon | Expected rate | Rule |
|---|---:|---|---|---:|---|
| DT-D01 | 12000 | True | True | 15 | D1 |
| DT-D02 | 12000 | True | False | 15 | D2 |
| DT-D03 | 12000 | False | True | 5 | D3 |
| DT-D04 | 12000 | False | False | 0 | D4 |
| DT-D05 | 5000 | True | True | 10 | D5 |
| DT-D06 | 5000 | True | False | 10 | D6 |
| DT-D07 | 5000 | False | True | 5 | D7 |
| DT-D08 | 5000 | False | False | 0 | D8 |

Related requirements: PR-03 through PR-07.

## 4. Shipping Decision Tables

### 4.1 Conditions

- C1: Subtotal >= 15000 cents
- C2: Premium customer
- C3: Express shipping

### 4.2 Complete Decision Table

Three Boolean conditions produce 2^3 = 8 combinations.

| Condition / Action | S1 | S2 | S3 | S4 | S5 | S6 | S7 | S8 |
|---|---|---|---|---|---|---|---|---|
| C1: Subtotal >= 15000 | T | T | T | T | F | F | F | F |
| C2: Premium | T | T | F | F | T | T | F | F |
| C3: Express | T | F | T | F | T | F | T | F |
| Shipping fee | 0 | 0 | 0 | 0 | 500 | 500 | 1500 | 1000 |

### 4.3 Reduced Decision Table

| Condition / Action | SR1 | SR2 | SR3 | SR4 |
|---|---|---|---|---|
| C1: Subtotal >= 15000 | T | F | F | F |
| C2: Premium | - | T | F | F |
| C3: Express | - | - | T | F |
| Shipping fee | 0 | 500 | 1500 | 1000 |

### 4.4 Rule Reduction Justification

| Reduced rule | Complete rules | Justification |
|---|---|---|
| SR1 | S1, S2, S3, S4 | Free shipping takes precedence over premium and express conditions. |
| SR2 | S5, S6 | Below the threshold, premium customers pay 500 regardless of express shipping. |
| SR3 | S7 | Non-premium express shipping below the threshold costs 1500. |
| SR4 | S8 | Non-premium standard shipping below the threshold costs 1000. |

When the free shipping threshold is satisfied,
premium and express conditions become irrelevant.

Below the threshold, premium status takes precedence
over the express shipping flag.

The four reduced rules collectively represent all eight
complete rules without ambiguity or overlap.

### 4.5 Representative Test Cases

| Test Case ID | Subtotal | Premium | Express | Expected fee | Rule |
|---|---:|---|---|---:|---|
| DT-S01 | 20000 | True | True | 0 | S1 |
| DT-S02 | 20000 | True | False | 0 | S2 |
| DT-S03 | 20000 | False | True | 0 | S3 |
| DT-S04 | 20000 | False | False | 0 | S4 |
| DT-S05 | 5000 | True | True | 500 | S5 |
| DT-S06 | 5000 | True | False | 500 | S6 |
| DT-S07 | 5000 | False | True | 1500 | S7 |
| DT-S08 | 5000 | False | False | 1000 | S8 |

Related requirements: PR-08 through PR-11.

## 5. Invalid Input Rules

| Rule ID | Condition | Other flags | Expected result |
|---|---|---|---|
| INV-D01 | Negative discount subtotal | Don't care | ValueError |
| INV-S01 | Negative shipping subtotal | Don't care | ValueError |

Related requirement: PR-01.

## 6. Test Implementation Strategy

All complete decision rules will be implemented using
parameterized pytest tests.

Reduced decision tables demonstrate logical simplification
and identify the conditions that influence each outcome.

Boundary Value Analysis complements decision table testing
by testing exact monetary thresholds.

Expected outcomes are specified independently of the
supplied implementation.

## 7. Design Summary

| Metric | Discount | Shipping | Total |
|---|---:|---:|---:|
| Complete rules | 8 | 8 | 16 |
| Reduced rules | 4 | 4 | 8 |
| Separate invalid rules | 1 | 1 | 2 |
| Rule reduction | 50% | 50% | 50% |

The reduction simplifies the logical representation
without removing any specified business behavior.
