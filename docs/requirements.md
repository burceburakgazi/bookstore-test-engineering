
# Functional Requirements Specification

## 1. Purpose

This document identifies the authoritative functional
requirements of the Online Bookstore application.

The requirements are derived from Section 4 of the
official student project brief. The supplied implementation
is not treated as the specification.

Each requirement has a unique identifier to support
systematic test design, defect reporting, regression
testing, and requirements traceability.

## 2. Scope and Assumptions

- Monetary values are represented as integer cents.
- Subtotals, quantities, and unit prices are integers.
- Premium, coupon, and express flags are Boolean values.
- Order IDs and SKUs are strings.
- Initial stock quantities are nonnegative integers.
- Other input types are outside the required testing scope.

## 3. Pricing Requirements

| ID | Requirement |
|---|---|
| PR-01 | Negative subtotals must raise ValueError. |
| PR-02 | Zero is a valid subtotal. |
| PR-03 | Premium customers receive a 15% discount for subtotals greater than or equal to 10000 cents. |
| PR-04 | Premium customers receive a 10% discount for subtotals below 10000 cents. |
| PR-05 | Non-premium customers with a coupon receive a 5% discount. |
| PR-06 | Non-premium customers without a coupon receive no discount. |
| PR-07 | Premium and coupon discounts must not stack. |
| PR-08 | Shipping is free for subtotals greater than or equal to 15000 cents. |
| PR-09 | Below 15000 cents, premium shipping costs 500 cents regardless of express shipping. |
| PR-10 | Below 15000 cents, non-premium express shipping costs 1500 cents. |
| PR-11 | Below 15000 cents, non-premium standard shipping costs 1000 cents. |
| PR-12 | The order total equals subtotal minus discount plus shipping. |
| PR-13 | The discount amount is rounded down to whole cents. |
| PR-14 | Shipping eligibility is calculated using the original subtotal. |

## 4. Inventory Requirements

| ID | Requirement |
|---|---|
| IN-01 | Every new order must have a unique order ID. |
| IN-02 | The requested SKU must exist in the inventory. |
| IN-03 | The ordered quantity must be strictly positive. |
| IN-04 | The unit price must be strictly positive. |
| IN-05 | The requested quantity must not exceed the available stock. |
| IN-06 | Ordering exactly the available stock must be permitted. |
| IN-07 | Invalid orders must raise ValueError. |
| IN-08 | Invalid orders must not modify inventory or existing orders. |
| IN-09 | Successful orders must decrease stock by the ordered quantity. |
| IN-10 | Successful orders must store the correctly calculated order total. |
| IN-11 | Successful orders must enter the PLACED state. |

## 5. Order Lifecycle Requirements

| ID | Requirement |
|---|---|
| LC-01 | Only PLACED orders may be shipped. |
| LC-02 | Shipping a PLACED order changes its status to SHIPPED. |
| LC-03 | Shipping must not modify inventory. |
| LC-04 | Only PLACED orders may be cancelled. |
| LC-05 | Cancelling a PLACED order changes its status to CANCELLED. |
| LC-06 | Cancellation restores the reserved stock exactly once. |
| LC-07 | SHIPPED is a terminal state. |
| LC-08 | CANCELLED is a terminal state. |
| LC-09 | Invalid state transitions must raise ValueError. |
| LC-10 | Invalid state transitions must not modify state or inventory. |
| LC-11 | Shipping an unknown order ID must raise KeyError. |
| LC-12 | Cancelling an unknown order ID must raise KeyError. |

## 6. Test Oracle

Expected test outcomes are determined independently
from the authoritative functional requirements.

A disagreement between the implementation and the
specification is investigated as a potential defect.

Tests must not be weakened or modified merely to
accommodate incorrect application behavior.

## 7. Requirements Summary

| Category | Count |
|---|---:|
| Pricing | 14 |
| Inventory | 11 |
| Order lifecycle | 12 |
| Total | 37 |

## 8. Source

Online Bookstore - Three-week Test Engineering Project,
Section 4: Authoritative Functional Requirements.
