"""Unit tests for agent capability routing logic."""
import os
import pytest

os.environ.setdefault("IBD_TESTING", "1")


def get_agent():
    """Helper to get a SampleAgent instance."""
    from app.agent import SampleAgent
    return SampleAgent()


def test_billing_only_routing():
    """Test that billing-only keywords result in billing_only route."""
    agent = get_agent()
    test_cases = [
        "Show me all outstanding invoices for customer 1000234",
        "What is the outstanding balance for Acme Corp?",
        "Show overdue amounts for customer 1000234",
        "Get payment history for customer 1000234",
    ]
    for query in test_cases:
        route = agent._classify_route(query)
        assert route == "billing_only", f"Expected 'billing_only' for '{query}', got '{route}'"


def test_contract_only_routing():
    """Test that contract-only keywords result in contract_only route."""
    agent = get_agent()
    test_cases = [
        "What are the payment terms for customer 1000234?",
        "Show me the contract details for Acme Corp",
        "What are the contractual obligations for this customer?",
    ]
    for query in test_cases:
        route = agent._classify_route(query)
        assert route == "contract_only", f"Expected 'contract_only' for '{query}', got '{route}'"


def test_full_review_routing():
    """Test that full review requests result in full_review route."""
    agent = get_agent()
    test_cases = [
        "Do a full review of customer 1000234",
        "Review customer account for Acme Corp",
        "Compare payments vs contract for customer 1000234",
        "Full billing review for customer 1000234",
    ]
    for query in test_cases:
        route = agent._classify_route(query)
        assert route == "full_review", f"Expected 'full_review' for '{query}', got '{route}'"


def test_customer_id_extraction_numeric():
    """Test extraction of numeric customer IDs."""
    agent = get_agent()
    query = "Review customer 1000234 account"
    customer_id = agent._extract_customer_id(query)
    assert customer_id == "1000234"


def test_customer_id_extraction_quoted_name():
    """Test extraction of quoted customer names."""
    agent = get_agent()
    query = "Show invoices for 'Acme Industrial Corp'"
    customer_id = agent._extract_customer_id(query)
    assert customer_id == "Acme Industrial Corp"


def test_customer_id_unknown():
    """Test that unknown customer returns 'unknown'."""
    agent = get_agent()
    query = "What can you do?"
    customer_id = agent._extract_customer_id(query)
    assert customer_id == "unknown"
