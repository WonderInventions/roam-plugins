import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

export default function (pi: ExtensionAPI) {
	pi.registerMcpServer("roam", {
		url: "https://api.ro.am/mcp",
		description:
			"Roam, a virtual office: search and read the user's meetings, transcripts and chat, look up people and groups, post messages, and work with their calendar and events.",
	});
}
