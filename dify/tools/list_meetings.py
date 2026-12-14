from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from roam_mcp import compact, int_param, respond, text_param


class ListMeetingsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        with_summaries = tool_parameters.get("with_summaries")
        yield from respond(
            self,
            "meeting_list",
            compact(
                after=text_param(tool_parameters, "after"),
                before=text_param(tool_parameters, "before"),
                limit=int_param(tool_parameters, "limit", low=1, high=50),
                expand=None if with_summaries is False else "summary,actionItems",
            ),
        )
