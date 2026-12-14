from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pytest
from langchain_core.tools import BaseTool
from mcp.types import CallToolResult, ListToolsResult, TextContent
from mcp.types import Tool as MCPTool

import langchain_roamhq.toolkit as toolkit_module
from langchain_roamhq import ROAM_MCP_URL, RoamToolkit, load_roam_tools, roam_connection

TOOL_NAMES = ("get_me", "meeting_search", "chat_history", "chat_post")


@dataclass
class FakeSession:
    """Just enough of mcp.ClientSession for langchain-mcp-adapters; opens no socket."""

    responses: dict[str, str] = field(default_factory=dict)
    errors: set[str] = field(default_factory=set)
    calls: list[tuple[str, dict[str, Any]]] = field(default_factory=list)

    async def list_tools(self, cursor: str | None = None) -> ListToolsResult:
        return ListToolsResult(
            tools=[
                MCPTool(
                    name=name,
                    description=f"Roam {name}",
                    inputSchema={"type": "object", "properties": {"query": {"type": "string"}}},
                )
                for name in TOOL_NAMES
            ]
        )

    async def call_tool(
        self, name: str, arguments: dict[str, Any] | None = None, **_: Any
    ) -> CallToolResult:
        self.calls.append((name, dict(arguments or {})))
        text = self.responses.get(name, "{}")
        return CallToolResult(
            content=[TextContent(type="text", text=text)], isError=name in self.errors
        )


@pytest.fixture(autouse=True)
def no_env_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ROAM_TOKEN", raising=False)


def test_connection_sends_the_token_as_a_bearer_header() -> None:
    connection = roam_connection("rmp-test")
    assert connection["transport"] == "streamable_http"
    assert connection["url"] == ROAM_MCP_URL
    assert connection["headers"]["Authorization"] == "Bearer rmp-test"
    assert connection["headers"]["User-Agent"].startswith("langchain-roamhq/")


def test_connection_reads_roam_token(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ROAM_TOKEN", "rmp-from-env")
    assert roam_connection()["headers"]["Authorization"] == "Bearer rmp-from-env"


def test_connection_headers_apply_over_the_defaults() -> None:
    connection = roam_connection("rmp-test", headers={"User-Agent": "my-agent"})
    assert connection["headers"]["User-Agent"] == "my-agent"
    assert connection["headers"]["Authorization"] == "Bearer rmp-test"


def test_connection_without_a_token_fails() -> None:
    with pytest.raises(ValueError, match="ROAM_TOKEN"):
        roam_connection()


async def test_load_lists_roam_tools_through_the_session() -> None:
    tools = await load_roam_tools(session=FakeSession())
    assert [tool.name for tool in tools] == list(TOOL_NAMES)
    assert all(isinstance(tool, BaseTool) for tool in tools)


async def test_a_tool_call_reaches_the_session() -> None:
    session = FakeSession(responses={"meeting_search": '{"meetings": []}'})
    tools = await load_roam_tools(session=session, tool_names=["meeting_search"])
    result = await tools[0].ainvoke({"query": "pricing"})
    assert session.calls == [("meeting_search", {"query": "pricing"})]
    assert "meetings" in str(result)


async def test_a_tool_error_goes_back_to_the_model() -> None:
    session = FakeSession(
        responses={"chat_post": "A Roam admin needs to approve this connection"},
        errors={"chat_post"},
    )
    (tool,) = await load_roam_tools(session=session, tool_names=["chat_post"])
    message = await tool.ainvoke(
        {"type": "tool_call", "id": "call-1", "name": "chat_post", "args": {"query": "hi"}}
    )
    assert message.status == "error"
    assert "approve" in str(message.content)


async def test_tool_names_keep_the_listed_tools_in_order() -> None:
    tools = await load_roam_tools(session=FakeSession(), tool_names=["chat_history", "get_me"])
    assert [tool.name for tool in tools] == ["chat_history", "get_me"]


async def test_an_unknown_tool_name_fails() -> None:
    with pytest.raises(ValueError, match="meeting_delete"):
        await load_roam_tools(session=FakeSession(), tool_names=["get_me", "meeting_delete"])


def capture_loader(monkeypatch: pytest.MonkeyPatch) -> dict[str, Any]:
    captured: dict[str, Any] = {}

    async def fake_load(session: Any, **kwargs: Any) -> list[BaseTool]:
        captured["session"] = session
        captured.update(kwargs)
        return []

    monkeypatch.setattr(toolkit_module, "load_mcp_tools", fake_load)
    return captured


async def test_toolkit_connects_with_its_token(monkeypatch: pytest.MonkeyPatch) -> None:
    captured = capture_loader(monkeypatch)
    toolkit = RoamToolkit(token="rmp-secret")
    assert "rmp-secret" not in repr(toolkit)
    assert await toolkit.aget_tools() == []
    assert captured["session"] is None
    assert captured["server_name"] == "roam"
    assert captured["connection"]["headers"]["Authorization"] == "Bearer rmp-secret"


def test_toolkit_get_tools_runs_outside_an_event_loop(monkeypatch: pytest.MonkeyPatch) -> None:
    capture_loader(monkeypatch)
    monkeypatch.setenv("ROAM_TOKEN", "rmp-from-env")
    assert RoamToolkit().get_tools() == []


async def test_toolkit_get_tools_refuses_a_running_loop() -> None:
    with pytest.raises(RuntimeError, match="aget_tools"):
        RoamToolkit(token="rmp-test").get_tools()
