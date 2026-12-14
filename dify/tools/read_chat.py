from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from roam_mcp import compact, int_param, required_text, respond, text_param


class ReadChatTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        yield from respond(
            self,
            "chat_history",
            compact(
                chatId=required_text(tool_parameters, "chat_id", "Chat ID"),
                threadTimestamp=text_param(tool_parameters, "thread_timestamp"),
                after=text_param(tool_parameters, "after"),
                before=text_param(tool_parameters, "before"),
                limit=int_param(tool_parameters, "limit", low=1, high=200),
            ),
        )
