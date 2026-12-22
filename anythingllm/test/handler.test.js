// Runs the skill's handler against a stand-in for Roam's MCP server: node --test anythingllm/test
const assert = require("node:assert");
const http = require("node:http");
const { test } = require("node:test");
const { runtime } = require("../roam-virtual-office/handler.js");

const TOKEN = "rmp-test";
const TOOLS = [
  {
    name: "meeting_search",
    description: "Find meetings by topic.",
    inputSchema: { type: "object", properties: { query: { type: "string", description: "What to look for." } }, required: ["query"] },
  },
  { name: "chat_post", description: "Post a message.", inputSchema: { type: "object", properties: { text: { type: "string" } } } },
  { name: "calendar_list", description: "Not one of the skill's tools.", inputSchema: { type: "object" } },
];

// stream says whether answers come as text/event-stream, as Roam's may, or as plain JSON.
function server({ stream }) {
  const seen = [];
  const s = http.createServer((req, res) => {
    let body = "";
    req.on("data", (chunk) => (body += chunk));
    req.on("end", () => {
      seen.push({ method: req.method, headers: req.headers, body });
      if (req.headers.authorization !== "Bearer " + TOKEN) return res.writeHead(401).end();
      if (req.method === "DELETE") return res.writeHead(204).end();
      const message = JSON.parse(body);
      if (message.id === undefined) return res.writeHead(202).end();
      let result;
      if (message.method === "initialize") result = { protocolVersion: "2025-06-18", capabilities: {}, serverInfo: { name: "roam" } };
      if (message.method === "tools/list") result = { tools: TOOLS };
      if (message.method === "tools/call") {
        const { name, arguments: args } = message.params;
        result =
          name === "meeting_search" && args.query === "refuse"
            ? { isError: true, content: [{ type: "text", text: "A Roam admin must approve this connection." }] }
            : { content: [{ type: "text", text: JSON.stringify({ called: name, with: args }) }] };
      }
      const reply = JSON.stringify({ jsonrpc: "2.0", id: message.id, result });
      const headers = { "Mcp-Session-Id": "session-1" };
      if (stream) {
        res.writeHead(200, { ...headers, "Content-Type": "text/event-stream" });
        return res.end(": hello\n\nevent: message\ndata: " + reply + "\n\n");
      }
      res.writeHead(200, { ...headers, "Content-Type": "application/json" });
      res.end(reply);
    });
  });
  return new Promise((resolve) => s.listen(0, "127.0.0.1", () => resolve({ s, seen, url: "http://127.0.0.1:" + s.address().port })));
}

// The handler only ever calls Roam's address, so the test answers for it.
async function withServer(options, run) {
  const { s, seen, url } = await server(options);
  const real = global.fetch;
  global.fetch = (address, init) => {
    assert.strictEqual(address, "https://api.ro.am/mcp");
    return real(url, init);
  };
  try {
    await run(seen);
  } finally {
    global.fetch = real;
    await new Promise((resolve) => s.close(resolve));
  }
}

function skill(extra = {}) {
  const said = [];
  return { said, runtimeArgs: { ROAM_TOKEN: TOKEN }, introspect: (t) => said.push(t), logger: () => {}, ...extra };
}

for (const stream of [false, true]) {
  const how = stream ? "event stream" : "JSON";

  test("lists only the skill's tools, " + how, async () => {
    await withServer({ stream }, async (seen) => {
      const out = await runtime.handler.call(skill(), { tool: "list" });
      assert.match(out, /meeting_search \(scope meetings:read\): Find meetings by topic\./);
      assert.match(out, /- query \(string, required\): What to look for\./);
      assert.match(out, /chat_post .*Changes Roam/);
      assert.doesNotMatch(out, /calendar_list/);
      assert.deepStrictEqual(
        seen.map((r) => r.method + " " + (r.body ? JSON.parse(r.body).method : "")),
        ["POST initialize", "POST notifications/initialized", "POST tools/list", "DELETE "]
      );
      assert.strictEqual(seen[2].headers["mcp-session-id"], "session-1");
      assert.strictEqual(seen[2].headers["mcp-protocol-version"], "2025-06-18");
    });
  });

  test("calls a tool with its arguments, " + how, async () => {
    await withServer({ stream }, async () => {
      const out = await runtime.handler.call(skill(), { tool: "meeting_search", input: '{"query": "pricing"}' });
      assert.deepStrictEqual(JSON.parse(out), { called: "meeting_search", with: { query: "pricing" } });
    });
  });
}

test("says what Roam's error says", async () => {
  await withServer({ stream: false }, async () => {
    const out = await runtime.handler.call(skill(), { tool: "meeting_search", input: '{"query": "refuse"}' });
    assert.strictEqual(out, "Roam: A Roam admin must approve this connection.");
  });
});

test("asks before posting, and posts nothing when refused", async () => {
  await withServer({ stream: false }, async (seen) => {
    const asked = [];
    const refuse = skill({ requestToolApproval: async (ask) => (asked.push(ask), { approved: false, message: "Not approved." }) });
    assert.strictEqual(await runtime.handler.call(refuse, { tool: "chat_post", input: '{"text": "hi"}' }), "Not approved.");
    assert.deepStrictEqual(asked, [{ payload: { text: "hi" }, description: "Post a message in Roam" }]);
    assert.strictEqual(seen.length, 0);
    const allow = skill({ requestToolApproval: async () => ({ approved: true, message: "" }) });
    const out = await runtime.handler.call(allow, { tool: "chat_post", input: '{"text": "hi"}' });
    assert.deepStrictEqual(JSON.parse(out), { called: "chat_post", with: { text: "hi" } });
  });
});

test("refuses without reaching Roam: no token, an unknown tool, input that isn't an object", async () => {
  await withServer({ stream: false }, async (seen) => {
    assert.match(await runtime.handler.call(skill({ runtimeArgs: {} }), { tool: "list" }), /Add a Roam personal access token/);
    assert.match(await runtime.handler.call(skill(), { tool: "calendar_list" }), /no Roam tool named "calendar_list"/);
    assert.match(await runtime.handler.call(skill(), { tool: "meeting_search", input: "pricing" }), /must be a JSON object/);
    assert.strictEqual(seen.length, 0);
  });
});

test("a token Roam rejects is named, and never echoed", async () => {
  await withServer({ stream: false }, async () => {
    const out = await runtime.handler.call(skill({ runtimeArgs: { ROAM_TOKEN: "rmp-wrong" } }), { tool: "list" });
    assert.match(out, /Roam rejected the access token/);
    assert.doesNotMatch(out, /rmp-wrong/);
  });
});
