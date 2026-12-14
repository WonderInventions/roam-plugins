import json
from types import SimpleNamespace

import pytest
from conftest import GOOD_TOKEN

from pipecat_roam import DEFAULT_TOOLS, ROAM_MCP_URL, RoamMCPClient


async def call(schema, arguments: dict):
    """Run a tool the way the LLM service does, and return what the model reads."""
    results = []

    async def result_callback(result, **_):
        results.append(result)

    params = SimpleNamespace(
        function_name=schema.name,
        tool_call_id="call-1",
        arguments=arguments,
        result_callback=result_callback,
    )
    await schema.handler(params)
    return results[0]


def by_name(tools_schema) -> dict:
    return {schema.name: schema for schema in tools_schema.standard_tools}


async def test_offers_only_the_default_read_tools(roam, monkeypatch):
    monkeypatch.setenv("ROAM_TOKEN", f"  {GOOD_TOKEN}\n")
    client = RoamMCPClient(url=roam.url)
    try:
        tools = by_name(await client.tools())
    finally:
        await client.close()
    assert set(tools) == set(DEFAULT_TOOLS)
    assert "chat_post" not in tools
    assert "meeting_transcript" not in tools
    assert roam.authorizations
    assert set(roam.authorizations) == {f"Bearer {GOOD_TOKEN}"}


async def test_tool_call_reaches_roam(roam):
    client = RoamMCPClient(token=GOOD_TOKEN, url=roam.url)
    try:
        tools = by_name(await client.tools())
        result = await call(tools["meeting_search"], {"query": "pricing"})
    finally:
        await client.close()
    assert roam.calls == [("meeting_search", {"query": "pricing"})]
    assert json.loads(result) == {"meetings": [{"meetingId": "m-1", "name": "Pricing review"}]}


async def test_named_tools(roam):
    client = RoamMCPClient(token=GOOD_TOKEN, url=roam.url, tools=["meeting_transcript", "get_me"])
    try:
        tools = by_name(await client.tools())
        result = await call(tools["meeting_transcript"], {})
    finally:
        await client.close()
    assert set(tools) == {"meeting_transcript", "get_me"}
    assert result.startswith("WEBVTT")


async def test_all_tools_when_none(roam):
    client = RoamMCPClient(token=GOOD_TOKEN, url=roam.url, tools=None)
    try:
        tools = by_name(await client.tools())
    finally:
        await client.close()
    assert {"chat_post", "calendar_event_create"} <= set(tools)


async def test_fixed_arguments_are_hidden_from_the_model(roam):
    client = RoamMCPClient(
        token=GOOD_TOKEN,
        url=roam.url,
        tools=["meeting_search"],
        tools_arguments={"meeting_search": {"query": "pricing"}},
    )
    try:
        tools = by_name(await client.tools())
        await call(tools["meeting_search"], {"query": "something else"})
    finally:
        await client.close()
    assert "query" not in tools["meeting_search"].properties
    assert roam.calls == [("meeting_search", {"query": "pricing"})]


async def test_rejected_token_fails_to_connect(roam):
    client = RoamMCPClient(token="rmp-wrong", url=roam.url)
    with pytest.raises(Exception) as raised:
        await client.tools()
    await client.close()
    assert "rmp-wrong" not in str(raised.value)
    assert roam.calls == []


def test_defaults_to_roams_endpoint():
    client = RoamMCPClient(token="rmp-abc")
    params = client._server_params
    assert params.url == ROAM_MCP_URL == "https://api.ro.am/mcp"
    assert params.headers == {"Authorization": "Bearer rmp-abc"}
    assert "rmp-abc" not in str(client)


def test_needs_a_token(monkeypatch):
    monkeypatch.delenv("ROAM_TOKEN", raising=False)
    with pytest.raises(ValueError, match="ROAM_TOKEN"):
        RoamMCPClient()
    with pytest.raises(ValueError, match="ROAM_TOKEN"):
        RoamMCPClient(token="   ")


def test_needs_at_least_one_tool():
    with pytest.raises(ValueError, match="at least one"):
        RoamMCPClient(token="rmp-abc", tools=[])
