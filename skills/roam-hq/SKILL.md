---
name: roam-hq
description: >
  Integrate with Roam HQ, an all-in-one virtual office with Slack-like chat,
  Zoom-like video meetings, Loom-like recordings, and Calendly-like lobbies.
  Send messages, retrieve meeting transcripts, manage users and groups,
  subscribe to real-time webhook events, and build chatbots. Use when the user
  wants to integrate with Roam, build a Roam bot, send notifications to Roam,
  process meeting recordings or transcripts, or provision users via SCIM.
license: Apache-2.0
compatibility: Requires network access to https://api.ro.am
metadata:
  author: roam-hq
  version: "1.1"
---

# Roam HQ Integration

**Prefer API v1** (`https://api.ro.am/v1`) for all new work. Do not use `/v0` or
legacy HQ operation names (`groups.list`, `chat.sendMessage`, colon webhook
events) unless migrating an existing integration.

Full docs: https://developer.ro.am — OpenAPI specs in [references/](references/).

## Authentication

All APIs use Bearer token authentication.

| Credential | Where to create | Acts as |
|------------|-----------------|---------|
| **API Key** | Roam Administration → Developer | Organization bot |
| **OAuth** | Roam Administration → Developer | Organization or Personal (chosen at consent) |
| **Personal Access Token (PAT)** | User Settings → Developer | That user (Personal only) |

```
Authorization: Bearer YOUR_TOKEN
```

