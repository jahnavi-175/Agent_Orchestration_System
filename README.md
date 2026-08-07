# Simple Agent Orchestration System

A narrow, demo-able multi-agent pipeline: **Research → Summarize → Save note**.

Three small agents, two real tools, one orchestrator. No LangChain — just the
Anthropic SDK and ~50 lines of tool-calling loop, so every part of the system
is something you can explain line-by-line.

## Architecture

```
User topic
   │
   ▼
┌─────────────────┐   web_search()   ┌──────────────────┐        ┌────────────────┐
│  ResearchAgent   │ ───────────────▶│ SummarizerAgent   │ ─────▶ │  WriterAgent    │
│  (has: search)   │  raw findings   │ (no tools,        │ summary│ (has: write_note│
│                  │◀─────────────── │  pure reasoning)  │───────▶│  tool)          │
└─────────────────┘                  └──────────────────┘        └────────┬────────┘
                                                                            │
                                                                            ▼
                                                                   notes/*.md saved
```

`orchestrator.py` runs this as a fixed pipeline and logs every handoff
(what one agent produced, what the next agent received).

## Project layout

```
agent-orchestration-system/
├── config.py              # API client + model config
├── orchestrator.py         # <-- coordinates agents, handles handoffs
├── main.py                 # CLI entry point
├── tools/
│   ├── search_tool.py       # Tool 1: web_search (DuckDuckGo, no API key needed)
│   └── file_writer_tool.py  # Tool 2: write_note (saves markdown to notes/)
├── agents/
│   ├── base_agent.py        # shared tool-calling loop
│   ├── research_agent.py    # Agent 1: searches, compiles raw findings
│   ├── summarizer_agent.py  # Agent 2: turns findings into a clean summary
│   └── writer_agent.py      # Agent 3: saves the summary via write_note
├── notes/                   # output directory (created automatically)
├── requirements.txt
└── .env.example
```

## Setup

```bash
cd agent-orchestration-system
python3 -m venv venv && source venv/bin/activate     # optional but recommended
pip install -r requirements.txt
cp .env.example .env
# edit .env and set GEMINI_API_KEY=...
# get a free key at https://aistudio.google.com/apikey
```

This project runs on **Gemini** (`google-genai` SDK), using manual/explicit
function calling — `agents/base_agent.py` runs its own request → check for
function_calls → execute → send results back loop, rather than the SDK's
automatic function-calling mode. That keeps the control flow identical to
what `orchestrator.py` expects, and easy to log/debug for a demo.

Default model is `gemini-3.6-flash` (Google's current stable default, GA as
of July 2026). Override via `AGENT_MODEL` in `.env` if you want to try
`gemini-3.1-pro` for higher-quality reasoning, or `gemini-3.5-flash-lite`
for speed/cost. Avoid the `gemini-2.5-*` family — it's being shut down
October 16, 2026.

## Run it

```bash
python3 main.py "recent progress in solid-state batteries"
# or just: python3 main.py   (it will prompt you for a topic)
```

You'll see each agent's tool calls printed live, then a saved note under
`notes/`. Console output looks roughly like:

```
=== [ORCHESTRATOR] ===
Starting pipeline for topic: 'recent progress in solid-state batteries'

  [ResearchAgent] calling tool: web_search({'query': 'solid-state battery breakthroughs 2026'})

=== [ResearchAgent -> SummarizerAgent (handoff)] ===
1. ... raw findings with sources ...

=== [SummarizerAgent -> WriterAgent (handoff)] ===
## Overview
...

  [WriterAgent] calling tool: write_note({'title': 'Solid-State Battery Progress', ...})

=== [WriterAgent -> DONE] ===
Note saved to notes/20260808-...-solid-state-battery-progress.md
```

## How this maps to the 7-day plan

| Day | Goal | Where it lives |
|-----|------|-----------------|
| 1 | Narrow use case: research agent that searches + summarizes + saves | This README / architecture above |
| 2-3 | 2-3 simple tool-calling agents | `agents/research_agent.py`, `agents/summarizer_agent.py`, `agents/writer_agent.py`, backed by `tools/search_tool.py` + `tools/file_writer_tool.py` |
| 4-5 | Orchestrator that routes tasks & handles handoffs | `orchestrator.py` — `Orchestrator.run()` |
| 6 | Polish + edge cases (see below) | — |
| 7 | Demo prep / recording | — |

