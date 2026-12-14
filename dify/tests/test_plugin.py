import asyncio
import importlib
from pathlib import Path

import httpx2
import pytest
import yaml
from conftest import GOOD_TOKEN, TRANSCRIPT, ToolFailure
from dify_plugin import Tool
from dify_plugin.core.utils.class_loader import load_single_subclass_from_source
from dify_plugin.errors.tool import ToolProviderCredentialValidationError

import roam_mcp
from roam_mcp import RoamError

ROOT = Path(__file__).resolve().parents[1]

# The Marketplace's controlled tag vocabulary (docs/marketplace-curation-policy.md).
MARKETPLACE_TAGS = {
    "agent",
    "business",
    "design",
    "education",
    "entertainment",
    "finance",
    "image",
    "news",
    "other",
    "productivity",
    "rag",
    "search",
    "social",
    "travel",
    "utilities",
    "videos",
    "weather",
    "llm",
    "model_provider",
    "audio",
    "document",
    "devtools",
    "database",
    "security",
    "translation",
}


def tool(module: str, class_name: str, token: str = GOOD_TOKEN) -> Tool:
    cls = getattr(importlib.import_module(f"tools.{module}"), class_name)
    return cls.from_credentials({"access_token": token})


def invoke(module: str, class_name: str, parameters: dict, token: str = GOOD_TOKEN) -> list:
    return list(tool(module, class_name, token).invoke(parameters))


def only_json(messages: list):
    assert len(messages) == 1
    assert messages[0].type.value == "json"
    return messages[0].message.json_object


class TestMeetings:
    def test_search_sends_query_and_dates(self, roam):
        result = only_json(
            invoke(
                "search_meetings",
                "SearchMeetingsTool",
                {"query": " pricing ", "after": "2026-12-01", "before": "", "timezone": None},
            )
        )
        assert roam.calls == [("meeting_search", {"query": "pricing", "after": "2026-12-01"})]
        assert result == {"meetings": [{"meetingId": "m-1", "name": "Pricing review"}]}
        assert set(roam.authorizations) == {f"Bearer {GOOD_TOKEN}"}

    def test_search_requires_a_query(self, roam):
        with pytest.raises(RoamError, match="Query is required"):
            invoke("search_meetings", "SearchMeetingsTool", {"query": "  "})
        assert roam.calls == []

    def test_list_adds_summaries_and_clamps_the_limit(self, roam):
        invoke("list_meetings", "ListMeetingsTool", {"limit": 500})
        assert roam.calls == [("meeting_list", {"limit": 50, "expand": "summary,actionItems"})]

    def test_list_without_summaries(self, roam):
        invoke(
            "list_meetings",
            "ListMeetingsTool",
            {"after": "2026-12-14T00:00:00Z", "limit": 5.0, "with_summaries": False},
        )
        assert roam.calls == [("meeting_list", {"after": "2026-12-14T00:00:00Z", "limit": 5})]

    def test_get_meeting(self, roam):
        result = only_json(invoke("get_meeting", "GetMeetingTool", {"meeting_id": "m-1"}))
        assert roam.calls == [("meeting_info", {"id": "m-1"})]
        assert result["summary"] == "Agreed on pricing."

    def test_transcript_is_text(self, roam):
        messages = invoke(
            "get_meeting_transcript", "GetMeetingTranscriptTool", {"meeting_id": "m-1"}
        )
        assert [m.type.value for m in messages] == ["text"]
        assert messages[0].message.text == TRANSCRIPT

    def test_tool_error_is_shown(self, roam):
        roam.replies["meeting_transcript"] = ToolFailure(
            "404 transcript_pending: the transcript is still processing"
        )
        with pytest.raises(RoamError, match="^Roam: 404 transcript_pending"):
            invoke("get_meeting_transcript", "GetMeetingTranscriptTool", {"meeting_id": "m-2"})


class TestChats:
    def test_search_maps_groups_and_sort(self, roam):
        result = only_json(
            invoke(
                "search_chats",
                "SearchChatsTool",
                {"query": "", "sort": "recent", "groups": "eng, design,", "limit": 20},
            )
        )
        assert roam.calls == [
            ("chat_search", {"sort": "recent", "in": ["eng", "design"], "limit": 20})
        ]
        assert result["messages"][0]["chatId"] == "c-1"

    def test_search_rejects_an_unknown_sort(self, roam):
        with pytest.raises(RoamError, match="Sort must be"):
            invoke("search_chats", "SearchChatsTool", {"sort": "oldest"})
        assert roam.calls == []

    def test_read_chat_thread(self, roam):
        invoke(
            "read_chat",
            "ReadChatTool",
            {"chat_id": "c-1", "thread_timestamp": "2026-12-14T15:00:00.000000Z", "limit": 0},
        )
        assert roam.calls == [
            (
                "chat_history",
                {"chatId": "c-1", "threadTimestamp": "2026-12-14T15:00:00.000000Z", "limit": 1},
            )
        ]

    def test_post_to_a_chat(self, roam):
        result = only_json(
            invoke("post_message", "PostMessageTool", {"chat_id": "c-1", "text": "Shipped **v2**"})
        )
        assert roam.calls == [("chat_post", {"chatId": "c-1", "text": "Shipped **v2**"})]
        assert result["timestamp"] == "2026-12-14T15:01:00.000000Z"

    def test_post_to_a_group_thread(self, roam):
        invoke(
            "post_message",
            "PostMessageTool",
            {"group_id": "g-1", "text": "Done", "thread_timestamp": "2026-12-14T15:00:00Z"},
        )
        assert roam.calls == [
            (
                "chat_post",
                {"groupId": "g-1", "text": "Done", "threadTimestamp": "2026-12-14T15:00:00Z"},
            )
        ]

    @pytest.mark.parametrize(
        "targets", [{}, {"chat_id": "c-1", "group_id": "g-1"}, {"chat_id": " ", "group_id": ""}]
    )
    def test_post_needs_exactly_one_target(self, roam, targets):
        with pytest.raises(RoamError, match="exactly one of Chat ID and Group ID"):
            invoke("post_message", "PostMessageTool", {"text": "Hi", **targets})
        assert roam.calls == []


