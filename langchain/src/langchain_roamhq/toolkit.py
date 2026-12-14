"""Load Roam's tools from its hosted MCP server as LangChain tools."""

from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncIterator, Iterable, Mapping
from contextlib import asynccontextmanager
from importlib.metadata import PackageNotFoundError, version

from langchain_core.tools import BaseTool, BaseToolkit
from langchain_mcp_adapters.sessions import StreamableHttpConnection, create_session
from langchain_mcp_adapters.tools import load_mcp_tools
from mcp import ClientSession
from pydantic import Field, SecretStr

ROAM_MCP_URL = "https://api.ro.am/mcp"
"""Roam's hosted MCP server. It speaks Streamable HTTP only."""

TOKEN_ENV_VAR = "ROAM_TOKEN"
"""Environment variable read when no token is passed."""

SERVER_NAME = "roam"

try:
    __version__ = version("langchain-roamhq")
except PackageNotFoundError:  # pragma: no cover
    __version__ = "0.0.0"


def roam_connection(
    token: str | None = None,
    *,
    url: str = ROAM_MCP_URL,
    headers: Mapping[str, str] | None = None,
) -> StreamableHttpConnection:
    """Build the Streamable HTTP connection for Roam's MCP server.

    Args:
        token: A Roam personal access token (``rmp-...``) or organization API key
            (``rmk-...``). Defaults to the ``ROAM_TOKEN`` environment variable.
        url: The MCP endpoint.
        headers: Extra HTTP headers, applied over the defaults.

    Raises:
        ValueError: If no token is given and ``ROAM_TOKEN`` is unset.
    """
    resolved = token or os.environ.get(TOKEN_ENV_VAR)
    if not resolved:
        msg = (
            f"No Roam token: pass token=... or set {TOKEN_ENV_VAR}. Create a personal "
            "access token in Roam under User Settings > Developer."
        )
        raise ValueError(msg)
    merged = {
        "Authorization": f"Bearer {resolved}",
        "User-Agent": f"langchain-roamhq/{__version__}",
    }
    if headers:
        merged.update(headers)
    return {"transport": "streamable_http", "url": url, "headers": merged}


@asynccontextmanager
async def roam_session(
    token: str | None = None, *, url: str = ROAM_MCP_URL
) -> AsyncIterator[ClientSession]:
    """Open one initialized MCP session to Roam, to share across many tool calls."""
    async with create_session(roam_connection(token, url=url)) as session:
        await session.initialize()
        yield session


async def load_roam_tools(
    token: str | None = None,
    *,
    url: str = ROAM_MCP_URL,
    tool_names: Iterable[str] | None = None,
    session: ClientSession | None = None,
    handle_tool_errors: bool = True,
) -> list[BaseTool]:
    """Load Roam's MCP tools as LangChain tools.

    Without ``session``, each tool call opens its own connection, so the tools outlive this
    call. With ``session`` (see :func:`roam_session`), the tools use it and stop working once
    it closes.

    Args:
        token: A Roam personal access token or organization API key. Defaults to ``ROAM_TOKEN``.
            Ignored when ``session`` is given.
        url: The MCP endpoint.
        tool_names: Keep only these tools, such as ``["meeting_search", "chat_history"]``.
        session: An initialized MCP session to load and call the tools through.
        handle_tool_errors: Return a tool error to the model instead of raising it.

    Raises:
        ValueError: If no token is available, or ``tool_names`` names a tool Roam doesn't serve.
    """
    connection = None if session is not None else roam_connection(token, url=url)
    tools = await load_mcp_tools(
        session,
        connection=connection,
        server_name=SERVER_NAME,
        handle_tool_errors=handle_tool_errors,
    )
    if tool_names is None:
        return tools
    wanted = list(dict.fromkeys(tool_names))
    by_name = {tool.name: tool for tool in tools}
    unknown = [name for name in wanted if name not in by_name]
    if unknown:
        msg = f"Roam's MCP server has no tool named {', '.join(sorted(unknown))}"
        raise ValueError(msg)
    return [by_name[name] for name in wanted]


class RoamToolkit(BaseToolkit):
    """Roam's tools for LangChain agents, from Roam's hosted MCP server.

    The tools are async: use them from an async agent (``ainvoke``, ``astream``).

    Example:
        .. code-block:: python

            from langchain_roamhq import RoamToolkit

            toolkit = RoamToolkit()  # reads ROAM_TOKEN
            tools = await toolkit.aget_tools()
    """

    token: SecretStr | None = Field(default=None)
    """A Roam personal access token or organization API key. Defaults to ``ROAM_TOKEN``."""

    url: str = ROAM_MCP_URL
    """The MCP endpoint."""

    tool_names: list[str] | None = None
    """Keep only these tools. ``None`` keeps every tool Roam serves."""

    async def aget_tools(self) -> list[BaseTool]:
        """Load the tools from Roam's MCP server."""
        token = self.token.get_secret_value() if self.token else None
        return await load_roam_tools(token, url=self.url, tool_names=self.tool_names)

    def get_tools(self) -> list[BaseTool]:
        """Load the tools synchronously. In async code, use :meth:`aget_tools` instead.

        Raises:
            RuntimeError: If called while an event loop is running in this thread.
        """
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return asyncio.run(self.aget_tools())
        msg = "RoamToolkit.get_tools() can't run inside an event loop; use await aget_tools()"
        raise RuntimeError(msg)
