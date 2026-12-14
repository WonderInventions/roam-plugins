"""A fake Roam MCP server, reached through the plugin's real MCP client over HTTP.

The plugin's HTTP client is swapped for one whose transport is an in-process
ASGI app, so the tests exercise Streamable HTTP, the bearer header and the
error mapping without any network access.
"""

import json
import sys
from pathlib import Path
from typing import Any

# Imported first so gevent patches the standard library, as in the plugin runtime.
import dify_plugin  # noqa: F401
import httpx2
import mcp_types as types
import pytest
from mcp.server import Server

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import roam_mcp  # noqa: E402

GOOD_TOKEN = "rmp-test-token"

TRANSCRIPT = "WEBVTT\n\n00:00.000 --> 00:02.000\n<v Ada>We ship on Friday.</v>\n"

DEFAULT_REPLIES: dict[str, Any] = {
    "token_info": {"user": {"id": "u-1", "name": "Ada"}, "scopes": ["meetings:read"]},
    "meeting_search": {"meetings": [{"meetingId": "m-1", "name": "Pricing review"}]},
    "meeting_list": {"meetings": [{"id": "m-1", "summary": "Agreed on pricing."}]},
    "meeting_info": {"id": "m-1", "summary": "Agreed on pricing.", "actionItems": []},
    "meeting_transcript": TRANSCRIPT,
    "chat_search": {"messages": [{"chatId": "c-1", "text": "Budget is approved"}]},
    "chat_history": {"messages": [{"timestamp": "2026-12-14T15:00:00.000000Z", "text": "Hi"}]},
    "chat_post": {"chatId": "c-1", "timestamp": "2026-12-14T15:01:00.000000Z"},
}


class ToolFailure:
    """A reply that makes the fake server report a tool error, as Roam does."""

    def __init__(self, text: str) -> None:
        self.text = text


class FakeRoam:
    """Records every tool call and answers from `replies`, or with `http_status`.

    With `legacy_only`, it answers `server/discover` the way a server that
    predates the 2026-07-28 protocol does, so the client falls back to the
    `initialize` handshake.
    """

    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self.authorizations: list[str | None] = []
        self.methods: list[str | None] = []
        self.replies: dict[str, Any] = dict(DEFAULT_REPLIES)
        self.http_status: int | None = None
        self.legacy_only = False

    def _server(self) -> Server:
        async def on_list_tools(ctx, params) -> types.ListToolsResult:
            return types.ListToolsResult(
                tools=[
                    types.Tool(name=name, input_schema={"type": "object"}) for name in self.replies
                ]
            )

        async def on_call_tool(ctx, params) -> types.CallToolResult:
            self.calls.append((params.name, dict(params.arguments or {})))
            reply = self.replies[params.name]
            if isinstance(reply, ToolFailure):
                return types.CallToolResult(
                    content=[types.TextContent(type="text", text=reply.text)], is_error=True
                )
            text = reply if isinstance(reply, str) else json.dumps(reply)
            return types.CallToolResult(content=[types.TextContent(type="text", text=text)])

        return Server("roam-fake", on_list_tools=on_list_tools, on_call_tool=on_call_tool)

    def transport(self) -> httpx2.ASGITransport:
        async def app(scope, receive, send):
            if scope["type"] != "http":
                return
            authorization = dict(scope["headers"]).get(b"authorization")
            self.authorizations.append(authorization.decode() if authorization else None)
            status = self.http_status
            if status is None and authorization != f"Bearer {GOOD_TOKEN}".encode():
                status = 401
            if status is not None:
                await send(
                    {
                        "type": "http.response.start",
                        "status": status,
                        "headers": [(b"content-type", b"application/json")],
                    }
                )
                await send({"type": "http.response.body", "body": b'{"error":"rejected"}'})
                return
            body, receive = await _read_body(receive)
            message = json.loads(body) if body else {}
            self.methods.append(message.get("method"))
            if self.legacy_only and message.get("method") == "server/discover":
                error = {"code": -32601, "message": "Method not found"}
                reply = json.dumps({"jsonrpc": "2.0", "id": message.get("id"), "error": error})
                await send(
                    {
                        "type": "http.response.start",
                        "status": 200,
                        "headers": [(b"content-type", b"application/json")],
                    }
                )
                await send({"type": "http.response.body", "body": reply.encode()})
                return
            # Stateless, so every request can get a fresh server of its own.
            server = self._server()
            mcp_app = server.streamable_http_app(
                json_response=True, stateless_http=True, host="api.ro.am"
            )
            async with server.session_manager.run():
                await mcp_app(scope, receive, send)

        return httpx2.ASGITransport(app=app)


async def _read_body(receive):
    """Read a request body, and return a receive that replays it to the app."""
    body = b""
    more = True
    while more:
        event = await receive()
        body += event.get("body", b"")
        more = event.get("more_body", False)
    replayed = False

    async def replay():
        nonlocal replayed
        if replayed:
            return await receive()
        replayed = True
        return {"type": "http.request", "body": body, "more_body": False}

    return body, replay


@pytest.fixture
def roam(monkeypatch) -> FakeRoam:
    fake = FakeRoam()

    def http_client(token, record_status):
        return httpx2.AsyncClient(
            transport=fake.transport(),
            headers={"Authorization": f"Bearer {token}"},
            event_hooks={"response": [record_status]},
        )

    monkeypatch.setattr(roam_mcp, "_http_client", http_client)
    return fake