Optional pin: `Roam-Version: 2026-11-12` (current default for new integrations).
See [API Versioning](https://developer.ro.am/docs/guides/api-versioning).

Access models: [Organization vs Personal](https://developer.ro.am/docs/guides/access-models).
OAuth flow: [OAuth & Authentication](https://developer.ro.am/docs/guides/oauth).
Scopes: [Scopes catalog](https://developer.ro.am/docs/guides/scopes).

## MCP Server

Remote MCP at `https://api.ro.am/mcp` (Streamable HTTP).

**Auth:** OAuth (Claude / ChatGPT / Grok connectors), PAT, or org API Key.
A Grok Bot **inside Roam chat** uses `@roamhq/grokbot` (webhooks to a Grok routine URL), not MCP:
https://developer.ro.am/docs/integrations/grok

| Category | Tools |
|----------|-------|
| Meetings | `meeting_search`, `meeting_list`, `meeting_info`, `meeting_transcript` |
| Chat | `chat_search`, `chat_list`, `chat_history`, `chat_post` |
| Groups | `group_list`, `group_info`, `group_join` |
| People | `user_list`, `user_info`, `user_status_bubble_get`, `user_status_bubble_set`, `user_status_bubble_clear` |
| Calendar | `calendar_list` |

**Prompts:** `morning_brief`, `weekly_digest`, `project_status`, `action_item_radar`, `decision_log`

```json
{
  "mcpServers": {
    "roam": {
      "type": "streamable-http",
      "url": "https://api.ro.am/mcp",
      "headers": {
        "Authorization": "Bearer YOUR_TOKEN"
      }
    }
  }
}
```

See [MCP guide](https://developer.ro.am/docs/integrations/mcp).

## API surfaces (v1 first)

### Roam API v1 (stable — use this)

Base URL: `https://api.ro.am/v1`  
OpenAPI: [references/chat-v1.json](references/chat-v1.json)

Successful JSON bodies include `"ok": true`. Errors return `"ok": false` with a
machine-readable `error` code. IDs are plain UUIDs (no `U-` / `G-` prefixes).

**Chat & messaging:** `chat.list`, `chat.post` (text, Block Kit, polls, `sendAt`),
`chat.postEphemeral`, `chat.scheduled.list`, `chat.scheduled.cancel`,
`chat.startStream` / `appendStream` / `stopStream`, `chat.update`, `chat.delete`,
`chat.history`, `chat.search`, `chat.typing`, `chat.link.resolve`, `chat.link.create`, `chat.unfurl`,
`reaction.add` / `remove` / `list`, `asset.create`, `item.upload`, `story.post`

**Groups:** `group.list`, `group.info`, `group.create`, `group.rename`,
`group.archive`, `group.members`, `group.add`, `group.join`, `group.remove`

**Guest Badges:** `guest.badge.create`, `guest.badge.list`, `guest.badge.update`,
`guest.badge.revoke` (not On-Air guests; `group.add` does not mint a badge)

**Users:** `user.list`, `user.info`, `user.status.set` / `clear`,
`user.activity.set` / `clear` / `list`, `userauditlog.list`, `messageevent.export`

**Meetings:** `conversation.list`, `meeting.list`, `meeting.info`,
`meeting.participants`, `meeting.transcript`, `meeting.search`, `meeting.prompt`,
`meeting.shareLink`, `meeting.link.create` / `info` / `update`

**Calendar & lobbies:** `calendar.list`, `calendar.event.create`, `lobby.list`,
`lobby.booking.list`

**Magicasts / app:** `magicast.list`, `magicast.info`, `magicast.shareLink`, `token.info`, `token.revoke`

**Folders:** `folder.list`, `folder.info`, `folder.contents`, `folder.members`, `folder.create`, `folder.rename`, `folder.delete`, `folder.addContents`, `folder.removeContents`, `folder.addMembers`, `folder.removeMembers`

**Ticker:** `ticker.list`, `ticker.post`, `ticker.delete` (organization access only)

**Legacy aliases (prefer modern names):** `chat.sendMessage` → `chat.post`,
`groups.list` → `group.list`, `recording.list` → `meeting.list` / `meeting.info`

### Webhooks v1 (stable — use this)

Base URL: `https://api.ro.am/v1`  
OpenAPI: [references/webhooks-v1.json](references/webhooks-v1.json)

Subscribe with **dot** event names. Deliveries use the common envelope
(`type`, `eventId`, `timestamp`, `apiVersion`, `data`) from version
`2026-07-07` onward. Route on `type`, read payload from `data`, de-dupe on
`eventId`.

| Event | Trigger |
|-------|---------|
| `chat.message` | Message create/edit/delete. Filter: `{"chatType":"dm"}`, `{"chatType":"group"}`, `{"mention":true}` |
| `chat.reaction` | Reaction added/removed. Filter: `{"names":["wave"]}` |
| `chat.link.shared` | Link shared (unfurl apps) |
| `meeting.started` / `meeting.ended` | Meeting lifecycle. `meeting.ended` filter: `{"hasVideo":true}` |
| `magicast.created` | Magicast/recording asset ready |
| `lobby.booked` | Lobby booking created (no `lobbyId` filter on v1) |
| `user.status.update` | User checked in/out, or Will Return / Out of Roam changed |
| `token.revoked` / `app.uninstalled` | App lifecycle |
| `onair.event.*` / `onair.guest.*` | On-Air events. Filter: `{"eventId":"…"}`; RSVP also `status` |

Subscription: `webhook.list`, `webhook.subscribe`, `webhook.unsubscribe`,
`webhook.deliveries`. Subscribing does not probe the destination URL — the
subscription is live immediately.

Signed with [Standard Webhooks](https://github.com/standard-webhooks/standard-webhooks)
(`whsec_…` secret on every client). Respond within 3 seconds; transient
failures retry near-immediately, then +1 minute, then +5 minutes (~6 minutes
end to end). See [Webhooks](https://developer.ro.am/docs/webhooks/webhooks).

### On-Air API

Base URL: `https://api.ro.am/v1` — [references/onair.json](references/onair.json)

Events, guests, RSVPs, attendance (`onair.event.*`, `onair.guest.*`,
`onair.attendance.list`).

### SCIM 2.0

Base URL: `https://api.ro.am/scim/v2` — [references/scim.json](references/scim.json)

Standard SCIM for Okta / Azure AD user and group provisioning.

### Legacy (existing callers only)

Do **not** start new integrations here. See
[Previous Versions](https://developer.ro.am/docs/previous-versions) and
[Migration Guide](https://developer.ro.am/docs/guides/migration-v0-to-v1).

- `/v0` Chat & Webhooks (colon events like `transcript:saved`) —
  [references/chat.json](references/chat.json), [references/webhooks.json](references/webhooks.json)
- Legacy v1 aliases (`chat.sendMessage`, `groups.list`, `recording.list`) are in
  [references/chat-v1.json](references/chat-v1.json), labeled **(Legacy)** next to
  their modern replacements

## Common workflows (v1)

### Build a chatbot

1. Create an OAuth app or API key with `chat:read` + `chat:send_message` (alias `chat:write`)
2. Subscribe to `chat.message`. Optional `filter`: `{"chatType":"dm"}` (DMs only), `{"chatType":"group"}`, `{"mention":true}` (@-only). Organization apps must be **members** of each group (`group.join` self-joins a public group). Personal tokens hear chats the owner is in.
3. On message: optional `reaction.add`, then `chat.typing`, then `chat.post`
4. Private replies: `chat.postEphemeral`

### Post-meeting automation

1. Subscribe to `meeting.ended` (and optionally `magicast.created`)
2. Call `meeting.info` / `meeting.transcript` for summary, action items, cues
3. For Magicasts, call `magicast.info` for cues, chapters, and a signed `videoUrl`; use `magicast.shareLink` only when you need a human player URL (`https://ro.am/share/{key}` — there is no `/magicast/{id}` URL). `meeting.shareLink` requires `meetings:read.shareLink`; `magicast.shareLink` requires `magicast:read.shareLink`.
4. Post results with `chat.post`

### Send notifications (CI/CD, monitoring)

1. `group.list` to resolve destination
2. `chat.post` with markdown or [Block Kit](https://developer.ro.am/docs/guides/block-kit)

### Will Return / Out of Roam (HR absences)

1. On leave approved: `user.status.set` with `userId` (UUID or email) and
   `willReturn.returnTime` (RFC3339, future, max 2 years). `outOfRoam`
   defaults to `true` (persistent Out of Roam). Pass `outOfRoam: false` for
   same-day Will Return Today (`returnTime` < 10 hours). Optional `reason`
   (≤128 code points).
2. Re-`.set` to extend or replace. Last writer wins with the desktop client.
   Does **not** check the user out or enable DND. There is no `status:
   "out_of_office"` enum — sending `status` is `400`.
3. On leave cancelled / early return: `user.status.clear` (idempotent 204).

Read back with `user.info?expand=status` (`user:read.status`). Not
`user.activity.*` — that is a 10–60 minute glow. Scope: `user:write.status`.
PATs skip the write-scope check but may only target the token owner. See
[Will Return / Out of Roam](https://developer.ro.am/docs/guides/user-status).

### External activity (on-call / in-meeting badge)

1. On session start: `user.activity.set` with `userId` (UUID or email),
   `externalId`, `display.emoji` (a single emoji, not a text blurb) +
   `title`, optional `color` (glow) and `dnd: true` (locks the user's office)
2. Heartbeat long sessions by re-posting the same `externalId` (refreshes TTL,
   default 10 min, max 60)
3. On session end: `user.activity.clear` (idempotent 204)

Scopes: `user:write.activity` / `user:read.activity`. PATs skip the scope check
but may only target the token owner. See
[External activity](https://developer.ro.am/docs/guides/user-activity).

### Guest Badges (client email hosted by a member)

1. `guest.badge.create` with the guest `email` and a `hostUserId` (UUID or
   member email). Personal tokens omit `hostUserId` (defaults to the owner).
2. Optionally `group.add` the same email if they should also join a channel —
   that does **not** mint the badge.
3. `guest.badge.list` to inventory issued badges (`guest:read`; included in
   `pat:guests:write`). Filter with `email` / `hostUserId`.
4. `guest.badge.update` to flip `visitPermission` (create is idempotent and
   does not change it). Missing grant is HTTP 404.
5. `guest.badge.revoke` to offboard (`{revoked: true|false}`).

Scope: `guest:write` for create / update / revoke; `guest:read` for list
(PAT group `pat:guests:write` includes both). Not an On-Air event guest.
See [Guest Badges](https://developer.ro.am/docs/guides/guest-badges).

### User provisioning

Configure IdP SCIM against `https://api.ro.am/scim/v2`.

### Lobby booking (AI agents, no Roam account)

Public unauthenticated API: `GET /v1/public/lobby/availability`,
`POST /v1/public/lobby/book`. See
[Lobby Booking for AI Agents](https://developer.ro.am/docs/integrations/lobby-agents).

## Tips

- **Block Kit:** subset of Slack's — `header`, `section`, `context`, `divider`,
  `actions`. Roam adds `color` (`good` / `warning` / `danger` / hex).
- **threadKey:** max 64 chars on `chat.post` to group related messages.
- **Mentions:** `<@USER_ID>` for users and bots, `<!subteam^GROUP_ID>` for groups/channels, `<!channel>` to notify everyone in the chat.
- **Rate limits:** burst 10, sustained 1 rps; PATs also 1000/day. Every response sends `X-RateLimit-{Limit,Remaining,Reset}` (burst) plus IETF `RateLimit` / `RateLimit-Policy`. PATs add a `"day"` policy on the IETF headers. Honor `Retry-After` on 429.
- **Pagination:** opaque `cursor` / `nextCursor` + `limit` on most lists.
## Reference

- Docs site: https://developer.ro.am
- LLM index: https://developer.ro.am/llms.txt
- Specs: [chat-v1.json](references/chat-v1.json), [webhooks-v1.json](references/webhooks-v1.json),
  [onair.json](references/onair.json), [scim.json](references/scim.json)
- [Quick start](https://developer.ro.am/docs/intro) · [Block Kit](https://developer.ro.am/docs/guides/block-kit)
