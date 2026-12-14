from collections.abc import Generator
from typing import Any

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage

from roam_mcp import required_text, respond


class GetMeetingTranscriptTool(Tool):
    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        meeting_id = required_text(tool_parameters, "meeting_id", "Meeting ID")
        yield from respond(self, "meeting_transcript", {"id": meeting_id})
