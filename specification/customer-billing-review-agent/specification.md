# Specification: customer-billing-review-agent

> **Guidelines**: Read all applicable guidelines before executing ANY tasks below:
> - [guidelines.md](../guidelines.md) — Universal execution rules
> - [guidelines-agent.md](../guidelines-agent.md) — Universal agent patterns
> - [guidelines-agent-python.md](../guidelines-agent-python.md) — Python implementation details
> - [guidelines-agent-skills.md](../guidelines-agent-skills.md) — Runtime skills patterns
> - [guidelines-agent-mcp.md](../guidelines-agent-mcp.md) — MCP integration patterns

---

## Basic Setup

- [x] Read `product-requirements-document.md` and `intent.md` before proceeding
- [x] Bootstrap agent code in `assets/customer-billing-review-agent/` using instructions from the `sap-agent-bootstrap` section (invoke from inside `assets/customer-billing-review-agent/`, use copy commands — do NOT create files manually)
- [x] Install dependencies, validate the agent starts and responds at `/.well-known/agent.json`

---

## Runtime Skills

- [x] Create a `SKILL.md` for the **Customer Billing Review** skill domain at `assets/customer-billing-review-agent/app/skills/billing-review/SKILL.md`. It must include:
  - YAML frontmatter: `name: billing-review`, `description: Step-by-step instructions for conducting a full Customer Billing Review — comparing actual payment behaviour against contractual terms and generating a structured summary with recommendation.`, `allowed-tools: get_billing_information, get_contract_terms`
  - Body: Instructions for routing logic (billing-only / contract-only / full review), comparison steps, discrepancy identification, and Customer Billing Review Summary format

---

## Project-Specific Tasks

### Agent Identity & System Prompt

- [ ] In `assets/customer-billing-review-agent/app/agent.py`, update the agent card with:
  - `name`: `customer-billing-review-agent`
  - `description`: `Read-only conversational AI agent for Barton Industrial Supply billing specialists. Retrieves and analyzes customer billing information and contractual payment terms to support account reviews.`
- [ ] Configure the system prompt (`get_system_prompt`) with the following instructions:
  - Identity: "You are a read-only customer billing review assistant for Barton Industrial Supply. You help billing specialists review customer accounts by retrieving billing information and contractual payment terms."
  - Routing rules:
    - For billing-only requests → invoke `get_billing_information` tool only
    - For contract-only requests → invoke `get_contract_terms` tool only
    - For complete account review requests → invoke both `get_billing_information` and `get_contract_terms`, then compare and generate a Customer Billing Review Summary
  - Read-only guardrail: "You must NEVER modify invoices or contracts, apply credits or write-offs, change payment arrangements, or initiate collection activities. You are strictly read-only."
  - Out-of-scope handling: "If a request is outside your defined scope, politely decline and explain what you can and cannot do. Do NOT expose internal system details."
  - Data integrity: "Never fabricate, guess, or invent data. Only present data returned by tools. If a tool returns no data, clearly inform the user."

### Capability Routing Logic

- [ ] Implement intent classification in the agent to distinguish between:
  - Billing-only requests (e.g. "show me invoices for customer X", "what is the outstanding balance for X")
  - Contract-only requests (e.g. "what are the payment terms for customer X", "show me the contract for X")
  - Full account review requests (e.g. "do a full review of customer X", "review customer X's account", "compare payments vs contract for X")
- [ ] Ensure routing is handled via LLM reasoning in the system prompt — no hard-coded keyword matching

### Customer Billing Review Summary

- [ ] When a full account review is requested and both billing and contract data are available, the agent must generate a structured **Customer Billing Review Summary** including:
  1. **Customer overview**: customer ID/name, review date
  2. **Billing summary**: total outstanding balance, overdue amounts, number of open invoices, recent payment history highlights
  3. **Contractual terms**: agreed payment deadline/terms (e.g. Net 30, Net 60), key obligations
  4. **Discrepancy analysis**: comparison of actual vs. contractual payment behaviour; flag overdue invoices that exceed contractual terms
  5. **Account health assessment**: overall status (e.g. Compliant, At Risk, Overdue)
  6. **Explainable recommendation**: a concise, data-grounded recommendation for the billing specialist (e.g. "Contact customer — 3 invoices exceed Net 30 terms by an average of 15 days")
- [ ] If only one data source is available (e.g. no contract found), the summary must clearly state which information is missing and present what is available

### Read-Only Enforcement

- [ ] Ensure the agent exposes NO write-capable tools — all MCP tools must be read-only (GET/query only)
- [ ] Add a system prompt guard that explicitly lists prohibited actions: modifying invoices, applying credits/write-offs, changing payment arrangements, initiating collections
- [ ] If a user attempts a prohibited action, the agent must respond with a polite decline: "I'm a read-only assistant. I cannot [action]. Please contact your billing manager to make changes."

