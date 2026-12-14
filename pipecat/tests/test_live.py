"""Smoke test against Roam itself. It runs only when ROAM_TOKEN is set."""

import json
import os

import pytest
from test_roam_mcp_client import by_name, call

from pipecat_roam import DEFAULT_TOOLS, RoamMCPClient

pytestmark = pytest.mark.skipif(
    not os.getenv("ROAM_TOKEN"), reason="set ROAM_TOKEN to run against Roam"
)


async def test_lists_tools_and_reads_the_token_owner():
    client = RoamMCPClient()
    try:
        tools = by_name(await client.tools())
        me = await call(tools["get_me"], {})
    finally:
        await client.close()
    assert set(tools) == set(DEFAULT_TOOLS)
    assert "id" in json.loads(me)