class TestProtocol:
    def test_modern_server(self, roam):
        roam_mcp.call_tool(GOOD_TOKEN, "token_info", {})
        assert "server/discover" in roam.methods
        assert "initialize" not in roam.methods
        assert roam.methods.count("tools/call") == 1

    def test_legacy_server_falls_back_to_initialize(self, roam):
        roam.legacy_only = True
        result = roam_mcp.call_tool(GOOD_TOKEN, "meeting_info", {"id": "m-1"})
        assert result["summary"] == "Agreed on pricing."
        assert roam.methods[0] == "server/discover"
        assert "initialize" in roam.methods
        assert roam.methods.count("tools/call") == 1


class TestErrors:
    def test_rejected_token_never_appears_in_the_error(self, roam):
        with pytest.raises(RoamError) as raised:
            invoke("get_meeting", "GetMeetingTool", {"meeting_id": "m-1"}, token="rmp-wrong")
        assert "rejected the access token" in str(raised.value)
        assert "rmp-wrong" not in str(raised.value)

    @pytest.mark.parametrize(
        ("status", "message"),
        [
            (403, "lack the scope"),
            (429, "rate limit"),
            (503, r"unavailable \(HTTP 503\)"),
        ],
    )
    def test_http_errors(self, roam, status, message):
        roam.http_status = status
        with pytest.raises(RoamError, match=message):
            roam_mcp.call_tool(GOOD_TOKEN, "meeting_info", {"id": "m-1"})

    @pytest.mark.parametrize("token", ["", "   ", None, "rmp-a b"])
    def test_missing_token_makes_no_request(self, roam, token):
        with pytest.raises(RoamError, match="Add a Roam personal access token"):
            roam_mcp.call_tool(token, "token_info", {})
        assert roam.authorizations == []

    def test_unreachable_server(self, monkeypatch):
        def refuse(request):
            raise httpx2.ConnectError("connection refused", request=request)

        def http_client(token, record_status):
            return httpx2.AsyncClient(transport=httpx2.MockTransport(refuse))

        monkeypatch.setattr(roam_mcp, "_http_client", http_client)
        with pytest.raises(RoamError, match="Could not reach Roam"):
            roam_mcp.call_tool(GOOD_TOKEN, "token_info", {})

    def test_slow_server_times_out(self, monkeypatch):
        async def stall(request):
            await asyncio.sleep(5)

        def http_client(token, record_status):
            return httpx2.AsyncClient(transport=httpx2.MockTransport(stall))

        monkeypatch.setattr(roam_mcp, "_http_client", http_client)
        monkeypatch.setattr(roam_mcp, "CALL_TIMEOUT_SECONDS", 0.2)
        with pytest.raises(RoamError, match="did not answer within"):
            roam_mcp.call_tool(GOOD_TOKEN, "token_info", {})

    def test_oversized_result(self, roam, monkeypatch):
        monkeypatch.setattr(roam_mcp, "MAX_RESULT_CHARS", 10)
        with pytest.raises(RoamError, match="larger than 1 MB"):
            roam_mcp.call_tool(GOOD_TOKEN, "meeting_transcript", {"id": "m-1"})


class TestProvider:
    def provider(self):
        cls = load_single_subclass_from_source(
            module_name="provider.roam",
            script_path=str(ROOT / "provider" / "roam.py"),
            parent_type=importlib.import_module("dify_plugin").ToolProvider,
        )
        return cls()

    def test_valid_token(self, roam):
        self.provider()._validate_credentials({"access_token": GOOD_TOKEN})
        assert roam.calls == [("token_info", {})]

    def test_invalid_token(self, roam):
        with pytest.raises(
            ToolProviderCredentialValidationError, match="rejected the access token"
        ):
            self.provider()._validate_credentials({"access_token": "rmp-wrong"})


class TestPackage:
    def load(self, path: str) -> dict:
        return yaml.safe_load((ROOT / path).read_text())

    def test_every_tool_loads_one_tool_class(self):
        provider = self.load("provider/roam.yaml")
        assert len(provider["tools"]) == 7
        for tool_yaml in provider["tools"]:
            spec = self.load(tool_yaml)
            source = spec["extra"]["python"]["source"]
            cls = load_single_subclass_from_source(
                module_name=source.removesuffix(".py").replace("/", "."),
                script_path=str(ROOT / source),
                parent_type=Tool,
            )
            assert cls.__module__.endswith(spec["identity"]["name"])
            assert spec["identity"]["author"] == "roam"

    def test_manifest_matches_the_code(self):
        manifest = self.load("manifest.yaml")
        provider = self.load("provider/roam.yaml")
        assert manifest["version"] == roam_mcp.PLUGIN_VERSION
        assert manifest["tags"] == provider["identity"]["tags"]
        assert set(manifest["tags"]) <= MARKETPLACE_TAGS
        assert manifest["network"]["domains"] == [httpx2.URL(roam_mcp.SERVER_URL).host]
        assert (ROOT / "_assets" / manifest["icon"]).is_file()
        assert (ROOT / manifest["privacy"]).is_file()

    def test_readme_links_the_source(self):
        readme = (ROOT / "README.md").read_text()
        assert "https://github.com/WonderInventions/roam-plugins" in readme
