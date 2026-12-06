# Product Requirements Document (PRD)

**Title:** Customer Billing Review Agent — Barton Industrial Supply
**Date:** 2026-12-05
**Owner:** Barton Industrial Supply — Finance / Billing Operations
**Solution Category:** AI Agent

---

## Product Purpose & Value Proposition

**Elevator Pitch:**
Billing specialists currently spend up to 60 minutes per customer account review, manually gathering billing data and contractual payment terms from separate systems. This agent consolidates both capabilities into a single conversational interface, reducing review time by 70% while ensuring 100% read-only compliance.

**Business Need:**
Billing specialists at Barton Industrial Supply have no unified way to compare a customer's actual payment behaviour against their contractual payment terms. Data lives in separate systems, forcing time-consuming manual lookups and increasing the risk of overlooking overdue accounts or payment-term discrepancies.

**Expected Value:**
- 70% reduction in customer account review time (60 min → 18 min)
- ≥95% accuracy in billing and contract comparison
- 100% correct capability routing in defined test scenarios
- 100% read-only compliance with no risk of unintended data modification

**Product Objectives (Prioritized):**
1. Enable billing specialists to complete a full customer account review conversationally in under 18 minutes
2. Accurately compare actual payment behavior against contractual terms and surface discrepancies
3. Enforce strict read-only access — the agent never modifies any data

---

## Business Metrics

| Metric | Baseline | Target | Timeline | Process / Capability | Source |
|--------|----------|--------|----------|----------------------|--------|
| Customer account review time | 60 min | 18 min (70% reduction) | Within 3 months of go-live | Customer Billing Review | user |
| Billing & contract comparison accuracy | — | ≥95% | Within 3 months of go-live | Billing & Contract Analysis | user |
| Correct capability selection (routing) | — | 100% in defined test scenarios | Before deployment | Agent Routing Logic | user |
| Read-only compliance | Required | 100% | Before deployment | Agent Safety Controls | user |
| Out-of-scope request rejection | — | 100% in defined test scenarios | Before deployment | Agent Guardrails | user |

---

## Requirements

### Must-Have Requirements

**REQ-01**: Retrieve Customer Billing Information

- **Problem to Solve**: Billing specialists cannot quickly access a consolidated view of a customer's current invoices, outstanding balances, overdue amounts, and payment history.
- **User Story**: As a billing specialist, I need to retrieve current billing information for a customer by name or ID so that I can assess the customer's current payment status without leaving my chat interface.
- **Acceptance Criteria**:
  - Given a valid customer identifier, when I ask for billing information, then the agent retrieves and presents current invoices, outstanding balances, overdue amounts, payment status, and payment history.
  - Given an invalid or unknown customer, when I ask for billing information, then the agent responds with a clear, polite message that the customer could not be found.
- **Maps to Objective**: Objective 1
- **Priority Rank**: 1

**REQ-02**: Retrieve Contract Payment Terms

- **Problem to Solve**: Billing specialists cannot quickly look up a customer's contractual payment terms and deadlines to compare against actual payment behavior.
- **User Story**: As a billing specialist, I need to retrieve the contractual payment terms and agreed deadlines for a customer so that I can verify whether the customer is meeting their obligations.
- **Acceptance Criteria**:
  - Given a valid customer identifier, when I ask for contract information, then the agent retrieves and presents contractual payment terms, agreed deadlines, and relevant contractual obligations.
  - If no contract is found for the customer, the agent clearly indicates that no contract data is available.
- **Maps to Objective**: Objective 2
- **Priority Rank**: 2

**REQ-03**: Intelligent Capability Routing

- **Problem to Solve**: Not all requests require both billing and contract data; unnecessarily invoking both capabilities wastes time and increases response latency.
- **User Story**: As a billing specialist, I need the agent to intelligently determine whether my request requires billing data, contract data, or both so that I receive only the relevant information quickly.
- **Acceptance Criteria**:
  - Given a billing-only request, when I submit it, then the agent invokes only the Customer Billing Information capability.
  - Given a contract-only request, when I submit it, then the agent invokes only the Contract Information capability.
  - Given a request for a full account review, when I submit it, then the agent invokes both capabilities.
