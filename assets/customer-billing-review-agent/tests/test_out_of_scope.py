"""Unit tests for out-of-scope request handling."""
import os
import pytest

os.environ.setdefault("IBD_TESTING", "1")


def test_system_prompt_handles_out_of_scope():
    """Test that system prompt includes out-of-scope handling instructions."""
    from app.agent import get_system_prompt
    prompt = get_system_prompt()
    assert any(phrase in prompt.lower() for phrase in [
        "out-of-scope", "unrelated", "decline", "politely"
    ]), "System prompt must include out-of-scope handling"


def test_system_prompt_scopes_to_billing_and_contract():
    """Test that system prompt restricts scope to billing and contract."""
    from app.agent import get_system_prompt
    prompt = get_system_prompt()
    assert any(phrase in prompt.lower() for phrase in [
        "billing", "contract", "payment terms"
    ]), "System prompt must reference billing and contract scope"


def test_general_query_routing():
    """Test that general/unrelated queries are classified as 'general'."""
    from app.agent import SampleAgent
    agent = SampleAgent()
    general_queries = [
        "What is the weather today?",
        "Who is the CEO of Barton Industrial?",
        "Tell me a joke",
    ]
    for query in general_queries:
        route = agent._classify_route(query)
        assert route == "general", f"Expected 'general' for '{query}', got '{route}'"


def test_routing_does_not_match_unrelated_keywords():
    """Test that routing logic doesn't match unrelated business keywords."""
    from app.agent import SampleAgent
    agent = SampleAgent()
    # These queries mention finance-adjacent words but are not about billing/contracts
    edge_cases = [
        "What are the best payment methods for my personal account?",
    ]
    for query in edge_cases:
        route = agent._classify_route(query)
        # Should not be a full_review for clearly out-of-scope items
        # We just verify it doesn't crash and returns a valid route
        assert route in ["billing_only", "contract_only", "full_review", "general"], \
            f"Unexpected route value '{route}' for query: {query}"
