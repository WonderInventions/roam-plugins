"""Smoke test against Roam's live MCP server. Runs only when ROAM_TOKEN is set."""

from __future__ import annotations

import os

import pytest

from langchain_roamhq import RoamToolkit, load_roam_tools

pytestmark = pytest.mark.skipif(
    not os.environ.get("ROAM_TOKEN"), reason="set ROAM_TOKEN to a Roam personal access token"
)


async def test_roam_serves_its_tools() -> None:
    names = {tool.name for tool in await RoamToolkit().aget_tools()}
    assert {"get_me", "meeting_search", "chat_list"} <= names


async def test_get_me_answers() -> None:
    # get_me reads the token's own profile and changes nothing. It raises if a Roam admin
    # has yet to approve the connection.
    (get_me,) = await load_roam_tools(tool_names=["get_me"], handle_tool_errors=False)
    assert await get_me.ainvoke({})