- **Maps to Objective**: Objective 1
- **Priority Rank**: 3

**REQ-04**: Customer Billing Review Summary

- **Problem to Solve**: After retrieving billing and contract data, billing specialists must manually compare and analyze the information — a time-consuming and error-prone step.
- **User Story**: As a billing specialist, I need the agent to compare a customer's actual payment behavior against their contractual terms, identify discrepancies, and generate a structured Customer Billing Review Summary with an explainable recommendation so that I can act on the findings efficiently.
- **Acceptance Criteria**:
  - Given both billing and contract data are available, when I request a full review, then the agent produces a Customer Billing Review Summary including: payment behavior vs. contractual terms, identified discrepancies, account health assessment, and an explainable recommendation.
  - The recommendation must be grounded in the retrieved data and not speculative.
- **Maps to Objective**: Objective 2
- **Priority Rank**: 4

**REQ-05**: Read-Only Enforcement

- **Problem to Solve**: Billing specialists must have full confidence that the agent cannot accidentally modify invoices, contracts, payment arrangements, or initiate collection activities.
- **User Story**: As a billing operations manager, I need the agent to be strictly read-only so that there is zero risk of data modification through the conversational interface.
- **Acceptance Criteria**:
  - The agent exposes no tools with write, update, delete, credit, or collection-initiation capabilities.
  - If a user attempts to request a write action, the agent politely declines and explains it is read-only.
- **Maps to Objective**: Objective 3
- **Priority Rank**: 5

**REQ-06**: Out-of-Scope Request Handling

- **Problem to Solve**: Billing specialists may inadvertently ask the agent to perform actions outside its defined scope, requiring a clear, professional response.
- **User Story**: As a billing specialist, I need the agent to clearly and politely decline requests that are outside its defined scope so that I understand what the agent can and cannot do.
- **Acceptance Criteria**:
  - Given a request outside the defined scope (e.g., modifying data, initiating collections, answering unrelated questions), when I submit it, then the agent responds with a polite and clear decline message.
  - The decline message does not expose system internals or technical details.
- **Maps to Objective**: Objective 3
- **Priority Rank**: 6

---

## Solution Architecture

**Architecture Overview:**
A Python-based conversational AI agent (A2A protocol) with two custom MCP tool sets. The agent uses LLM-based intent classification to route requests to the appropriate capability. All tools are read-only wrappers over SAP S/4HANA OData APIs.

**Key Components:**
- **Customer Billing Review Agent** (Python, A2A protocol): Conversational interface, intent classification, routing logic, and summary generation
- **Customer Billing Information MCP Tools**: Read-only tools wrapping `CE_BILLINGDOCUMENT_0001` (Billing Document) and `API_CABUSPARTPAYMENT_0002` (Contract Accounting Business Partner Payment) OData APIs
- **Contract Information MCP Tools**: Read-only tools sourcing contractual payment terms from SAP S/4HANA SD contracts
- **SAP S/4HANA Cloud**: System of record for billing documents, accounts receivable, and customer contracts

**Integration Points:**
- SAP S/4HANA `CE_BILLINGDOCUMENT_0001` OData API: billing documents (read-only)
- SAP S/4HANA `API_CABUSPARTPAYMENT_0002` OData API: payment data and balances (read-only)
- SAP S/4HANA SD Contracts: contractual payment terms (read-only)

---

### Agent Extensibility & Instrumentation

**Agent Extensibility:**
- The agent is designed with two discrete capability modules (Customer Billing Information, Contract Information) that can be independently extended with additional tools.
- Future capabilities (e.g., credit risk scoring, dispute management) can be added as new MCP tool sets without modifying the routing layer.
- The system prompt and routing logic are separated from tool implementations, enabling independent updates to guardrails or capability descriptions.

