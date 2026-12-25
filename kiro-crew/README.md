# Roam Virtual Office for Kiro Crew

[Roam](https://ro.am) is a virtual office: chat, meetings, recordings, calendar, events and people in
one app. This Kiro Crew app connects your agents to it, so you can ask "What did we decide about pricing
in last week's meeting?" or have an agent draft the follow-ups.

It adds two things:

- **Roam's hosted MCP server**, `https://api.ro.am/mcp` (Streamable HTTP, sign-in with OAuth).
- **The `roam-virtual-office` skill**, which tells agents how to find things in Roam, to ask before they
  post or change anything, and what to do when a connection waits for approval.

The app has no backend, install script, lifecycle hook, cron job or dashboard page, so nothing from it
runs on your machine.

## Install

From the App Store: **Roam Virtual Office**, **Install**, trust the app when asked, then **Enable**.

From a local clone:

```bash
git clone https://github.com/WonderInventions/roam-plugins
kirocrew app install "$PWD/roam-plugins/kiro-crew"
# trust the app in the dashboard, then:
kirocrew app enable roam-virtual-office
```

Kiro Crew registers a third-party app's server and skill only after you trust that app. Trust this one
app (`agent.apps_trusted`). You don't need `agent.apps_allow_third_party`, which trusts every app.

The trust prompt is the same for every third-party app, so it says the app can run its own code. This app has
no code to run.

It needs Kiro Crew 0.14.0 or later.

## Sign in

You need a Roam account.

1. Start a new chat and name the server, for example "List my Roam meetings from this week."
2. Click **Authorize** on the banner, sign in to Roam in the browser and choose the permissions to allow.
   There is no key to paste.
3. By default a Roam admin approves a new connection before its tools return data. Until then the tools
   are listed, but each call returns an error saying approval is needed. You don't need to sign in again
   afterwards. See [Admin Controls](https://developer.ro.am/docs/integrations/mcp#admin-controls).

If the tools are missing after you sign in, start a new chat.

## Data

- The connection is personal: it sees only the meetings, chats, calendar and groups you can see.
- Requests go from Kiro Crew to Roam at `api.ro.am`. What the tools return goes to the model your agent
  uses.
- A chat message an agent posts is sent right away. Whether a tool call waits for your approval follows
  your Kiro Crew approval mode.

Disabling or uninstalling the app removes the server and the skill from Kiro Crew. To end the
connection itself, remove it in Roam.

## Files

The app is this folder of [roam-plugins](https://github.com/WonderInventions/roam-plugins). The rest of that
repository is for other agents, and no part of the app.

```
app.json                        manifest: MCP server, skill, store listing
skills/roam-virtual-office/     the agent skill
assets/                         icon, hero images, screenshot
```

## Links

- [Roam's MCP documentation](https://developer.ro.am/docs/integrations/mcp)
- [Roam support](https://ro.am/support)
- [Privacy policy](https://ro.am/privacy) · [Terms of service](https://ro.am/terms)

Apache-2.0
