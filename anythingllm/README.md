# Roam Virtual Office for AnythingLLM

[`roam-virtual-office/`](roam-virtual-office/README.md) is the agent skill behind Roam's listing on the
[AnythingLLM Community Hub](https://hub.anythingllm.com/i/agent-skill/Dka2FC5fZkiJc7P35swW). Its own README, which
the listing shows, is for people who use it. This page is for whoever changes it.

## Layout

- `roam-virtual-office/` is what is uploaded, and all of it: `plugin.json`, `handler.js`, `README.md` and
  `LICENSE.txt`. The hub takes the `.js`, `.json`, `.txt` and `.md` files at the top of the folder and nothing in a
  subfolder, so nothing else belongs there.
- `test/` stays out of the upload.

The handler speaks to `https://api.ro.am/mcp` with `fetch` alone, so the skill bundles no packages. AnythingLLM
gives a skill one entry point with string, number or boolean parameters, which is why it takes a `tool` and an
`input` (a JSON object in a string), and why `tool: "list"` exists: the agent learns Roam's tools and their arguments
from Roam itself.

## Tests

```sh
node --test anythingllm/test          # against a stand-in MCP server, no network
ROAM_TOKEN_FILE=<file> node anythingllm/test/live.js   # against Roam, with a test workspace's token
```

The live test needs a personal access token with `meetings:read`, `chat:history` and `chat:send_message`, from a
workspace that approves personal access. It lists the tools, runs the examples in `plugin.json`, asks for a meeting
that doesn't exist and calls `chat_post` with its approval refused. It posts nothing. Give it another folder to test
a bundle pulled back from the hub: `node anythingllm/test/live.js <folder>`.

## Publishing

The hub has no way to change an item: every upload is a new listing with a new ID, and the old one is deleted from
its page by whoever is signed in as its author. So raise `version` in `plugin.json`, run both tests, and upload once.
Roam's listing is published from the hub account `roam`, and the hub writes that account in as the skill's author
whatever `plugin.json` says. After a new listing is up, change the link at the top of this page.
