# Roam Virtual Office for Pi

[Roam](https://ro.am) is a virtual office with chat, meetings, transcripts, recordings and a calendar. This package
connects [Pi](https://pi.dev) to Roam's hosted MCP server, `https://api.ro.am/mcp`, and adds a skill for using it.

This is Roam the virtual office at ro.am, not Roam Research.

## Install

```bash
pi install npm:@roamhq/pi
```

Start Pi, then sign in:

```text
/mcp login roam
```

Your browser opens for sign-in to Roam. There is no key to paste.

By default a Roam admin approves a new connection before its tools return data. See
[Admin Controls](https://developer.ro.am/docs/integrations/mcp#admin-controls).

## Use

- What did we decide about pricing in this week's meetings?
- Summarize what I missed in the design group since Monday.
- Find the meeting where we discussed the login bug, and quote what was said about the cause.

## What it adds

- The `roam` MCP server. A `roam` entry in your own `mcp.json` takes precedence.
- The `roam-virtual-office` skill.

It runs no other code, and stores nothing itself. Pi keeps the sign-in in its own `mcp-auth.json`.

## Support and privacy

[Support](https://ro.am/support) · [Privacy policy](https://ro.am/privacy) ·
[MCP documentation](https://developer.ro.am/docs/integrations/mcp)
