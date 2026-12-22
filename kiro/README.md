# Roam Virtual Office for Kiro

[Roam](https://ro.am) is an all-in-one virtual office: chat, video meetings, recordings, and lobbies in
one app. This power connects Kiro to Roam's hosted MCP server, `https://api.ro.am/mcp`, so you can
search and read meeting transcripts and Magic Minutes summaries, read and post chat messages, look up
people and groups, and check your calendar.

## Setup

1. Add the power in Kiro, or add the server yourself:
   [add Roam to Kiro](https://kiro.dev/launch/mcp/add?name=roam&config=%7B%22url%22%3A%22https%3A%2F%2Fapi.ro.am%2Fmcp%22%7D).
2. When the server connects, sign in to Roam in your browser and approve the permissions. The
   connection is personal: it sees only the meetings, chats, and groups you can see.
3. If your workspace requires admin approval for AI assistants (the default), the connection waits
   until a Roam admin approves it. See
   [Admin Controls](https://developer.ro.am/docs/integrations/mcp#admin-controls).

## Support and privacy

- [Roam support](https://ro.am/support)
- [Privacy policy](https://ro.am/privacy) · [Terms of service](https://ro.am/terms)
- [Roam's MCP documentation](https://developer.ro.am/docs/integrations/mcp)
