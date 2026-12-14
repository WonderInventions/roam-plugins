from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from roam_mcp import compact, required_text, respond, text_param


class SearchMeetingsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        yield from respond(
            self,
            "meeting_search",
            compact(
                query=required_text(tool_parameters, "query", "Query"),
                after=text_param(tool_parameters, "after"),
                before=text_param(tool_parameters, "before"),
                timezone=text_param(tool_parameters, "timezone"),
            ),
        )
