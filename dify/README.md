# Roam Virtual Office

[Roam](https://ro.am) is an all-in-one virtual office: chat, video meetings, recordings, and lobbies in
one app. This plugin lets Dify agents, chatflows and workflows search your Roam meetings, read their
Magic Minutes summaries and transcripts, search and read your chats, and post messages.

The plugin calls Roam's hosted MCP server, `https://api.ro.am/mcp`, with a Roam personal access
token. It sees only the meetings, chats and groups the token's owner can see.

## Tools

| Tool | What it does | Roam scope |
| --- | --- | --- |
| Search meetings | Find meeting recordings by topic or content | `meetings:read` |
| List meetings | List recent meetings with their summaries and action items | `meetings:read` |
| Get meeting | A meeting's summary, action items, chapters and participants | `meetings:read` |
| Get meeting transcript | A meeting's verbatim transcript (WebVTT) | `meetings:read` |
| Search chats | Search messages across your chats, or list recent ones | `chat:history` |
| Read chat | Read the messages in a chat or thread | `chat:history` |
| Post message | Post to a chat, group or thread | `chat:send_message` |

Post message is the only tool that changes anything in Roam. Roam sends the message as the bot
persona of your token.

## Setup

1. In Roam, open **User Settings > Developer** and create a personal access token (it starts with
   `rmp-`). Grant only the scopes of the tools you plan to use, from the table above.
2. In Dify, install **Roam Virtual Office** from the Marketplace. In the plugin's settings, add an
   API key authorization and paste the token. Dify encrypts it and checks it with Roam's
   `token_info` tool, which reads no meeting or chat data.
3. Roam workspaces approve AI assistant connections by default, so a new connection waits until a
   Roam admin approves it in the AInbox under AI Assistants. Until then, calls return an error saying
   that an admin must approve the connection. Your Roam admins control whether AI assistant
   connections are allowed at all; see
   [Admin controls](https://developer.ro.am/docs/integrations/mcp#admin-controls).

## Usage

- **Agent or chatflow**: add the tools to an Agent node or agent app and ask, for example, "What did
  we decide about pricing in last week's meetings?" or "Catch me up on the Roam messages in #eng
  today."
- **Workflow**: use **List meetings** after a scheduled trigger to collect yesterday's summaries
  and action items, pass them to an LLM node, then **Post message** to send the recap to a group.

IDs come from earlier results: a meeting's `meetingId` (Search meetings) or `id` (List meetings),
and a message's `chatId` (Search chats). Dates for Search meetings and Search chats are
`YYYY-MM-DD`; List meetings and Read chat take RFC 3339 timestamps such as
`2026-12-14T00:00:00Z`.

## Connection requirements

- The plugin connects only to `api.ro.am` over HTTPS (Streamable HTTP MCP). On self-hosted Dify, the
  plugin daemon needs outbound access to that host.
- Each call has a 60 second limit. Roam's rate limits apply per token.

## Privacy

See [PRIVACY.md](PRIVACY.md) and Roam's [privacy policy](https://ro.am/privacy).

## Support

- Source: https://github.com/WonderInventions/roam-plugins/tree/main/dify
- Issues: https://github.com/WonderInventions/roam-plugins/issues
- Contact: developer@ro.am
- Roam's MCP guide and tool reference: https://developer.ro.am/docs/integrations/mcp

This plugin is built and maintained by Roam.
