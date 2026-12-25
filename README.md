# Roam Virtual Office

[Roam](https://ro.am) is an all-in-one virtual office: chat, video meetings, recordings
(Magicasts), and lobbies in one app. This repository holds the packages that connect AI agents to
your Roam workspace, so you can ask about your meetings and conversations, act on them, and build
integrations against the Roam API.

## What's included

- **Roam MCP server** (`https://api.ro.am/mcp`). Search and read meeting transcripts and Magic
  Minutes summaries, read and post chat messages, look up people and groups, check your calendar,
  and create calendar events and meeting links.
- **`roam-hq` skill.** Reference for building on the Roam API v1, webhooks, On-Air, and SCIM,
  with the OpenAPI specs bundled. Agents that load skills use it when you build a Roam bot,
  webhook consumer, or other integration, or when you run `/roam-hq`.

## Agents

| Agent | Package | What it installs |
| --- | --- | --- |
| Google Antigravity | [`.antigravity-plugin/`](.antigravity-plugin/plugin.json) | The MCP server and the `roam-hq` skill |
| DeepSeek Harness | [`dsh/`](dsh/README.md) | The MCP server, with sign-in from the Plugins page |
| Devin | [`.devin-plugin/`](.devin-plugin/plugin.json) | The MCP server and the `roam-hq` skill |
| Hermes Agent | [`hermes/`](hermes/README.md) | The MCP server (`hermes plugins install roam`) |
| Cline | [`llms-install.md`](llms-install.md) | The MCP server, set up by Cline from these instructions |
| Kilo Code | [`kilo.json`](#other-clients) | The MCP server, with OAuth or a personal access token |
| LangChain | [`langchain/`](langchain/README.md) | `langchain-roamhq`, Roam's tools for LangChain agents |
| Strands Agents | [`strands/`](strands/README.md) | A guide to the MCP server from a Strands agent |
| Dify | [`dify/`](dify/README.md) | Roam Virtual Office, a tool plugin that uses a personal access token |
| Pipecat | [`pipecat/`](pipecat/README.md) | `pipecat-roam`, Roam's read tools for voice agents |
| AnythingLLM | [`anythingllm/`](anythingllm/roam-virtual-office/README.md) | Roam Virtual Office, an agent skill that uses a personal access token |
| Gemini CLI | [`gemini-extension.json`](gemini-extension.json) | The MCP server and the `roam-hq` skill (`gemini extensions install https://github.com/WonderInventions/roam-plugins`) |
| Grok Build | [`.grok-plugin/`](.grok-plugin/plugin.json) | The MCP server ([`.mcp.json`](.mcp.json)) and the `roam-hq` skill |
| Kiro | [`kiro/`](kiro/README.md) | The MCP server, as a Kiro power |
| Pi | [`pi/`](pi/README.md) | The MCP server and a skill for using it (`pi install npm:@roamhq/pi`) |
| Agent Zero | [`plugin.yaml`](plugin.yaml) | The `roam-hq` skill, and the steps to add the MCP server with a personal access token ([`agent-zero/`](agent-zero/README.md)) |
||||||| 6471367
| Kiro Crew | [`kiro-crew/`](kiro-crew/README.md) | The MCP server and a skill for working in Roam, as a Kiro Crew app |
||||||| 6471367

[`mcp_config.json`](mcp_config.json) is the server configuration the plugins share.

## Setup

1. Install the package for your agent and turn it on, or add the server to your client (see
   [Other clients](#other-clients)).
2. When the Roam MCP server connects, sign in to Roam in your browser and approve the
   permissions. The connection is personal: it sees only the meetings, chats, and groups you can
   see.
3. If your workspace requires admin approval for AI assistants (the default), the connection
   waits until a Roam admin approves it in the AInbox under **AI Assistants**, or in
   **Administration > Developer**. Until then the tools are listed, but every call returns an
   error saying approval is needed. You don't need to reconnect after approval.

Your Roam admins control whether AI assistant connections are allowed at all. See
[Admin Controls](https://developer.ro.am/docs/integrations/mcp#admin-controls).

Clients that can't sign in with OAuth can send a personal access token instead. In Roam, open
**User Settings > Developer**, click **Create Personal Access Token**, choose the scopes the tools
you use need, and send the token (it starts with `rmp-`) as `Authorization: Bearer <token>`.

## Other clients

The server speaks Streamable HTTP only. A client that connects over SSE gets
`405 Method Not Allowed`, so choose Streamable HTTP (sometimes labelled HTTP or SHTTP) wherever a
client asks for the transport.

- **Claude**: **Settings > Connectors > Add custom connector**, name `Roam`, URL
  `https://api.ro.am/mcp`, then **Connect**.
- **ChatGPT**: **Settings > Apps > Advanced Settings**, turn on **Developer Mode**, click
  **Create app**, and enter the name `Roam` and the URL `https://api.ro.am/mcp`.
- **Cursor**: install Roam from the Cursor Marketplace, or add it to `~/.cursor/mcp.json`:

  ```json
  { "mcpServers": { "roam": { "type": "http", "url": "https://api.ro.am/mcp" } } }
  ```

- **VS Code**: `code --add-mcp '{"name":"roam","type":"http","url":"https://api.ro.am/mcp"}'`,
  then sign in when VS Code asks.
- **Raycast**: add a server over HTTP with the URL `https://api.ro.am/mcp`, then sign in when
  Raycast asks.
- **LM Studio** (0.4.10 or later):
  [add Roam to LM Studio](https://lmstudio.ai/install-mcp?name=roam&config=eyJ1cmwiOiJodHRwczovL2FwaS5yby5hbS9tY3AifQ==),
  or add `"roam": { "url": "https://api.ro.am/mcp" }` under `mcpServers` in its `mcp.json`, then sign in when LM
  Studio asks.
- **OpenHands**: add a custom MCP server with the SHTTP transport (the form defaults to SSE) and the
  URL `https://api.ro.am/mcp`.
- **Cline**: in **MCP Servers > Remote Servers**, add the server name `roam`, the URL
  `https://api.ro.am/mcp` and the **Streamable HTTP** transport, then click **Authenticate**. See
  [llms-install.md](llms-install.md).
- **Kilo Code**: in the VS Code extension, **Settings > MCP > Add Server > Remote (HTTP)** with the
  URL `https://api.ro.am/mcp`; in the CLI, add it to `kilo.json`. Kilo starts the OAuth sign-in when
  it connects.

  ```json
  { "mcp": { "roam": { "type": "remote", "url": "https://api.ro.am/mcp" } } }
  ```

- **Codex**: `codex mcp add roam --url https://api.ro.am/mcp`.
- **Clients that only run local servers**: bridge with
  [`mcp-remote`](https://www.npmjs.com/package/mcp-remote) and a personal access token:

  ```bash
  npx mcp-remote https://api.ro.am/mcp --header "Authorization: Bearer <personal access token>"
  ```

Any other MCP client can connect with OAuth: Roam publishes its metadata at
`https://api.ro.am/.well-known/oauth-protected-resource` and supports dynamic client registration
and PKCE (S256) for public clients.

## Example prompts

- "What did we decide about pricing in last week's meetings?"
- "Summarize the decisions and action items from my Roam meetings this week"
- "Catch me up on the Roam chat messages I missed today"
- "Post a summary of this PR to the #eng group in Roam"
- "Build a bot that posts our CI failures to a Roam group"

## Links

- [MCP guide and tool reference](https://developer.ro.am/docs/integrations/mcp)
- [Roam developer docs](https://developer.ro.am)
- [Support](https://ro.am/support)
- [Privacy policy](https://ro.am/privacy) · [Terms of service](https://ro.am/terms)
