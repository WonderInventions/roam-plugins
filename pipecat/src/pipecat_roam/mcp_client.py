"""Pipecat MCP client for Roam's hosted MCP server."""

import os
from collections.abc import Sequence

from mcp.client.session_group import StreamableHttpParameters
from pipecat.services.mcp_service import MCPClient

ROAM_MCP_URL = "https://api.ro.am/mcp"
"""Roam's hosted MCP server (Streamable HTTP)."""

DEFAULT_TOOLS: tuple[str, ...] = (
    "get_me",
    "meeting_search",
    "meeting_list",
    "meeting_info",
    "chat_list",
    "chat_search",
    "chat_history",
    "calendar_list",
)
"""Roam's read tools whose results suit a voice conversation.

They find meetings and read their Magic Minutes summaries and action items,
search and read chats, and list calendar events. None of them changes anything
in Roam. ``meeting_transcript`` is left out because a full transcript is too
long to answer from in a voice turn; add it when the bot needs exact quotes.
"""


class RoamMCPClient(MCPClient):
    """MCP client for Roam, the virtual office, authenticated with a token.

    Connects to Roam's hosted MCP server over Streamable HTTP, sending a Roam
    personal access token (``rmp-...``) or organization API key (``rmk-...``)
    as a bearer token, and offers the LLM only the tools in ``tools``::

        roam = RoamMCPClient()  # reads ROAM_TOKEN
        context = LLMContext(messages=[...], tools=await roam.tools())

    The connection opens on the first call to :meth:`tools` and closes when
    the pipeline is torn down, as for any :class:`MCPClient`.

    Roam workspaces approve AI assistant connections by default, so a new
    connection waits until a Roam admin approves it in the AInbox under AI
    Assistants. Until then, every tool call returns that error to the LLM.
    """

    def __init__(
        self,
        *,
        token: str | None = None,
        tools: Sequence[str] | None = DEFAULT_TOOLS,
        url: str = ROAM_MCP_URL,
        timeout: float = 30.0,
        sse_read_timeout: float = 300.0,
        **kwargs,
    ):
        """Initialize the Roam MCP client.

        Args:
            token: A Roam personal access token or organization API key. Defaults to
                the ``ROAM_TOKEN`` environment variable.
            tools: Names of the Roam tools to offer the LLM. Defaults to
                :data:`DEFAULT_TOOLS`. ``None`` offers every tool the server lists,
                including tools that post messages and create events.
            url: The MCP endpoint. Defaults to :data:`ROAM_MCP_URL`.
            timeout: Seconds to wait for each HTTP request.
            sse_read_timeout: Seconds to wait for data on a streamed response.
            **kwargs: Passed to :class:`MCPClient`, such as ``tools_output_filters``
                and ``tools_arguments``.

        Raises:
            ValueError: If no token is given and ``ROAM_TOKEN`` is not set, or if
                ``tools`` is empty.
        """
        token = (token if token is not None else os.getenv("ROAM_TOKEN", "")).strip()
        if not token:
            raise ValueError(
                "RoamMCPClient needs a Roam personal access token: pass token= or set ROAM_TOKEN."
            )
        tools_filter = None if tools is None else list(dict.fromkeys(tools))
        if tools_filter == []:
            raise ValueError("tools must name at least one Roam tool, or be None for all of them.")
        super().__init__(
            server_params=StreamableHttpParameters(
                url=url,
                headers={"Authorization": f"Bearer {token}"},
                timeout=timeout,
                sse_read_timeout=sse_read_timeout,
            ),
            tools_filter=tools_filter,
            **kwargs,
        )