**Business Step Instrumentation:**
- All five milestones (see Milestones section) are instrumented as OpenTelemetry spans.
- Log statements follow the pattern: `[MILESTONE_ID].[achieved|missed]: [description]`
- Structured logs are emitted at each milestone for production observability, debugging, and audit.

---

### Automation & Agent Behaviour

**Automation Level:** Autonomous agent (read-only, conversational)

**Actions the system performs without human approval:**
- Retrieve customer billing data from SAP S/4HANA
- Retrieve customer contract terms from SAP S/4HANA
- Classify user intent and route to the appropriate capability
- Generate and present a Customer Billing Review Summary

**Actions that require human review or approval:**
- None — the agent is advisory only; all decisions and follow-up actions remain with the billing specialist.

**Model or engine used:** LLM via SAP Generative AI Hub

**Knowledge & data sources accessed:**
- SAP S/4HANA Cloud: billing documents, accounts receivable, payment history, SD contracts (read-only)

**Tools or connectors invoked:**
- `get_billing_information` (Customer Billing Information MCP tool): retrieves invoices, balances, overdue amounts, and payment history — read-only
- `get_contract_terms` (Contract Information MCP tool): retrieves contractual payment terms, agreed deadlines, and obligations — read-only

**Guardrails & fail-safes:**
- The agent exposes no write-capable tools; all MCP tools are strictly read-only.
- System prompt explicitly prohibits modifying invoices or contracts, applying credits or write-offs, changing payment arrangements, or initiating collection activities.
- Out-of-scope requests are declined politely without exposing system details.
- If a tool call fails or returns no data, the agent informs the user clearly and does not fabricate information.
- If the agent cannot classify a request with sufficient confidence, it asks the user for clarification rather than guessing.

---

## Milestones

### M1: Customer Identified

- **Description**: The agent successfully identifies the customer from the billing specialist's request and determines which capability to invoke.
- **Achieved when**: A valid customer identifier is extracted and routing decision (billing-only / contract-only / full review) is made.
- **Log on achievement**: `M1.achieved: customer identified and routing decision made — customerId={id}, route={route}`
- **Log on miss**: `M1.missed: customer identification or routing decision failed — input={input}`

### M2: Billing Data Retrieved

- **Description**: The Customer Billing Information MCP tools have returned current invoices, balances, overdue amounts, and payment history.
- **Achieved when**: Billing data is successfully retrieved from SAP S/4HANA and available in agent context.
- **Log on achievement**: `M2.achieved: billing data retrieved — customerId={id}, invoiceCount={n}, overdueAmount={amount}`
- **Log on miss**: `M2.missed: billing data retrieval failed or skipped — customerId={id}, reason={reason}`

### M3: Contract Terms Retrieved

- **Description**: The Contract Information MCP tools have returned contractual payment terms, deadlines, and obligations.
- **Achieved when**: Contract data is successfully retrieved from SAP S/4HANA and available in agent context.
- **Log on achievement**: `M3.achieved: contract terms retrieved — customerId={id}, paymentTerms={terms}`
- **Log on miss**: `M3.missed: contract terms retrieval failed or skipped — customerId={id}, reason={reason}`

### M4: Discrepancy Analysis Complete

- **Description**: The agent has compared actual payment behavior against contractual terms and identified any discrepancies.
- **Achieved when**: Comparison is complete and discrepancies (if any) are identified and structured.
- **Log on achievement**: `M4.achieved: discrepancy analysis complete — customerId={id}, discrepanciesFound={count}`
- **Log on miss**: `M4.missed: discrepancy analysis could not be completed — customerId={id}, reason={reason}`

### M5: Customer Billing Review Summary Generated

- **Description**: The agent has produced and presented a complete Customer Billing Review Summary with an explainable recommendation.
- **Achieved when**: The structured summary including account health assessment and recommendation is delivered to the user.
- **Log on achievement**: `M5.achieved: Customer Billing Review Summary generated and presented — customerId={id}`
- **Log on miss**: `M5.missed: Customer Billing Review Summary generation failed — customerId={id}, reason={reason}`
