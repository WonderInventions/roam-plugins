// Roam Virtual Office for AnythingLLM.
//
// Calls Roam's hosted MCP server (https://api.ro.am/mcp) with a Roam personal access token. Each call opens one
// connection, calls one tool and closes it, so the skill keeps nothing between calls. It needs no npm packages:
// only fetch, which AnythingLLM's Node has built in.

const SERVER_URL = "https://api.ro.am/mcp";
const CLIENT = { name: "roam-anythingllm-skill", version: "1.0.0" };
const PROTOCOL_VERSION = "2025-06-18";
const TIMEOUT_MS = 60000;
const MAX_RESULT_CHARS = 40000;
const MAX_ERROR_CHARS = 500;
const MAX_LIST_PAGES = 10;

// The Roam tools this skill calls, and the token scope each needs.
const TOOLS = {
  meeting_search: "meetings:read",
  meeting_list: "meetings:read",
  meeting_info: "meetings:read",
  meeting_transcript: "meetings:read",
  chat_search: "chat:history",
  chat_history: "chat:history",
  chat_post: "chat:send_message",
};
// The tools that change something in Roam. AnythingLLM asks the user before each of these runs.
const WRITES = ["chat_post"];

const HTTP_ERRORS = {
  401: "Roam rejected the access token. Check that it is a current Roam personal access token.",
  403:
    "Roam refused the request. The token may lack the scope this tool needs, or your Roam admins may not allow " +
    "AI assistant connections.",
  429: "Roam's rate limit was reached. Try again in a minute.",
};

// An error whose message is safe to show in the chat: it never carries the token.
class RoamError extends Error {}

function truncate(text) {
  const flat = String(text || "")
    .split(/\s+/)
    .join(" ")
    .trim();
  return flat.length <= MAX_ERROR_CHARS ? flat : flat.slice(0, MAX_ERROR_CHARS) + "...";
}

function httpError(status) {
  if (HTTP_ERRORS[status]) return new RoamError(HTTP_ERRORS[status]);
  if (status >= 500) return new RoamError("Roam's MCP server is unavailable (HTTP " + status + "). Try again later.");
  return new RoamError("Roam's MCP server answered HTTP " + status + ".");
}

// The JSON-RPC answer to request `id` in a text/event-stream body.
function fromEventStream(body, id) {
  for (const event of body.split(/\r?\n\r?\n/)) {
    const data = event
      .split(/\r?\n/)
      .filter((line) => line.startsWith("data:"))
      .map((line) => line.slice(5).replace(/^ /, ""))
      .join("\n");
    if (!data) continue;
    try {
      const message = JSON.parse(data);
      if (message && message.id === id) return message;
    } catch (_) {
      // Not JSON: a comment or a keep-alive.
    }
  }
  return null;
}

async function send(token, state, message, signal) {
  const headers = {
    Authorization: "Bearer " + token,
    "Content-Type": "application/json",
    Accept: "application/json, text/event-stream",
  };
  if (state.session) headers["Mcp-Session-Id"] = state.session;
  if (state.protocol) headers["MCP-Protocol-Version"] = state.protocol;
  let response;
  let body;
  try {
    // A redirect is refused so that the token is only ever sent to Roam.
    response = await fetch(SERVER_URL, {
      method: "POST",
      headers,
      body: JSON.stringify(message),
      signal,
      redirect: "error",
    });
    body = await response.text();
  } catch (_) {
    if (signal.aborted) throw new RoamError("Roam did not answer within " + TIMEOUT_MS / 1000 + " seconds.");
    throw new RoamError("Could not reach Roam's MCP server. Check the network connection.");
  }
  if (!response.ok) throw httpError(response.status);
  const session = response.headers.get("mcp-session-id");
  if (session) state.session = session;
  if (message.id === undefined) return null;
  let reply = null;
  if ((response.headers.get("content-type") || "").includes("text/event-stream")) {
    reply = fromEventStream(body, message.id);
  } else {
    try {
      reply = JSON.parse(body);
    } catch (_) {
      reply = null;
    }
  }
  if (!reply || typeof reply !== "object") throw new RoamError("Roam's MCP server sent no answer.");
  if (reply.error) throw new RoamError("Roam returned an error: " + truncate(reply.error.message));
  return reply.result || {};
}

async function connect(token, signal) {
  const state = { session: null, protocol: null, next: 1 };
  const result = await send(
    token,
    state,
    {
      jsonrpc: "2.0",
      id: state.next++,
      method: "initialize",
      params: { protocolVersion: PROTOCOL_VERSION, capabilities: {}, clientInfo: CLIENT },
    },
    signal
  );
  state.protocol = result.protocolVersion || PROTOCOL_VERSION;
  await send(token, state, { jsonrpc: "2.0", method: "notifications/initialized" }, signal);
  return state;
}