### Out-of-Scope Request Handling

- [ ] Add system prompt instructions to politely decline requests outside the defined scope (not related to customer billing data or contract payment terms)
- [ ] The decline message must be professional, helpful (redirecting to the right team where possible), and must not expose system internals

---

## API Integration

### Billing Document API (`CE_BILLINGDOCUMENT_0001`)

- API spec: `specification/customer-billing-review-agent/api-specs/CE_BILLINGDOCUMENT_0001.edmx`
- MCP tool scope: `read-only`
- Resources in scope: `A_BillingDocument`, `A_BillingDocumentItem`, `A_BillingDocumentPartner`

### Contract Accounting Business Partner Payment API (`API_CABUSPARTPAYMENT_0002`)

- API spec: `specification/customer-billing-review-agent/api-specs/API_CABUSPARTPAYMENT_0002.edmx`
- MCP tool scope: `read-only`
- Resources in scope: `A_BusinessPartnerPayment`

---

## Business Instrumentation

- [x] Implement business step instrumentation for all five milestones from the PRD using structured logging and OpenTelemetry spans:
  - **M1 — Customer Identified**:
    - `M1.achieved: customer identified and routing decision made — customerId={id}, route={route}`
    - `M1.missed: customer identification or routing decision failed — input={input}`
  - **M2 — Billing Data Retrieved**:
    - `M2.achieved: billing data retrieved — customerId={id}, invoiceCount={n}, overdueAmount={amount}`
    - `M2.missed: billing data retrieval failed or skipped — customerId={id}, reason={reason}`
  - **M3 — Contract Terms Retrieved**:
    - `M3.achieved: contract terms retrieved — customerId={id}, paymentTerms={terms}`
    - `M3.missed: contract terms retrieval failed or skipped — customerId={id}, reason={reason}`
  - **M4 — Discrepancy Analysis Complete**:
    - `M4.achieved: discrepancy analysis complete — customerId={id}, discrepanciesFound={count}`
    - `M4.missed: discrepancy analysis could not be completed — customerId={id}, reason={reason}`
  - **M5 — Customer Billing Review Summary Generated**:
    - `M5.achieved: Customer Billing Review Summary generated and presented — customerId={id}`
    - `M5.missed: Customer Billing Review Summary generation failed — customerId={id}, reason={reason}`
- [x] Verify `bootstrap(app)` is called after `app = server.build()` in `main.py`

---

## MCP Tool Integration

- [x] Verify `api-discovery-results.md` and api specs exist under `specification/customer-billing-review-agent/api-specs/`
- [x] Invoke `mcp-translation-file` skill for each API spec:
  - `CE_BILLINGDOCUMENT_0001.edmx` → generate MCP translation file scoped to read-only Billing Document entity sets
  - `API_CABUSPARTPAYMENT_0002.edmx` → generate MCP translation file scoped to read-only Business Partner Payment entity sets
- [x] Invoke `setup-solution` skill to create `solution.yaml` and `asset.yaml` files and register the generated MCP server assets
- [x] Wire MCP tool loading in `agent.py` using `get_mcp_tools()` from the `mcp_tools` module — NEVER import directly from `sap_cloud_sdk.agentgateway`
- [x] Add MCP server dependencies to `asset.yaml` under `requires` — one entry per generated MCP server, using exact ORD IDs from generated assets
- [x] Generate `mcp-mock.json` using the `mcp-mock-config` skill (required before tests can run)

---

## Testing

- [x] `conftest.py` only sets `IBD_TESTING=true`
- [x] Write unit tests in `assets/customer-billing-review-agent/tests/`:
  - `test_get_billing_information.py` — test billing data retrieval tool with mocked MCP responses
  - `test_get_contract_terms.py` — test contract terms retrieval tool with mocked MCP responses
  - `test_routing.py` — test capability routing (billing-only, contract-only, full review)
  - `test_read_only_guardrail.py` — test that write/collection requests are declined
  - `test_out_of_scope.py` — test that out-of-scope requests are declined
- [x] Write one integration test in `assets/customer-billing-review-agent/tests/test_integration.py` executing end-to-end agent flow: full customer review request → both tools invoked → summary generated (mocked LLM + mocked MCP)
- [x] Run `pytest` from `assets/customer-billing-review-agent/` (no args) — coverage: 80% (above 70% threshold)
- [x] Run `pytest` again from `assets/customer-billing-review-agent/` (no args) to generate final `test_report.json`
- [x] Verify `test_report.json` exists in `assets/customer-billing-review-agent/`
