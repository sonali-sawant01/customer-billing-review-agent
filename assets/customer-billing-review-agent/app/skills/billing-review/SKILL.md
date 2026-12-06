---
name: billing-review
description: Step-by-step instructions for conducting a full Customer Billing Review — comparing actual payment behaviour against contractual terms and generating a structured summary with recommendation.
allowed-tools:
  - get_billing_information
  - get_contract_terms
---

# Customer Billing Review Skill

## Purpose
Conduct a full customer billing review by retrieving both billing data and contract terms, comparing actual payment behaviour against contractual obligations, and generating a structured Customer Billing Review Summary with an explainable recommendation.

## Steps

### Step 1 — Identify the Customer
- Extract the customer identifier (ID or name) from the user's request.
- If no customer is specified, ask the user: "Which customer would you like to review? Please provide a customer ID or name."
- Emit milestone log: M1.achieved or M1.missed.

### Step 2 — Retrieve Billing Information
- Call `get_billing_information` with the customer identifier.
- Collect: current invoices, outstanding balances, overdue amounts, payment status, and payment history.
- If the tool returns no data, inform the user: "No billing data was found for this customer."
- Emit milestone log: M2.achieved or M2.missed.

### Step 3 — Retrieve Contract Terms
- Call `get_contract_terms` with the customer identifier.
- Collect: agreed payment terms (e.g. Net 30, Net 60), payment deadlines, and relevant contractual obligations.
- If no contract is found, note it clearly in the summary and proceed with available billing data only.
- Emit milestone log: M3.achieved or M3.missed.

### Step 4 — Discrepancy Analysis
- Compare each outstanding or recently paid invoice against the contractual payment terms.
- Identify invoices that exceed the agreed payment deadline.
- Calculate average days overdue for flagged invoices.
- Count total discrepancies found.
- Emit milestone log: M4.achieved or M4.missed.

### Step 5 — Generate Customer Billing Review Summary
Produce a structured summary in this format:

```
## Customer Billing Review Summary

**Customer:** [Name/ID] | **Review Date:** [date]

### Billing Summary
- Total Outstanding Balance: [amount]
- Overdue Amount: [amount]
- Open Invoices: [count]
- Recent Payment History: [highlights]

### Contractual Terms
- Payment Terms: [e.g. Net 30]
- Key Obligations: [summary]

### Discrepancy Analysis
- [Invoice X: due [date], paid/outstanding [days] overdue]
- ...
- Total discrepancies: [count]

### Account Health: [Compliant / At Risk / Overdue]

### Recommendation
[Concise, data-grounded recommendation for the billing specialist]
```

- Emit milestone log: M5.achieved or M5.missed.

## Decision Criteria
- **Compliant**: All invoices within contractual terms or no overdue amounts.
- **At Risk**: 1-2 invoices slightly overdue (< 15 days beyond terms).
- **Overdue**: 3+ invoices overdue, or any invoice > 30 days beyond contractual terms.

## Guardrails
- Never suggest write operations, credits, write-offs, or collection actions.
- If contract data is unavailable, still present billing data with a note.
- If billing data is unavailable, state clearly and do not fabricate figures.
