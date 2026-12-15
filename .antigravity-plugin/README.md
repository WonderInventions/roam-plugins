# Roam Virtual Office

[Roam](https://ro.am) is an all-in-one virtual office: chat, video meetings, recordings
(Magicasts), and lobbies in one app. This plugin connects Antigravity to your Roam workspace so
you can ask about your meetings and conversations, act on them, and build integrations against
the Roam API.

## What's included

- **Roam MCP server** (`https://api.ro.am/mcp`). Search and read meeting transcripts and Magic
  Minutes summaries, read and post chat messages, look up people and groups, check your calendar,
  and create calendar events and meeting links.
- **`roam-hq` skill.** Reference for building on the Roam API v1, webhooks, On-Air, and SCIM,
  with the OpenAPI specs bundled. Antigravity loads it when you build a Roam bot, webhook
  consumer, or other integration, or when you run `/roam-hq`.

## Setup

1. Install the plugin and turn it on.
2. When the Roam MCP server connects, sign in to Roam in your browser and approve the
   permissions. The connection is personal: it sees only the meetings, chats, and groups you can
   see.
3. If your workspace requires admin approval for AI assistants (the default), the connection
   waits until a Roam admin approves it in the AInbox under **AI Assistants**, or in
   **Administration > Developer**. Until then the tools are listed, but every call returns an
   error saying approval is needed. You don't need to reconnect after approval.

Your Roam admins control whether AI assistant connections are allowed at all. See
[Admin Controls](https://developer.ro.am/docs/integrations/mcp#admin-controls).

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
