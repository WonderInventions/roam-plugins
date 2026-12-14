from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from roam_mcp import RoamError, compact, int_param, list_param, respond, text_param


class SearchChatsTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        sort = text_param(tool_parameters, "sort")
        if sort not in (None, "relevant", "recent"):
            raise RoamError('Sort must be "relevant" or "recent".')
        yield from respond(
            self,
            "chat_search",
            compact(
                query=text_param(tool_parameters, "query"),
                sort=sort,
                **{"in": list_param(tool_parameters, "groups")},
                after=text_param(tool_parameters, "after"),
                before=text_param(tool_parameters, "before"),
                limit=int_param(tool_parameters, "limit", low=1, high=100),
            ),
        )
