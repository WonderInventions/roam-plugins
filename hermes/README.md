# Roam Virtual Office for Hermes

Connects [Hermes Agent](https://github.com/NousResearch/hermes-agent) to [Roam](https://ro.am), the
all-in-one virtual office, through Roam's hosted MCP server at `https://api.ro.am/mcp`. Ask about
your meetings and conversations, and act on them: search and read meeting transcripts and Magic
Minutes summaries, read and post chat messages, look up people and groups, check your calendar, and
create calendar events and meeting links.

This package is configuration only: `plugin.json` and `mcp.json`. It contains no local code and
runs no local process.

## Install

```bash
hermes plugins install roam-mcp
hermes mcp login roam
```

To install from this repository instead of the catalog:
`hermes plugins install "WonderInventions/roam-plugins#hermes"`.

## Sign in

`hermes mcp login roam` opens Roam's OAuth sign-in in your browser (dynamic client registration and
PKCE). Approve the permissions, and Hermes stores and refreshes the token. You don't put a key in
Hermes configuration. The connection is personal: it sees only the meetings, chats, and groups you
can see.

If your workspace requires admin approval for AI assistants (the default), the connection waits
until a Roam admin approves it in the AInbox under **AI Assistants**, or in **Administration >
Developer**. Until then Roam lists its tools, but every tool call returns an error saying a Roam
admin needs to approve the connection. You don't need to sign in again after approval.

To use a Roam personal access token instead (**User Settings > Developer** in Roam, with only the
scopes you choose), add a server with the same name to your Hermes `config.yaml`. It replaces the
package's URL and keeps its `untrusted` setting:

```yaml
mcp_servers:
  roam:
    url: https://api.ro.am/mcp
    headers:
      Authorization: "Bearer ${ROAM_TOKEN}"
```

## Example prompts

- "What did we decide about pricing in last week's meetings?"
- "Summarize the decisions and action items from my Roam meetings this week"
- "Catch me up on the Roam chat messages I missed today"
- "Post a summary of this PR to the #eng group in Roam"

## Disclosure

- Hosted-only connector. Every tool call goes to `api.ro.am`, which receives the queries and
  parameters Hermes sends and returns data from your Roam workspace: meetings, transcripts and
  summaries, chats, calendars, people and groups. The package runs no shell commands, reads no files
  outside its own, and stores no credentials.
- Sign-in uses OAuth, and Hermes stores and refreshes the token.
- Some tools write to Roam as you: post, update or delete chat messages and reactions, create
  calendar events, create and update meeting links, manage OnAir events, folders and your status
  bubble, and subscribe a URL to Roam webhook events. The package marks the server `untrusted`, so
  Hermes asks before calling Roam's tools (Once, Session or Always, per tool), and those calls fail
  closed in unattended runs such as cron.
- The set of tools is served by Roam's server at runtime and is not covered by the pinned commit of
  this package. Roam's [MCP guide](https://developer.ro.am/docs/integrations/mcp) lists them with
  the scope each needs.
- No telemetry and no self-update.
- [Privacy policy](https://ro.am/privacy) · [Terms of service](https://ro.am/terms)

## Support

- [MCP guide and tool reference](https://developer.ro.am/docs/integrations/mcp)
- [Roam support](https://ro.am/support)
- [Report an issue](https://github.com/WonderInventions/roam-plugins/issues)
