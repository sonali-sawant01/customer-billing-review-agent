"""Unit tests for billing information retrieval via MCP tools."""
import json
import os
import pytest
from unittest.mock import AsyncMock, MagicMock, patch

os.environ.setdefault("IBD_TESTING", "1")


@pytest.mark.asyncio
async def test_billing_tool_returns_invoices():
    """Test that billing information tool returns invoice data."""
    from app.mcp_providers.agw import _build_mock_tools

    tools = _build_mock_tools()
    billing_tools = [t for t in tools if "billingdocument" in t.name and "list" in t.name]
    assert len(billing_tools) >= 1, "Expected at least one list_billingdocument tool"

    tool = billing_tools[0]
    result = await tool.arun({"filter": "SoldToParty eq '1000234'"})
    result_data = json.loads(result)
    assert "results" in result_data
    assert len(result_data["results"]) >= 1
    invoice = result_data["results"][0]
    assert "BillingDocument" in invoice
    assert "TotalNetAmount" in invoice


@pytest.mark.asyncio
async def test_billing_tool_get_single_document():
    """Test retrieving a single billing document by key."""
    from app.mcp_providers.agw import _build_mock_tools

    tools = _build_mock_tools()
    get_tools = [t for t in tools if "billingdocument" in t.name and t.name.startswith("get_billing")]
    assert len(get_tools) >= 1, "Expected at least one get_billingdocument tool"

    tool = get_tools[0]
    result = await tool.arun({"BillingDocument": "9000000001"})
    result_data = json.loads(result)
    assert result_data.get("BillingDocument") == "9000000001"
    assert "TotalNetAmount" in result_data


@pytest.mark.asyncio
async def test_billing_tool_payment_data():
    """Test that payment data tool returns contract accounting payment info."""
    from app.mcp_providers.agw import _build_mock_tools

    tools = _build_mock_tools()
    payment_tools = [t for t in tools if "contracctgbuspartnerpayment" in t.name and "list" in t.name]
    assert len(payment_tools) >= 1, "Expected at least one list_contracctgbuspartnerpayment tool"

    tool = payment_tools[0]
    result = await tool.arun({"filter": "BusinessPartner eq '1000234'"})
    result_data = json.loads(result)
    assert "results" in result_data
    assert len(result_data["results"]) >= 1
    payment = result_data["results"][0]
    assert "BusinessPartner" in payment
    assert "OpenItemAmount" in payment
