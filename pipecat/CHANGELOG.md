# Changelog

All notable changes to `pipecat-roam` are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the package uses
[Semantic Versioning](https://semver.org/).

## [0.1.0] - Unreleased

### Added

- `RoamMCPClient`, a Pipecat `MCPClient` for Roam's hosted MCP server
  (`https://api.ro.am/mcp`) that authenticates with a Roam personal access
  token or organization API key, read from `ROAM_TOKEN` by default.
- `DEFAULT_TOOLS`, the read-only Roam tools offered to the LLM by default:
  `get_me`, `meeting_search`, `meeting_list`, `meeting_info`, `chat_list`,
  `chat_search`, `chat_history` and `calendar_list`.
- A foundational voice agent example, `examples/roam-voice-agent.py`.

Tested with Pipecat v1.18.0.
