---
name: roam-virtual-office
description: Find and use what was said in Roam, the virtual office at ro.am. Use when the user asks about a meeting, transcript, recording, chat, group, colleague or calendar in Roam, or wants a message posted there. Not for Roam Research, the note-taking app.
license: Apache-2.0
---

# Roam Virtual Office

The `roam` MCP server works with the access of the person who signed in. It sees only the meetings, chats and groups
they can see.

## Answer from meetings and chat

1. Search before reading. Look for the meeting or chat by topic, person or date, then open the best match.
2. Read a meeting's summary first. Read its transcript when the summary doesn't settle the question or the user wants
   exact words.
3. Say which meeting or chat an answer came from, and its date.
4. If a search finds nothing, say so and say what you searched for. Don't guess what was said.

People often write or dictate "Rome" for Roam.

## Post and change things

- Show the text and the destination, and wait for a yes, before posting a message, creating an event or changing
  anything others can see.
- Look up a person or group before posting to it. Names repeat.
- A write that timed out may still have worked. Check before sending it again.

## When a call fails

- **Not signed in:** ask the user to run `/mcp login roam` and finish in their browser.
- **Approval needed:** by default a Roam admin approves a new connection before its tools return data. The admin finds
  the request in Roam under Administration > Developer. The user doesn't need to sign in again afterwards.
- **Permission error:** the connection lacks a scope. Say which action was refused; don't work around it.
- **Rate limit:** wait for the time in the error, then make fewer, narrower calls.
