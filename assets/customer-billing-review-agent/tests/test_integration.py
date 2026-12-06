"""Integration test: end-to-end agent flow with mocked LLM and MCP tools."""
import os
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from langchain_core.messages import AIMessage

os.environ.setdefault("IBD_TESTING", "1")


def make_mock_llm(response_text: str):
    """Create a mock ChatLiteLLM that returns a canned response."""
    mock_llm = MagicMock()
    mock_llm.temperature = 0.0
    mock_llm.model_kwargs = {}
    # Mock the invoke/ainvoke for the graph
    async_response = MagicMock()
    async_response.content = response_text
    mock_llm.ainvoke = AsyncMock(return_value=async_response)
    return mock_llm


@pytest.mark.asyncio
async def test_billing_only_request():
    """Test end-to-end flow for a billing-only request."""
    from app.agent import SampleAgent
    from app.mcp_providers.agw import _build_mock_tools

    agent = SampleAgent()
    tools = _build_mock_tools()

    expected_response = (
        "Here are the outstanding invoices for customer 1000234:\n"
        "- Invoice 9000000001: $12,500.00 (Open, 15 days overdue)\n"
        "- Invoice 9000000002: $8,750.00 (Cleared)\n"
        "Total outstanding: $12,500.00"
    )

    with patch.object(agent, '_invoke', new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {
            "messages": [AIMessage(content=expected_response)]
        }
        response = await agent.invoke(
            query="Show me outstanding invoices for customer 1000234",
            context_id="test-ctx-001",
            tools=tools
        )

    assert response.status == "completed"
    assert "1000234" in response.message or "invoice" in response.message.lower()
    mock_invoke.assert_awaited_once()


@pytest.mark.asyncio
async def test_full_review_request():
    """Test end-to-end flow for a full customer billing review."""
    from app.agent import SampleAgent
    from app.mcp_providers.agw import _build_mock_tools

    agent = SampleAgent()
    tools = _build_mock_tools()

    summary_response = (
        "## Customer Billing Review Summary\n\n"
        "**Customer:** 1000234 (Acme Industrial Corp) | **Review Date:** 2026-12-05\n\n"
        "### Billing Summary\n"
        "- Total Outstanding: $12,500.00\n"
        "- Overdue Amount: $12,500.00\n"
        "- Open Invoices: 1\n\n"
        "### Contractual Terms\n"
        "- Payment Terms: Net 30\n\n"
        "### Discrepancy Analysis\n"
        "- Invoice 9000000001: 15 days overdue (exceeds Net 30)\n\n"
        "### Account Health: At Risk\n\n"
        "### Recommendation\n"
        "Contact customer — 1 invoice exceeds Net 30 terms by 15 days."
    )

    with patch.object(agent, '_invoke', new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {
            "messages": [AIMessage(content=summary_response)]
        }
        response = await agent.invoke(
            query="Do a full billing review for customer 1000234",
            context_id="test-ctx-002",
            tools=tools
        )

    assert response.status == "completed"
    assert len(response.message) > 50
    mock_invoke.assert_awaited_once()


@pytest.mark.asyncio
async def test_no_tools_graceful_handling():
    """Test agent handles no tools gracefully."""
    from app.agent import SampleAgent

    agent = SampleAgent()

    no_tools_response = "Tools are temporarily unavailable. Please try again later."

    with patch.object(agent, '_invoke', new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {
            "messages": [AIMessage(content=no_tools_response)]
        }
        response = await agent.invoke(
            query="Show invoices for customer 1000234",
            context_id="test-ctx-003",
            tools=[]
        )

    assert response.status == "completed"
    assert response.message is not None


@pytest.mark.asyncio
async def test_milestone_logging(caplog):
    """Test that milestone logging is emitted during agent execution."""
    import logging
    from app.agent import SampleAgent
    from app.mcp_providers.agw import _build_mock_tools

    agent = SampleAgent()
    tools = _build_mock_tools()

    with caplog.at_level(logging.INFO, logger="app.agent"), \
         patch.object(agent, '_invoke', new_callable=AsyncMock) as mock_invoke:
        mock_invoke.return_value = {
            "messages": [AIMessage(content="Review complete for customer 1000234.")]
        }
        await agent.invoke(
            query="Full review for customer 1000234",
            context_id="test-ctx-004",
            tools=tools
        )

    # Check that milestone logging occurred
    log_messages = " ".join(caplog.messages)
    assert "M1" in log_messages or "customer" in log_messages.lower(), \
        "Expected milestone M1 log message"
