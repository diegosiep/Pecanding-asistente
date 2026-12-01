# csv-data-analyst

A conversational data analyst built with the [Mistral Agents SDK](https://docs.mistral.ai/studio/agents/getting-started/quickstart)
(`mistralai-agents`, `from mistralai import agents`).

You give it a link to a CSV file in your Google Drive and ask questions in plain language. It fetches the
file through your `google_drive_mcp` Studio connector, then answers with real numbers computed by a fixed
set of tools — **no arbitrary code execution** (no sandbox, no `run_typescript`; the model can only call the
four data tools below, each with `model_access="direct"`):

| Tool | What it does |
| --- | --- |
| `load_csv` | Loads the CSV text (downloaded via the Drive connector) into the session's working dataset |
| `describe_columns` | Schema of the dataset: types, nulls, unique counts, min/max/mean, top values |
| `filter_rows` | Keeps rows matching a condition on one column (`==`, `!=`, `>`, `>=`, `<`, `<=`, `contains`, `isin`, ...) |
| `group_by_aggregate` | Groups by columns and computes `sum`/`mean`/`median`/`min`/`max`/`count`/`nunique` |

Sessions are durable when the agent is deployed (Mistral-managed), so you can keep asking follow-ups in the
same conversation: the session remembers the loaded file and everything discussed.

## Layout

- `main.py` — the agent (`agent`) and its four tools.
- `Dockerfile` — worker image built by `agents deploy` (managed deployment).
- `tests/test_agent.py` — tool tests plus a model-free scripted run.
- `.env.example` — `MISTRAL_API_KEY` (local runs / deploy), `AGENT_MODEL`, `AGENT_NAME`.

## Use inside Hermes Agent (local, free, Liquid LFM)

The same four fixed tools are also exposed as an MCP server (`csv_tools_mcp.py`, FastMCP), so
[Hermes Agent](https://hermes-agent.nousresearch.com) — or any MCP host — can run the data analyst
with a local Liquid model. The dataset lives in the MCP server process, so it persists across turns
of one Hermes session; after a Hermes restart, share the link again and the model reloads it.

1. **Ollama + LFM** (macOS: `brew install ollama`, else `curl -fsSL https://ollama.com/install.sh | sh`):
   ```bash
   ollama pull lfm3        # LFM3-1.7B, 256K context, tool calling (Ollama >= 0.40.13 Linux/Win, >= 0.40.12 macOS)
   # alternatives: ollama pull lfm2.5:2.6b  |  lfm2.5-8b-a1b (128K) via GGUF+Modelfile
   ```
   Hermes requires a >= 64K served context for local models; `lfm3`'s native 256K qualifies. For a
   smaller model, create a Modelfile with `PARAMETER num_ctx 65536` and `ollama create <name>-64k -f Modelfile`.
2. **Hermes**: `curl -fsSL https://hermes-agent.nousresearch.com/install.sh | bash`, then `~/.hermes/config.yaml`:
   ```yaml
   model:
     default: "lfm3"
     provider: "custom"
     base_url: "http://localhost:11434/v1"
   mcp_servers:
     csv-tools:
       command: "uv"
       args: ["run", "--directory", "/ABS/PATH/csv-data-analyst", "--group", "mcp", "csv_tools_mcp.py"]
     gdrive:  # any standalone Google Drive MCP server (one-time Google OAuth), e.g. npx -y @modelcontextprotocol/server-gdrive
       command: "npx"
       args: ["-y", "@modelcontextprotocol/server-gdrive"]
   agent:
     disabled_toolsets: ["terminal", "code_execution", "browser"]  # run `hermes tools` for exact names; keeps the analyst to fixed MCP tools only
   ```
   and `~/.hermes/.env`: `HERMES_API_TIMEOUT=1800`; run Ollama with `OLLAMA_KEEP_ALIVE=24h`.
3. **Run**: `hermes chat` → paste the Drive CSV link → ask in plain language (Spanish or English);
   follow-ups in the same session reuse the loaded file (`/new` starts a fresh session).

Test the MCP server alone: `uv run --group mcp python -m pytest tests/test_mcp.py -q`.

## Run locally

```bash
cp .env.example .env  # fill in the values for the mode you want (see below)
uv lock
uv run --env-file .env agents info                 # check the entrypoint and capabilities
uv run --env-file .env python -m pytest tests -q    # tests (no API key needed)
uv run --env-file .env agents chat                  # chat in your terminal, in-process
```

### Free mode: local open-weight model, zero API cost

Set `AGENT_PROVIDER=ollama` and `AGENT_MODEL` to any model your local Ollama has, e.g.:

```bash
ollama pull qwen3:4b        # or lfm2:1.2b, gemma3:4b, nemotron-... — all open weights
# .env:
#   AGENT_PROVIDER=ollama
#   AGENT_MODEL=qwen3:4b
#   MISTRAL_API_KEY=<a free La Plateforme key>   # only used to resolve the google_drive_mcp connector
uv run --env-file .env agents chat
```

All model inference then runs on your machine for free. Any other OpenAI-compatible local server
(vLLM, LM Studio, llama.cpp) works too: `AGENT_PROVIDER=openai-compat`, `AGENT_API_BASE=http://localhost:8000/v1`,
`AGENT_API_KEY=dummy`. Set `AGENT_CONTEXT_WINDOW` for models the runtime does not know.
Optionally disable Studio tracing/telemetry with `AGENTS_SDK_STUDIO_TRACING_ENABLED=0` and
`AGENTS_SDK_TELEMETRY_ENABLED=0`.

### Paid mode: Mistral API model

Leave `AGENT_PROVIDER=mistral` (default) and set `AGENT_MODEL` (e.g. `mistral-small-latest`) plus
`MISTRAL_API_KEY`. Model calls are billed per token by Mistral.

## Deploy (Mistral-managed, on Mistral's infrastructure)

A managed deploy builds the **pushed commit** of a GitHub repo (cloned through the `github_app` connector
in Mistral Studio), so commit and push first:

```bash
git add -A && git commit -m "csv-data-analyst" && git push
uv run --env-file .env agents deploy                # hardened by default: the Drive connector runs as the session user
```

Note: a Mistral-managed worker cannot reach a model on your local machine, so the managed deployment must
use `AGENT_PROVIDER=mistral` (paid per token). For the free local setup above, run the agent in-process
(`agents chat`) or self-hosted (`agents serve`) on your own machine instead.

The deploy prints a **Vibe Code Web** link, e.g.
`https://chat.mistral.ai/managed-agents/csv-data-analyst?source=agents_api&shareContext=...` — open it to
chat with the agent from your browser/Vibe.

## Interact with the deployed agent

- **Vibe Code Web**: the link printed by `agents deploy` (see above).
- **From Vibe / any chat**: ask Vibe to drive it with the SDK — `agents.Agent.load_from(agent_name="csv-data-analyst")`
  with your `MISTRAL_API_KEY`, then `session = await agent.start_session()` and `await session.run("...")` for
  each follow-up (keep the `session_id` to resume the same conversation later; sessions are stored in
  Mistral Studio under Managed Agents → Agent sessions).
- **Terminal**: `uv run --env-file .env agents chat csv-data-analyst`.
- **From your own app**: same `Agent.load_from(...)` code as above; turns run on Mistral, not in your process.

## Model and cost

- `AGENT_PROVIDER=mistral` (default): model from Mistral's API, billed per token. Open-weight options there:
  `mistral-large-4-0` (open weights). `mistral-small-latest`, `ministral-*`, `open-mistral-nemo` are not
  free when served via the API (NeMo is Apache-2.0 weights but deprecating; served calls are still billed).
- `AGENT_PROVIDER=ollama` / `openai-compat`: any local open-weight model (Qwen, Liquid LFM, Gemma, Nemotron,
  Mistral open weights) — free, self-hosted, no per-token cost.
- Per-session model overrides are possible via `start_session(agent={"model": ...})` on the Mistral provider.

## Limits

`MAX_CSV_CHARS` (default 2,000,000), `MAX_ROWS` (200,000), `MAX_RETURN_ROWS` (100), `MAX_GROUPS` (500) —
environment variables, overridable per deployment via the Dockerfile `ENV`.
