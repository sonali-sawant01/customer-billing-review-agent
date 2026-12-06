"""Unit tests for contract terms retrieval via MCP tools."""
import json
import os
import pytest

os.environ.setdefault("IBD_TESTING", "1")


@pytest.mark.asyncio
async def test_contract_payment_terms_tool_available():
    """Test that contract accounting payment tools are available."""
    from app.mcp_providers.agw import _build_mock_tools

    tools = _build_mock_tools()
    tool_names = [t.name for t in tools]
    assert any("payment" in name.lower() or "payt" in name.lower() or "contraccgt" in name.lower()
               for name in tool_names), f"Expected payment/contract tools, got: {tool_names}"


@pytest.mark.asyncio
async def test_contract_payment_term_data_structure():
    """Test that contract payment data includes payment term fields."""
    from app.mcp_providers.agw import _build_mock_tools

    tools = _build_mock_tools()
    billing_tools = [t for t in tools if "billingdocument" in t.name and "list" in t.name]
    assert billing_tools, "No billing document list tool found"

    tool = billing_tools[0]
    result = await tool.arun({})
    result_data = json.loads(result)
    assert "results" in result_data
    doc = result_data["results"][0]
    # Payment terms should be present in billing document
    assert "PaymentTerms" in doc or "NetPaymentDays" in doc, \
        f"Expected payment term fields in billing document, got keys: {list(doc.keys())}"


@pytest.mark.asyncio
async def test_get_payment_by_key_tool():
    """Test retrieving a single payment record by key."""
    from app.mcp_providers.agw import _build_mock_tools

    tools = _build_mock_tools()
    get_tools = [t for t in tools if "contracctgbuspartnerpayment" in t.name and t.name.startswith("get_")]
    assert get_tools, "Expected get_contracctgbuspartnerpayment tool"

    tool = get_tools[0]
    result = await tool.arun({
        "BusinessPartner": "1000234",
        "ContractAccount": "CA-100234",
        "PaymentDocument": "2000000001"
    })
    result_data = json.loads(result)
    assert "BusinessPartner" in result_data
    assert result_data["BusinessPartner"] == "1000234"
