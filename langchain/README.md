# langchain-roamhq

LangChain tools for [Roam](https://ro.am), the virtual office. The package loads the tools from
Roam's hosted MCP server (`https://api.ro.am/mcp`) through
[`langchain-mcp-adapters`](https://github.com/langchain-ai/langchain-mcp-adapters), so an agent can
search meetings and chat conversations, read Magic Minutes summaries and transcripts, post a
message, create a calendar event, or create and update a meeting link.

## Install

```bash
pip install langchain-roamhq
```

## Credentials

The package sends a Roam token as `Authorization: Bearer <token>`:

- A **personal access token** (`rmp-...`) acts as you. In Roam, open **User Settings > Developer**,
  click **Create Personal Access Token**, and choose the scopes the tools you use need.
- An **organization API key** (`rmk-...`) acts as the organization's bot.

```bash
export ROAM_TOKEN="rmp-..."
```

If your workspace requires admin approval for AI assistant connections and a tool call returns an
error saying a Roam admin needs to approve the connection, ask an admin to approve it in the AInbox
under **AI Assistants**, or in **Administration > Developer**.

## Usage

```python
from langchain.agents import create_agent
from langchain_roamhq import RoamToolkit

toolkit = RoamToolkit()  # reads ROAM_TOKEN; or RoamToolkit(token="rmp-...")
tools = await toolkit.aget_tools()

agent = create_agent(model, tools=tools)  # model: any chat model that calls tools
result = await agent.ainvoke(
    {"messages": [{"role": "user", "content": "What did we decide about pricing last week?"}]}
)
```

The tools are async, so run the agent with `ainvoke` or `astream`. Outside an event loop,
`toolkit.get_tools()` loads them synchronously.

To give the agent only some of Roam's tools, such as read-only ones:

```python
toolkit = RoamToolkit(tool_names=["meeting_search", "meeting_transcript", "chat_search"])
```

Each tool call opens its own connection to Roam. To share one connection across many calls, load
the tools through a session:

```python
from langchain_roamhq import load_roam_tools, roam_session

async with roam_session() as session:
    tools = await load_roam_tools(session=session)
    ...  # the tools stop working when the session closes
```

[Roam's MCP guide](https://developer.ro.am/docs/integrations/mcp) lists every tool and the scope
it needs. Some tools write as the token's owner: they post, update and delete chat messages,
create calendar events, and create and update meeting links.

## Development

```bash
uv sync
uv run pytest            # unit tests; the live tests skip without ROAM_TOKEN
uv run ruff check . && uv run ruff format --check .
uv build
```

## License

Apache-2.0
