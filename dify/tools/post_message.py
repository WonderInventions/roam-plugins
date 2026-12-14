from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from roam_mcp import RoamError, compact, required_text, respond, text_param


class PostMessageTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        chat_id = text_param(tool_parameters, "chat_id")
        group_id = text_param(tool_parameters, "group_id")
        if (chat_id is None) == (group_id is None):
            raise RoamError("Give exactly one of Chat ID and Group ID.")
        yield from respond(
            self,
            "chat_post",
            compact(
                chatId=chat_id,
                groupId=group_id,
                text=required_text(tool_parameters, "text", "Text"),
                threadTimestamp=text_param(tool_parameters, "thread_timestamp"),
            ),
        )
