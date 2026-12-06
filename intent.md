# Customer Billing Review Agent — Barton Industrial Supply

Barton Industrial Supply — Read-only conversational AI agent for billing specialists to review customer accounts.

## Business challenge

Billing specialists at Barton Industrial Supply must manually gather customer billing data and contractual payment terms from separate systems to perform account reviews. This fragmented process is time-consuming, error-prone, and delays identification of overdue payments and payment-term discrepancies. A conversational AI agent consolidating both capabilities into a single interface will significantly reduce review time and improve accuracy.

## Business Goals & Success Criteria

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Customer account review time | 60 min | 18 min (70% reduction) | Within 3 months of go-live | Customer Billing Review | user |
| Billing & contract comparison accuracy | — | ≥95% | Within 3 months of go-live | Billing & Contract Analysis | user |
| Correct capability selection (routing) | — | 100% in defined test scenarios | Before deployment | Agent Routing Logic | user |
| Read-only compliance | Required | 100% | Before deployment | Agent Safety Controls | user |
| Out-of-scope request rejection | — | 100% in defined test scenarios | Before deployment | Agent Guardrails | user |

## Key Milestones

1. **Customer Identified** — Agent successfully identifies the customer from the billing specialist's request and routes to the appropriate capability.
2. **Billing Data Retrieved** — Agent retrieves current invoices, outstanding balances, payment status, overdue amounts, and payment history via the Customer Billing Information capability.
3. **Contract Terms Retrieved** — Agent retrieves contractual payment terms, agreed deadlines, and obligations via the Contract Information capability.
4. **Discrepancy Analysis Complete** — Agent compares actual payment behavior against contractual terms and identifies discrepancies.
5. **Customer Billing Review Summary Generated** — Agent produces an explainable recommendation summarizing account health and discrepancies for the billing specialist.

## Business Architecture (RBA)

### End-to-End Process

Lead to Cash for Sell from Stock (physical products)

### Process Hierarchy

```
Lead to Cash for Sell from Stock (physical products)
└── Invoice to Cash (physical products and services)
    └── Manage customer invoices (physical products and services) [BPS-363_002]
        └── Prepare billing data
    └── Process accounts receivables and collect payment (physical products and services) [BPS-366_001]
        └── Manage receivables financing
```

### Summary

The billing specialist's challenge maps to the Invoice to Cash phase of the Lead to Cash E2E process, specifically managing customer invoices and processing accounts receivables to monitor payment behavior against contractual terms.

## Fit Gap Analysis

| Requirement (business) | Standard asset(s) found | API ORD ID | MCP Server ORD ID | MCP Server Version | Webhook API ORD ID | Gap? | Notes / assumptions |
|------------------------|-------------------------|------------|-------------------|--------------------|--------------------|------|---------------------|
| Retrieve current invoices & billing data | SAP S/4HANA Cloud — Billing Data Management, Customer Invoice Processing | `sap.s4:apiResource:CE_BILLINGDOCUMENT_0001:v1` | — | — | — | No | No MCP server found; custom MCP tool will wrap the S/4HANA OData API |
| Retrieve outstanding balances, payment status, overdue amounts | SAP S/4HANA Cloud — Collections Management, Open Item Management, Customer Payment Collaboration | `sap.s4:apiResource:API_CABUSPARTPAYMENT_0002:v2` | — | — | — | No | No MCP server found; custom MCP tool will wrap the S/4HANA OData API |
| Retrieve contractual payment terms & deadlines | Ariba Contract Terms APIs — unavailable in customer landscape | — | — | — | — | Yes | All Ariba and contract-terms APIs are unavailable; custom MCP tool must source contract data from S/4HANA sales contracts or be mocked |
| Intelligent capability routing (billing-only / contract-only / full review) | Custom agent logic | — | — | — | — | No | Python agent with LLM-based intent classification handles routing |
| Generate Customer Billing Review Summary with recommendation | Custom agent logic | — | — | — | — | No | LLM synthesizes billing + contract data into a structured summary |
| Read-only enforcement (no write, no credits, no collections) | Custom agent guardrails | — | — | — | — | No | System prompt constraints + no write-capable tools exposed |
| Out-of-scope request rejection | Custom agent guardrails | — | — | — | — | No | Agent politely declines requests outside defined scope |

### Key findings

- SAP S/4HANA Cloud (Public or Private) covers billing data management, customer invoice processing, collections management, and open item management — aligning well with the billing information capability.
- No pre-built MCP servers were found for any of the discovered S/4HANA APIs; custom MCP tools will be built to wrap the available OData APIs.
- All Ariba contract-terms APIs are marked unavailable in this customer's landscape; the contract information capability must source data from S/4HANA sales contracts (SD contracts) or be provided via a mock/stub initially.
- Intelligent routing between billing-only, contract-only, and full-review modes will be handled by the Python agent's LLM reasoning layer — no fixed orchestration graph needed.
- Read-only compliance is enforced by design: no write-capable tools are exposed to the agent, and system prompt guardrails explicitly prohibit modification actions.

## Recommendations

### Read-Only Conversational Billing Review Agent

#### Executive Summary

Python AI agent with two MCP-backed read-only capabilities for billing specialist account reviews.

#### Recommended Solution

A Python-based conversational AI agent (A2A protocol) with two custom MCP tool sets: (1) Customer Billing Information tools wrapping SAP S/4HANA Billing Document and Contract Accounting Payment OData APIs to retrieve invoices, balances, overdue amounts, and payment history; (2) Contract Information tools sourcing contractual payment terms from S/4HANA SD contracts. The agent uses LLM-based intent classification to route requests to the appropriate capability or both, generates a structured Customer Billing Review Summary with discrepancy analysis, and enforces strict read-only constraints through tool design and system prompt guardrails.

#### Recommended solution category

AI Agent

#### Intent fit
95%
