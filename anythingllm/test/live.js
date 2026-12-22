// Runs the skill's handler against Roam's real MCP server, before a new version is published:
//   ROAM_TOKEN_FILE=<file holding a Roam personal access token> node anythingllm/test/live.js
// or with the token itself in ROAM_TOKEN. The token is never printed. Use a test workspace's token: the read tools
// print what they return. Nothing is posted: chat_post is called only with its approval refused.
const assert = require("node:assert");
const fs = require("node:fs");
const path = require("node:path");
const dir = process.argv[2] || path.join(__dirname, "..", "roam-virtual-office");
const { runtime } = require(path.resolve(dir, "handler.js"));
const manifest = JSON.parse(fs.readFileSync(path.resolve(dir, "plugin.json"), "utf8"));

const token = (process.env.ROAM_TOKEN_FILE ? fs.readFileSync(process.env.ROAM_TOKEN_FILE, "utf8") : process.env.ROAM_TOKEN || "").trim();
if (!token.startsWith("rmp-")) {
  console.error("Set ROAM_TOKEN_FILE or ROAM_TOKEN to a Roam personal access token (it starts with rmp-).");
  process.exit(2);
}
const scrub = (s) => String(s).split(token).join("<token>");
const skill = (extra = {}) => ({ runtimeArgs: { ROAM_TOKEN: token }, config: manifest, introspect() {}, logger() {}, ...extra });
const call = (args, extra) => runtime.handler.call(skill(extra), args);
const show = (what, out) => console.log(what + " -> " + scrub(out).replace(/\s+/g, " ").slice(0, 160));

(async () => {
  const listed = await call({ tool: "list" });
  const tools = listed.split("\n").filter((line) => /^[a-z_]+ \(scope /.test(line)).map((line) => line.split(" ")[0]);
  show("list", tools.join(", "));
  assert.deepStrictEqual(
    tools.sort(),
    ["chat_history", "chat_post", "chat_search", "meeting_info", "meeting_list", "meeting_search", "meeting_transcript"],
    "Roam should list the skill's seven tools for a token with meetings:read, chat:history and chat:send_message"
  );

  for (const example of manifest.examples) {
    const args = JSON.parse(example.call);
    if (args.tool === "list") continue;
    const out = await call(args);
    show(example.call, out);
    assert.strictEqual(JSON.parse(out).ok, true, "the manifest's example should get Roam's answer: " + example.call);
  }

  const wrong = await call({ tool: "meeting_info", input: '{"id": "not-a-real-meeting"}' });
  show("a made-up meeting", wrong);
  assert.match(wrong, /^Roam: /, "Roam's own error should come back as the skill's answer");

  const refused = await call(
    { tool: "chat_post", input: '{"text": "This must not be posted."}' },
    { requestToolApproval: async () => ({ approved: false, message: "Not approved in this test." }) }
  );
  show("chat_post, approval refused", refused);
  assert.strictEqual(refused, "Not approved in this test.");
  console.log("ok: the handler in " + dir + " works against Roam");
})().catch((error) => {
  console.error(scrub(error.message));
  process.exit(1);
});