function request(token, state, method, params, signal) {
  return send(token, state, { jsonrpc: "2.0", id: state.next++, method, params }, signal);
}

// Ends the connection's session, if Roam gave it one. Nothing waits on the answer.
async function close(token, state) {
  if (!state || !state.session) return;
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), 5000);
  try {
    await fetch(SERVER_URL, {
      method: "DELETE",
      headers: { Authorization: "Bearer " + token, "Mcp-Session-Id": state.session },
      signal: controller.signal,
      redirect: "error",
    });
  } catch (_) {
    // The session expires on its own.
  } finally {
    clearTimeout(timer);
  }
}

async function listTools(token, state, signal) {
  const tools = [];
  let cursor;
  for (let page = 0; page < MAX_LIST_PAGES; page++) {
    const result = await request(token, state, "tools/list", cursor ? { cursor } : {}, signal);
    for (const tool of result.tools || []) {
      if (TOOLS[tool.name]) tools.push(tool);
    }
    cursor = result.nextCursor;
    if (!cursor) break;
  }
  return tools;
}

function describe(tools) {
  if (!tools.length) {
    return "Roam listed none of this skill's tools for this token. Check the token's scopes in Roam.";
  }
  const lines = ["Roam's tools. Call one by its name, with `input` as a JSON object of its arguments.", ""];
  for (const tool of tools) {
    const schema = tool.inputSchema || {};
    const required = schema.required || [];
    const changes = WRITES.includes(tool.name) ? " Changes Roam, so the user is asked first." : "";
    lines.push(tool.name + " (scope " + TOOLS[tool.name] + "): " + truncate(tool.description) + changes);
    for (const [name, property] of Object.entries(schema.properties || {})) {
      const type = Array.isArray(property.type) ? property.type.join(" or ") : property.type || "value";
      const need = required.includes(name) ? ", required" : "";
      const about = property.description ? ": " + truncate(property.description) : "";
      lines.push("  - " + name + " (" + type + need + ")" + about);
    }
    lines.push("");
  }
  return lines.join("\n").trim();
}

function parseInput(input) {
  if (input === undefined || input === null || input === "") return {};
  let value = input;
  if (typeof value === "string") {
    try {
      value = JSON.parse(value);
    } catch (_) {
      value = undefined;
    }
  }
  if (!value || typeof value !== "object" || Array.isArray(value)) {
    throw new RoamError('`input` must be a JSON object of the tool\'s arguments, like {"query": "pricing"}.');
  }
  return value;
}

function resultText(result) {
  const text = (result.content || [])
    .filter((block) => block && block.type === "text" && typeof block.text === "string")
    .map((block) => block.text)
    .join("\n");
  if (result.isError) throw new RoamError("Roam: " + (truncate(text) || "the tool call failed."));
  let out = text;
  if (!out && result.structuredContent !== undefined) out = JSON.stringify(result.structuredContent);
  if (!out) return "Roam returned nothing.";
  if (out.length <= MAX_RESULT_CHARS) return out;
  return (
    out.slice(0, MAX_RESULT_CHARS) +
    "\n\n(Cut at " + MAX_RESULT_CHARS + " characters. Narrow the request, or use a smaller limit, for the rest.)"
  );
}

module.exports.runtime = {
  handler: async function ({ tool, input }) {
    const say = (text) => {
      if (typeof this.introspect === "function") this.introspect(text);
    };
    const token = String((this.runtimeArgs && this.runtimeArgs.ROAM_TOKEN) || "").trim();
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
    let state = null;
    try {
      if (!token || /\s/.test(token)) {
        throw new RoamError("Add a Roam personal access token in this skill's settings, under Agent Skills.");
      }
      const name = String(tool || "list").trim();
      if (name !== "list" && !TOOLS[name]) {
        throw new RoamError(
          'This skill has no Roam tool named "' + name + '". Call it with tool "list" to see the tools: ' +
            Object.keys(TOOLS).join(", ") + "."
        );
      }
      if (name === "list") {
        say("Asking Roam which tools this token can use");
        state = await connect(token, controller.signal);
        return describe(await listTools(token, state, controller.signal));
      }
      const args = parseInput(input);
      if (WRITES.includes(name) && typeof this.requestToolApproval === "function") {
        const approval = await this.requestToolApproval({ payload: args, description: "Post a message in Roam" });
        if (!approval || !approval.approved) {
          return (approval && approval.message) || "Nothing was posted to Roam: the message was not approved.";
        }
      }
      say("Calling Roam: " + name);
      state = await connect(token, controller.signal);
      const result = await request(token, state, "tools/call", { name, arguments: args }, controller.signal);
      return resultText(result);
    } catch (error) {
      const message = error instanceof RoamError ? error.message : "The call to Roam failed.";
      if (typeof this.logger === "function") this.logger("Roam Virtual Office: " + message);
      return message;
    } finally {
      clearTimeout(timer);
      await close(token, state);
    }
  },
};
