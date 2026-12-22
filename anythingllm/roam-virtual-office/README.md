# Roam Virtual Office

[Roam](https://ro.am) is an all-in-one virtual office: chat, video meetings, recordings, and lobbies in
one app. This agent skill lets an AnythingLLM agent search your Roam meetings, read their Magic
Minutes summaries and transcripts, search and read your chats, and post messages.

The skill calls Roam's hosted MCP server, `https://api.ro.am/mcp`, with a Roam personal access
token. It sees only the meetings, chats and groups the token's owner can see.

## Tools

| Tool | What it does | Roam scope |
| --- | --- | --- |
| `meeting_search` | Find meeting recordings by topic or content | `meetings:read` |
| `meeting_list` | List recent meetings with their summaries and action items | `meetings:read` |
| `meeting_info` | A meeting's summary, action items, chapters and participants | `meetings:read` |
| `meeting_transcript` | A meeting's verbatim transcript (WebVTT) | `meetings:read` |
| `chat_search` | Search messages across your chats, or list recent ones | `chat:history` |
| `chat_history` | Read the messages in a chat or thread | `chat:history` |
| `chat_post` | Post to a chat, group or thread | `chat:send_message` |

`chat_post` is the only tool that changes anything in Roam. AnythingLLM asks you to approve each
message before it is sent, and Roam sends it as the bot persona of your token.

## Setup

1. In Roam, open **User Settings > Developer** and create a personal access token (it starts with
   `rmp-`). Grant only the scopes of the tools you plan to use, from the table above.
2. In AnythingLLM, open **Settings > Community Hub > Import Item**, paste this skill's import ID
   from its Community Hub page, and import it.
3. Open **Settings > Agent Skills**, select **Roam Virtual Office** under Custom Skills, turn it on,
   paste the token, and save.
4. Roam workspaces approve AI assistant connections by default, so a new connection waits until a
   Roam admin approves it in the AInbox under AI Assistants. Until then, calls return an error
   saying that an admin must approve the connection. Your Roam admins control whether AI assistant
   connections are allowed at all; see
   [Admin controls](https://developer.ro.am/docs/integrations/mcp#admin-controls).

## Usage

Start a message with `@agent` in a workspace and ask, for example:

- "@agent What did we decide about pricing in last week's Roam meetings?"
- "@agent Catch me up on the Roam messages about the launch checklist."
- "@agent Summarize my most recent Roam meetings and their action items."

The agent first asks the skill for Roam's tools (`tool: "list"`), then calls one by name with its
arguments as a JSON object (`input`). IDs come from earlier results: a meeting's `meetingId`
(`meeting_search`) or `id` (`meeting_list`), and a message's `chatId` (`chat_search`).

## Connection requirements

- The skill connects only to `api.ro.am` over HTTPS (Streamable HTTP MCP), and bundles no npm
  packages. It needs AnythingLLM's Node 18 or later, for the built-in `fetch`.
- Each call has a 60 second limit, and an answer longer than 40,000 characters is cut. Roam's rate
  limits apply per token.

## Source and support

The source is in [WonderInventions/roam-plugins](https://github.com/WonderInventions/roam-plugins/tree/main/anythingllm).
See Roam's [MCP documentation](https://developer.ro.am/docs/integrations/mcp) and
[privacy policy](https://ro.am/privacy).
