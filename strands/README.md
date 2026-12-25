# Roam with Strands Agents

[Roam](https://ro.am) is a virtual office with meetings, chat, and follow-ups. This guide connects a
[Strands](https://strandsagents.com) agent to Roam's hosted MCP server, `https://api.ro.am/mcp`, so
it can look things up in your meetings, transcripts, chat, recordings, and calendar. Roam, the
company behind the virtual office, maintains it.

There is no package to install and no key to paste. Strands' own `MCPClient` connects to the server,
and you sign in to Roam in your browser.

## Install

You need Python 3.10 or later.

```bash
pip install "strands-agents>=1.71,<2" "mcp>=2,<3"
```

## Connect

Save this as `roam_agent.py`:

```python
import asyncio
import json
import webbrowser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from mcp.client.auth import AuthorizationCodeResult, OAuthClientProvider
from mcp.shared.auth import OAuthClientInformationFull, OAuthClientMetadata, OAuthToken
from strands import Agent
from strands.tools.mcp import MCPClient

ROAM_URL = "https://api.ro.am/mcp"
PORT = 8976  # any free port on this computer
STORE = Path.home() / ".roam-strands.json"


class SavedSignIn:
    """Keeps the sign-in between runs, in a file only you can read."""

    def _read(self, key, model):
        saved = json.loads(STORE.read_text()) if STORE.exists() else {}
        return model.model_validate(saved[key]) if key in saved else None

    def _write(self, key, value):
        saved = json.loads(STORE.read_text()) if STORE.exists() else {}
        saved[key] = value.model_dump(mode="json", exclude_none=True)
        STORE.touch(mode=0o600)
        STORE.write_text(json.dumps(saved))

    async def get_tokens(self):
        return self._read("tokens", OAuthToken)

    async def set_tokens(self, tokens):
        self._write("tokens", tokens)

    async def get_client_info(self):
        return self._read("client", OAuthClientInformationFull)

    async def set_client_info(self, client_info):
        self._write("client", client_info)


class BrowserSignIn:
    """Opens Roam's sign-in page and waits for the browser to come back."""

    async def open(self, url):
        self.answer = asyncio.get_running_loop().create_future()
        self.server = await asyncio.start_server(self._receive, "127.0.0.1", PORT)
        print(f"Sign in to Roam in your browser. If it didn't open, go to:\n{url}")
        await asyncio.to_thread(webbrowser.open, url)

    async def _receive(self, reader, writer):
        target = urlsplit((await reader.readline()).decode().split(" ")[1])
        while (await reader.readline()).strip():
            pass  # skip the headers
        if target.path == "/callback" and not self.answer.done():
            self.answer.set_result({k: v[0] for k, v in parse_qs(target.query).items()})
        writer.write(b"HTTP/1.1 200 OK\r\nConnection: close\r\n\r\nYou can close this tab.")
        await writer.drain()
        writer.close()

    async def wait(self):
        answer = await self.answer
        self.server.close()
        if "code" not in answer:
            raise RuntimeError(f"Roam did not finish the sign-in: {answer.get('error')}")
        return AuthorizationCodeResult(
            code=answer["code"], state=answer.get("state"), iss=answer.get("iss")
        )


sign_in = BrowserSignIn()
roam = MCPClient(
    url=ROAM_URL,
    auth_provider=OAuthClientProvider(
        server_url=ROAM_URL,
        client_metadata=OAuthClientMetadata(
            client_name="Strands agent",
            redirect_uris=[f"http://127.0.0.1:{PORT}/callback"],
            token_endpoint_auth_method="none",
        ),
        storage=SavedSignIn(),
        redirect_handler=sign_in.open,
        callback_handler=sign_in.wait,
    ),
    startup_timeout=300,  # seconds to finish signing in; the default is 30
    tool_filters={"allowed": ["meeting_search", "meeting_transcript", "chat_search"]},
)

if __name__ == "__main__":
    agent = Agent(tools=[roam])  # connects to Roam, and disconnects when the program ends
    agent("What did we decide about pricing in last week's meeting?")
```

Run it:

```bash
python roam_agent.py
```

The first run opens your browser. Sign in to Roam and allow the connection. The agent then sees only
what you can see in Roam. The sign-in asks for every permission that Roam's server offers, including
ones that write, so choose **Read Only** on Roam's permission screen if the agent should only look
things up.

`Agent` uses a model on Amazon Bedrock unless you
[choose another one](https://strandsagents.com/docs/user-guide/sdk/model-providers/).

## Admin approval

By default a Roam admin approves a new connection before its tools return data. Until then the tools
are listed, but each call returns an error saying that approval is needed. You don't need to
reconnect afterwards. See
[Admin Controls](https://developer.ro.am/docs/integrations/mcp#admin-controls).

## Choose the tools

The example gives the agent three tools that only read. Add names to `tool_filters` to give it more,
or remove `tool_filters` to give it everything you allowed when you signed in.
[Roam's MCP guide](https://developer.ro.am/docs/integrations/mcp) lists the tools and the permission
each one needs. Some of them write as you: a chat message that the agent posts is sent right away.

## The saved sign-in

`~/.roam-strands.json` holds tokens that can read your Roam data, so keep it private and out of
version control. Delete it to sign in again from the start. If the saved token expires between runs,
the browser opens again.

The file is for one person on one computer. If your agent serves several people, give each of them
their own `MCPClient` and their own storage.
