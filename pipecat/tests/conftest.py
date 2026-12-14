"""A fake Roam MCP server on localhost, reached over real Streamable HTTP.

`RoamMCPClient` builds its own HTTP transport, so the fake runs as a local
uvicorn server rather than behind a mocked client. It never reaches Roam.
"""

import asyncio
import json
from typing import Any

import mcp_types as types
import pytest
import uvicorn
from mcp.server import Server

GOOD_TOKEN = "rmp-test-token"

REPLIES: dict[str, Any] = {
    "get_me": {"id": "u-1", "name": "Ada Lovelace"},
    "meeting_search": {"meetings": [{"meetingId": "m-1", "name": "Pricing review"}]},
    "meeting_list": {"meetings": [{"id": "m-1", "name": "Pricing review"}]},
    "meeting_info": {"id": "m-1", "summary": "We agreed to keep the Pro price."},
    "meeting_transcript": "WEBVTT\n\n00:00.000 --> 00:02.000\n<v Ada>Keep the price.</v>\n",
    "chat_list": {"chats": [{"chatId": "c-1", "name": "eng"}]},
    "chat_search": {"messages": [{"chatId": "c-1", "text": "Budget is approved"}]},
    "chat_history": {"messages": [{"text": "Ship it"}]},
    "calendar_list": {"events": [{"title": "Standup", "start": "2026-12-15T09:00:00Z"}]},
    "chat_post": {"chatId": "c-1", "timestamp": "2026-12-14T15:01:00Z"},
    "calendar_event_create": {"id": "e-1"},
}


class FakeRoam:
    """Records what reached the server; `url` is its MCP endpoint."""

    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []
        self.authorizations: list[str | None] = []
        self.url = ""

    def app(self):
        async def on_list_tools(ctx, params) -> types.ListToolsResult:
            return types.ListToolsResult(
                tools=[
                    types.Tool(
                        name=name,
                        description=f"Fake {name}",
                        input_schema={
                            "type": "object",
                            "properties": {"query": {"type": "string"}},
                        },
                    )
                    for name in REPLIES
                ]
            )

        async def on_call_tool(ctx, params) -> types.CallToolResult:
            self.calls.append((params.name, dict(params.arguments or {})))
            reply = REPLIES[params.name]
            text = reply if isinstance(reply, str) else json.dumps(reply)
            return types.CallToolResult(content=[types.TextContent(type="text", text=text)])

        server = Server("roam-fake", on_list_tools=on_list_tools, on_call_tool=on_call_tool)
        mcp_app = server.streamable_http_app(json_response=True, host="127.0.0.1")

        async def app(scope, receive, send):
            if scope["type"] == "http":
                authorization = dict(scope["headers"]).get(b"authorization")
                self.authorizations.append(authorization.decode() if authorization else None)
                if authorization != f"Bearer {GOOD_TOKEN}".encode():
                    await send(
                        {
                            "type": "http.response.start",
                            "status": 401,
                            "headers": [(b"content-type", b"application/json")],
                        }
                    )
                    await send({"type": "http.response.body", "body": b'{"error":"no bearer"}'})
                    return
            await mcp_app(scope, receive, send)

        return app


@pytest.fixture
async def roam():
    fake = FakeRoam()
    config = uvicorn.Config(fake.app(), host="127.0.0.1", port=0, log_level="warning")
    server = uvicorn.Server(config)
    task = asyncio.create_task(server.serve())
    while not server.started:
        await asyncio.sleep(0.01)
    port = server.servers[0].sockets[0].getsockname()[1]
    fake.url = f"http://127.0.0.1:{port}/mcp"
    yield fake
    server.should_exit = True
    await task
