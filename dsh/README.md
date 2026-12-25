# Roam Virtual Office for DeepSeek Harness

[Roam](https://ro.am) is a virtual office: chat, meetings, recordings, calendar, events and people in
one app. This plugin connects DeepSeek Harness (DSH) to Roam's hosted MCP server,
`https://api.ro.am/mcp`, so an agent can use them in a conversation.

You need a Roam account and DSH 0.3.0-rc.1 or a later 0.3 version, with its Web or Desktop app.

## Install

```sh
dsh plugin --profile web add "github:WonderInventions/roam-plugins#path:/dsh"
```

Use `--profile desktop` for the Desktop app. The plugin is plain JavaScript with no dependencies and no
build step.

## Connect

1. In DSH, open **Plugins**, then **Roam Virtual Office**. Under **Roam account**, click **Connect Roam**.
2. Sign in to Roam in the browser and choose the permissions to allow. There is no key to paste. Use a
   browser on the computer that runs DSH, because the sign-in returns to DSH's own address.
3. By default a Roam admin approves a new connection before its tools return data. Until then Roam's
   tools are listed, but each call returns an error saying approval is needed. You don't need to sign
   in again afterwards. See
   [Admin Controls](https://developer.ro.am/docs/integrations/mcp#admin-controls).

Then ask for something, such as "What did we decide about pricing in last week's meeting?"

The connection is personal: it sees only the meetings, chats, calendar and groups you can see. A chat
message the agent posts is sent right away. What the tools return goes to the model you use in DSH.

## Remove

Click **Sign out** on the plugin's page first: it deletes the sign-in saved on this computer. Then run
`dsh plugin --profile web remove dsh-roam-virtual-office`.

## What it does

[`index.js`](index.js) registers one server, `roam`, with DSH's MCP manager and adds a **Roam account**
section to the plugin's page. DSH does the OAuth sign-in and keeps and refreshes the token. The tools
appear as `mcp__roam__*` and load on demand. `npm test` checks the registration without DSH.

## Support and privacy

- [Roam's MCP documentation](https://developer.ro.am/docs/integrations/mcp)
- [Roam support](https://ro.am/support)
- [Privacy policy](https://ro.am/privacy) · [Terms of service](https://ro.am/terms)

Apache-2.0
