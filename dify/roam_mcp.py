"""Call tools on Roam's hosted MCP server with a personal access token.

Each Dify invocation opens one connection to https://api.ro.am/mcp, calls one
tool and closes the connection, so the plugin holds no state between calls.
"""

from __future__ import annotations

import asyncio
import json
from collections.abc import Generator
from typing import Any

import httpx2
from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from mcp import Client, MCPError
from mcp.client.streamable_http import streamable_http_client
from mcp_types import CallToolResult, Implementation, TextContent

SERVER_URL = "https://api.ro.am/mcp"
PLUGIN_VERSION = "0.1.0"
CALL_TIMEOUT_SECONDS = 60
MAX_RESULT_CHARS = 1_000_000
MAX_ERROR_CHARS = 500

_HTTP_ERRORS = {
    401: "Roam rejected the access token. Check that it is a current Roam personal access token.",
    403: (
        "Roam refused the request. The token may lack the scope this tool needs, "
        "or your Roam admins may not allow AI assistant connections."
    ),
    429: "Roam's rate limit was reached. Try again in a minute.",
}


class RoamError(Exception):
    """An error whose message is safe to show in Dify: it never carries the token."""


def call_tool(token: str, name: str, arguments: dict[str, Any]) -> Any:
    """Call one Roam MCP tool and return its result.

    Returns the tool's structured content, its text parsed as JSON, or its text
    as is (a meeting transcript is WebVTT).

    Raises:
        RoamError: If the token is missing, Roam cannot be reached, or the tool fails.
    """
    if not isinstance(token, str) or not token.strip() or any(c.isspace() for c in token.strip()):
        raise RoamError("Add a Roam personal access token in the plugin's credentials.")
    statuses: list[int] = []
    try:
        result = asyncio.run(_call(token.strip(), name, arguments, statuses))
    except Exception as error:
        raise _safe_error(error, statuses) from None
    return _result_value(result)


async def _call(
    token: str, name: str, arguments: dict[str, Any], statuses: list[int]
) -> CallToolResult:
    async def record_status(response: httpx2.Response) -> None:
        statuses.append(response.status_code)

    async with asyncio.timeout(CALL_TIMEOUT_SECONDS):
        async with (
            _http_client(token, record_status) as http,
            Client(
                streamable_http_client(SERVER_URL, http_client=http),
                client_info=Implementation(name="roam-dify-plugin", version=PLUGIN_VERSION),
                read_timeout_seconds=CALL_TIMEOUT_SECONDS,
                cache=None,
            ) as client,
        ):
            return await client.call_tool(name, arguments)


def _http_client(token: str, record_status) -> httpx2.AsyncClient:
    return httpx2.AsyncClient(
        headers={"Authorization": f"Bearer {token}"},
        timeout=httpx2.Timeout(30, read=CALL_TIMEOUT_SECONDS),
        event_hooks={"response": [record_status]},
    )


def _leaf_errors(error: BaseException) -> list[BaseException]:
    if isinstance(error, BaseExceptionGroup):
        return [leaf for sub in error.exceptions for leaf in _leaf_errors(sub)]
    return [error]


def _safe_error(error: BaseException, statuses: list[int]) -> RoamError:
    # The transport reports an HTTP rejection as a generic MCP error, so the
    # status the response hook saw is the better explanation.
    for status in reversed(statuses):
        if status in _HTTP_ERRORS:
            return RoamError(_HTTP_ERRORS[status])
        if status >= 500:
            return RoamError(f"Roam's MCP server is unavailable (HTTP {status}). Try again later.")
    leaves = _leaf_errors(error)
    for leaf in leaves:
        if isinstance(leaf, RoamError):
            return leaf
    for leaf in leaves:
        if isinstance(leaf, TimeoutError | httpx2.TimeoutException):
            return RoamError(f"Roam did not answer within {CALL_TIMEOUT_SECONDS} seconds.")
    for leaf in leaves:
        if isinstance(leaf, MCPError):
            return RoamError(f"Roam returned an error: {_truncate(leaf.error.message)}")
    for leaf in leaves:
        if isinstance(leaf, httpx2.HTTPError):
            return RoamError("Could not reach Roam's MCP server. Check the network connection.")
    return RoamError("The call to Roam failed.")


def _truncate(text: str) -> str:
    text = " ".join(text.split())
    return text if len(text) <= MAX_ERROR_CHARS else text[:MAX_ERROR_CHARS] + "..."


def _result_value(result: CallToolResult) -> Any:
    text = "".join(block.text for block in result.content if isinstance(block, TextContent))
    if result.is_error:
        raise RoamError(f"Roam: {_truncate(text) or 'the tool call failed.'}")
    if result.structured_content is not None:
        return result.structured_content
    if len(text) > MAX_RESULT_CHARS:
        raise RoamError("Roam's answer is larger than 1 MB. Narrow the request and try again.")
    try:
        return json.loads(text)
    except ValueError:
        return text


def respond(tool: Tool, name: str, arguments: dict[str, Any]) -> Generator[ToolInvokeMessage]:
    """Call a Roam tool with the provider's token and yield its result as a Dify message."""
    value = call_tool(tool.runtime.credentials.get("access_token", ""), name, arguments)
    if isinstance(value, dict | list):
        yield tool.create_json_message(value)
    else:
        yield tool.create_text_message(str(value))


def compact(**values: Any) -> dict[str, Any]:
    """Drop parameters the user left empty, so Roam applies its own defaults."""
    return {key: value for key, value in values.items() if value is not None and value != ""}


def text_param(parameters: dict[str, Any], name: str) -> str | None:
    """Read an optional text parameter, trimmed, or None when empty."""
    value = parameters.get(name)
    if value is None:
        return None
    value = str(value).strip()
    return value or None


def required_text(parameters: dict[str, Any], name: str, label: str) -> str:
    """Read a text parameter that must not be empty."""
    value = text_param(parameters, name)
    if value is None:
        raise RoamError(f"{label} is required.")
    return value


def int_param(parameters: dict[str, Any], name: str, *, low: int, high: int) -> int | None:
    """Read an optional whole number, clamped to Roam's accepted range."""
    value = parameters.get(name)
    if value is None or value == "":
        return None
    try:
        number = int(float(value))
    except (TypeError, ValueError):
        raise RoamError(f"{name} must be a whole number.") from None
    return max(low, min(high, number))


def list_param(parameters: dict[str, Any], name: str) -> list[str] | None:
    """Read a comma-separated text parameter as a list, or None when empty."""
    value = text_param(parameters, name)
    if value is None:
        return None
    items = [item.strip() for item in value.split(",") if item.strip()]
    return items or None
