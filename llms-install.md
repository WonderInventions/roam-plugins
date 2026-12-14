# Installing Roam's MCP server in Cline

These instructions are for Cline. Roam's MCP server is hosted by Roam at `https://api.ro.am/mcp`,
so there is nothing to install or build: do not clone this repository, create a server directory,
or run `npm`, `npx`, `pip` or `docker`. Setup is one entry in Cline's MCP settings file,
`cline_mcp_settings.json`.

## 1. Add the server

Read the existing `cline_mcp_settings.json` first and keep every server already in it. Add this
entry under `mcpServers`, using the server name you were given for this installation (or `roam`):

```json
{
  "mcpServers": {
    "roam": {
      "type": "streamableHttp",
      "url": "https://api.ro.am/mcp",
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

`"type": "streamableHttp"` is required. Roam serves Streamable HTTP only. Cline treats an entry with
a `url` and no `type` as SSE, and Roam answers SSE with `405 Method Not Allowed`.

No API key goes in this entry. Roam uses OAuth: the user signs in through their browser in the next
step.

## 2. Sign in

After saving the settings file, Cline connects to the server and shows it in the **MCP Servers**
view with an **Authenticate** button. Ask the user to click **Authenticate**, sign in to Roam in
their browser, and approve the permissions. The connection is personal: it sees only the meetings,
chats, and groups that user can see.

If the user's Roam workspace requires admin approval for AI assistants (the default), the
connection waits until a Roam admin approves it in the AInbox under **AI Assistants**, or in
**Administration > Developer**. Until then Roam lists its tools, but every tool call returns an
error saying a Roam admin needs to approve the connection. Tell the user this if a call fails that
way. They don't need to reconnect after approval.

## 3. Check the connection

Call the `get_me` tool, which takes no arguments and returns the signed-in user's Roam profile. To
show what the server does, `meeting_list` lists recent meetings and `chat_list` lists
conversations. Don't call tools that post or change anything, such as `chat_post`, unless the user
asks for it.

## Alternative: a personal access token

If the user prefers a token to OAuth, or their Cline version doesn't offer **Authenticate**, they can
create a personal access token in Roam under **User Settings > Developer** (it starts with `rmp-`)
and choose its scopes there. Ask the user for the token, and send it as a header:

```json
{
  "mcpServers": {
    "roam": {
      "type": "streamableHttp",
      "url": "https://api.ro.am/mcp",
      "headers": {
        "Authorization": "Bearer rmp-..."
      },
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

A tool whose scope the token wasn't given returns `403` when called.

## Cline CLI

In the Cline CLI, `cline mcp install roam --transport http https://api.ro.am/mcp` opens the
add-server wizard with these values filled in.

## Reference

- Server URL: `https://api.ro.am/mcp` (Streamable HTTP)
- Authentication: OAuth 2.1 with discovery, dynamic client registration and PKCE (S256), or a
  personal access token as `Authorization: Bearer rmp-...`
- Tool reference and scopes: https://developer.ro.am/docs/integrations/mcp
