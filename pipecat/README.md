# pipecat-roam

[Roam](https://ro.am) is an all-in-one virtual office: chat, video meetings, recordings, and lobbies
in one app. `pipecat-roam` lets a [Pipecat](https://github.com/pipecat-ai/pipecat) voice agent
answer questions from your Roam workspace: what was decided in a meeting, what a teammate said in
chat, or what is on your calendar tomorrow.

`RoamMCPClient` is a Pipecat `MCPClient` for Roam's hosted MCP server, `https://api.ro.am/mcp`.
It connects over Streamable HTTP with a Roam personal access token and offers the LLM Roam's read
tools, so the bot can find meetings, read their Magic Minutes summaries and action items, search
and read chats, and list calendar events. It sees only what the token's owner can see.

`pipecat-roam` is built and maintained by Roam, the company behind the Roam virtual office.

## Installation

```bash
uv add pipecat-roam
```

or `pip install pipecat-roam`. It installs `pipecat-ai[mcp]`.

## Prerequisites

1. In Roam, open **User Settings > Developer** and create a personal access token (it starts with
   `rmp-`). The default tools need these scopes: `meetings:read`, `chat:read`, `chat:history` and
   `calendar:read`.
2. Set it as `ROAM_TOKEN`.
3. Roam workspaces approve AI assistant connections by default, so a new connection waits until a
   Roam admin approves it in the AInbox under AI Assistants. Until then, each tool call returns
   that error to the LLM. See
   [Admin controls](https://developer.ro.am/docs/integrations/mcp#admin-controls).

## Usage

Pass the client's tools to the `LLMContext`. The LLM service registers their handlers, and the
connection to Roam closes when the pipeline is torn down:

```python
import os

from pipecat.pipeline.pipeline import Pipeline
from pipecat.processors.aggregators.llm_context import LLMContext
from pipecat.processors.aggregators.llm_response_universal import LLMContextAggregatorPair
from pipecat.services.openai.llm import OpenAILLMService

from pipecat_roam import RoamMCPClient


async def run_bot(transport, stt, tts):
    roam = RoamMCPClient(token=os.getenv("ROAM_TOKEN"))
    llm = OpenAILLMService(api_key=os.getenv("OPENAI_API_KEY"))

    context = LLMContext(tools=await roam.tools())
    user_aggregator, assistant_aggregator = LLMContextAggregatorPair(context)

    pipeline = Pipeline(
        [
            transport.input(),
            stt,
            user_aggregator,
            llm,  # calls Roam's tools when the user asks about meetings or chats
            tts,
            transport.output(),
            assistant_aggregator,
        ]
    )
    ...
```

### Configuration

| Parameter | Default | Description |
| --- | --- | --- |
| `token` | `ROAM_TOKEN` | A Roam personal access token, or an organization API key (`rmk-...`). |
| `tools` | `DEFAULT_TOOLS` | Names of the Roam tools to offer the LLM. `None` offers every tool, including ones that post messages and create events. |
| `url` | `https://api.ro.am/mcp` | The MCP endpoint. |
| `timeout` | `30.0` | Seconds to wait for each HTTP request. |
| `sse_read_timeout` | `300.0` | Seconds to wait for data on a streamed response. |

Other keyword arguments go to `MCPClient`, such as `tools_output_filters` and `tools_arguments`.

`DEFAULT_TOOLS` is `get_me`, `meeting_search`, `meeting_list`, `meeting_info`, `chat_list`,
`chat_search`, `chat_history` and `calendar_list`. None of them changes anything in Roam.
`meeting_transcript` is left out because a full transcript is too long to answer from in a voice
turn; add it when the bot needs exact quotes:

```python
from pipecat_roam import DEFAULT_TOOLS, RoamMCPClient

roam = RoamMCPClient(tools=[*DEFAULT_TOOLS, "meeting_transcript"])
```

See Roam's [MCP tool reference](https://developer.ro.am/docs/integrations/mcp) for every tool and
the scope each needs.

## Running the example

[`examples/roam-voice-agent.py`](https://github.com/WonderInventions/roam-plugins/blob/main/pipecat/examples/roam-voice-agent.py) is a voice agent that answers
questions about your Roam meetings, chats and calendar. It uses Deepgram, OpenAI and Cartesia.

```bash
git clone https://github.com/WonderInventions/roam-plugins.git
cd roam-plugins/pipecat
cp examples/env.example .env   # then fill in the keys
uv run --group example examples/roam-voice-agent.py
```

Open http://localhost:7860/client in your browser and ask, for example, "What did we decide in
yesterday's pricing meeting?" Run it with `-t daily` to use a Daily room instead.

## Development

```bash
uv sync
uv run pytest            # unit tests, against a fake Roam MCP server on localhost
uv run ruff check . && uv run ruff format --check .
uv build
```

`tests/test_live.py` calls Roam itself, and runs only when `ROAM_TOKEN` is set.

## Compatibility

Tested with Pipecat v1.18.0 on Python 3.12.

## Links

- Source: https://github.com/WonderInventions/roam-plugins/tree/main/pipecat
- Issues: https://github.com/WonderInventions/roam-plugins/issues
- Roam's MCP guide: https://developer.ro.am/docs/integrations/mcp
- Contact: developer@ro.am

## License

Apache-2.0. See [LICENSE](https://github.com/WonderInventions/roam-plugins/blob/main/pipecat/LICENSE).