## Suggested day 6 hardening (do these before demo day)

- **Empty/bad search results**: `web_search` already returns a plain string
  on failure instead of raising, so agents degrade gracefully — test it by
  temporarily breaking the query.
- **Rate limits / API errors**: wrap `Orchestrator.run()` calls in main.py
  with a try/except that prints a friendly message instead of a stack trace.
- **Topic drift**: run 3-4 varied topics (technical, current-events, niche)
  before the demo and read the saved notes for quality, not just "did it run".
- **Timeout guard**: `BaseAgent.max_tool_turns` (default 6) already caps
  runaway tool-calling loops.

## Extending the orchestrator (optional stretch goals)

- **Dynamic routing**: replace the fixed `run()` sequence with an LLM call
  that decides the next agent given task state — scaffolding is in
  `Orchestrator.route_dynamic()`. Only do this if the fixed pipeline is
  rock-solid first; non-deterministic routing is much harder to demo reliably.
- **A 4th agent**: e.g. a "critic" agent that reviews the summary for
  accuracy before the writer saves it — reuses the same `BaseAgent` pattern.
- **Swap the search tool**: `tools/search_tool.py` has a stable interface
  (`web_search(query, max_results) -> str` + `TOOL_SCHEMA`) — swap in
  Tavily/SerpAPI/Brave for higher-quality results without touching any agent.

## Why not LangChain

For a 2-3 agent, single-pipeline system, a hand-rolled ~60-line tool-calling
loop (`agents/base_agent.py`) is easier to debug live during a demo and has
zero framework "magic" to explain or troubleshoot under time pressure. If you
later want multi-step planning, memory, or more complex graphs, LangGraph is
a reasonable next step — but it's not needed for this scope.

## Switching model providers

Only two files talk to the model provider directly: `config.py` (client +
model name) and `agents/base_agent.py` (the tool-calling loop). Everything
else — `orchestrator.py`, `main.py`, both files in `tools/`, and all three
agent definitions in `agents/` — is provider-agnostic, because the tool
schemas use a plain `{name, description, input_schema}` shape rather than
any SDK-specific format. To switch providers again, you only need to rewrite
those two files.

## Running the web app

The CLI (`main.py`) and the web app (`web/app.py`) both sit on top of the
same `Orchestrator` — the web layer just adds a FastAPI wrapper and a
one-page frontend that streams each agent's progress live.

```bash
pip install -r requirements.txt      # now includes fastapi + uvicorn
uvicorn web.app:app --reload
```

Open `http://127.0.0.1:8000`, type a topic, hit **Run**. You'll see each
stage (`ResearchAgent -> SummarizerAgent`, etc.) stream in as it completes.

## Deploying the web app

This is a normal FastAPI app, so it deploys to any Python-friendly host —
Render, Railway, Fly.io, or a plain VM. Render is the easiest for a demo
(free tier, no Docker needed):

1. Push this project to a GitHub repo.
2. On [render.com](https://render.com), **New → Web Service**, connect the repo.
   It should auto-detect `render.yaml` in this project — if not, set:
   - **Build command:** `pip install -r requirements.txt`
   - **Start command:** `uvicorn web.app:app --host 0.0.0.0 --port $PORT`
3. In the service's **Environment** tab, add `GEMINI_API_KEY` with your real
   key. Never commit `.env` or put the key directly in `render.yaml`.
4. Deploy. Render gives you a public `https://your-app.onrender.com` URL.

The same `Procfile` also works as-is on Railway or Heroku-style platforms —
just set `GEMINI_API_KEY` in that platform's dashboard the same way.

**One caveat for the demo:** the `write_note` tool saves to a local
`notes/` folder on disk. On most free hosting tiers that filesystem is
ephemeral — it can be wiped on redeploys or restarts. That's fine for a live
demo (the file exists for the life of that running instance, and the
summary is also shown directly in the browser via the stream), but don't
rely on it as durable storage. If you need notes to persist, swap
`tools/file_writer_tool.py`'s implementation for a database or an S3-style
bucket — the `write_note(title, content) -> str` signature and `TOOL_SCHEMA`
stay the same, so no agent code needs to change.
