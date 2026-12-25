# Roam Virtual Office for Agent Zero

Use [Roam](https://ro.am), the virtual office, from Agent Zero: chat, meetings and transcripts, recordings, calendar, events and people. Roam makes this plugin.

Roam runs a hosted MCP server at `https://api.ro.am/mcp`. Agent Zero's own MCP client connects to it, with the steps below. The plugin itself adds one thing, the [`roam-hq`](../skills/roam-hq/SKILL.md) skill, which the agent uses when you build on Roam's API. It has no code and no tools of its own, and it never reads or stores your token.

## Install

Install **Roam Virtual Office** from the Plugin Hub, or install `https://github.com/WonderInventions/roam-plugins` by its Git URL from **Plugins**.

Agent Zero copies the whole repository and reads two things in it: [`plugin.yaml`](../plugin.yaml) and [`skills/`](../skills), both at its root. The rest is for other agents.

## Connect Roam

Agent Zero can't open a browser sign-in for a remote MCP server yet, so you connect with a personal access token.

1. In Roam, open **User Settings > Developer** and click **Create Personal Access Token**. Choose only the scopes the agent needs, then copy the token.
2. In Agent Zero, open **Settings > MCP/A2A > External MCP Servers**. Add this entry to `mcpServers`, with your token in place of `YOUR_PERSONAL_ACCESS_TOKEN`:

   ```json
   {
     "mcpServers": {
       "roam": {
         "type": "streamable-http",
         "url": "https://api.ro.am/mcp",
         "headers": {
           "Authorization": "Bearer YOUR_PERSONAL_ACCESS_TOKEN"
         }
       }
     }
   }
   ```

3. Click **Apply now**. The `roam` server should show a green status and its tools.

If the server shows `operation did not finish` instead, check the token first: Agent Zero reports a refused token as a timeout.

Don't paste the token into a chat. Agent Zero keeps it in its MCP settings.

By default a Roam admin approves a new connection before its tools return data. Until then, every call returns an error that says so. The same token works after the approval.

## Use it

Ask in your own words, for example:

- "What did we decide about pricing in last week's meeting?"
- "Summarize what I missed in chat today."
- "Draft a reply to the design group and show it to me first."

The agent acts as you and sees what you can see. Chat messages are sent as soon as the agent posts them, so ask to see the text first.

## What it connects to

- `api.ro.am`, through Agent Zero's MCP client. Tool results go to the model your agent uses.
- You need a Roam account. Roam allows a burst of 10 calls, then one a second, and 1,000 calls a day for each person.

Tools and scopes: <https://developer.ro.am/docs/integrations/mcp>

## Remove it

Uninstall the plugin from **Plugins**. Then remove the `roam` entry from **External MCP Servers**, and delete the token in Roam under **User Settings > Developer**.

## License

[Apache-2.0](../LICENSE)
