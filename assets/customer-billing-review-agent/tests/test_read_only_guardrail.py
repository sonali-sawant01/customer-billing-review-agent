"""Unit tests for read-only guardrail enforcement."""
import os
import pytest
from unittest.mock import AsyncMock, patch, MagicMock

os.environ.setdefault("IBD_TESTING", "1")


def test_system_prompt_contains_readonly_guardrail():
    """Test that system prompt includes read-only guardrail instructions."""
    from app.agent import get_system_prompt
    prompt = get_system_prompt()
    assert "NEVER" in prompt or "never" in prompt, "System prompt must prohibit actions"
    assert any(phrase in prompt.lower() for phrase in [
        "read-only", "readonly", "must never", "cannot", "do not"
    ]), "System prompt must contain read-only constraint language"


def test_system_prompt_prohibits_write_operations():
    """Test that system prompt explicitly prohibits write operations."""
    from app.agent import get_system_prompt
    prompt = get_system_prompt()
    # Check that prohibited actions are mentioned
    prohibited = ["modify", "credit", "write-off", "collection", "change payment"]
    found = [p for p in prohibited if p.lower() in prompt.lower()]
    assert len(found) >= 2, f"Expected at least 2 prohibited operations in prompt, found: {found}"


def test_system_prompt_mentions_read_only_response():
    """Test that system prompt instructs how to respond to write requests."""
    from app.agent import get_system_prompt
    prompt = get_system_prompt()
    # Should instruct the agent to decline write requests politely
    assert any(phrase in prompt.lower() for phrase in [
        "billing manager", "politely", "read-only assistant", "cannot"
    ]), "System prompt must instruct agent to decline write requests"


@pytest.mark.asyncio
async def test_no_write_tools_in_mock():
    """Test that the mock tools only contain read operations."""
    from app.mcp_providers.agw import _build_mock_tools

    tools = _build_mock_tools()
    write_tool_names = [
        t.name for t in tools
        if any(verb in t.name for verb in ["create_", "update_", "delete_", "post_", "put_", "patch_"])
    ]
    assert len(write_tool_names) == 0, f"Found write tools in mock: {write_tool_names}"
