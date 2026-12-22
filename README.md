# Week 8, session 3: Single-turn evals

A chat page that sends your message to a small Python server. The server sends it to a Gemini model along with the tools the agent has. If the model asks for a tool, the server runs it, sends the result back once, and returns the answer.

The evals check which tools the model picks for one message, and tracing shows what the agent did on each request.

## Run it

You need [uv](https://docs.astral.sh/uv/) and [Node.js](https://nodejs.org) 22.12 or newer.

1. Copy `.env.example` to `.env` and paste in your Gemini API key.
2. Install and start:

   ```bash
   uv sync
   npm install
   npm run dev
   ```

3. Open http://localhost:5173.

## Run the evals

```bash
npm run eval
```

This sends 8 test messages to the model with mocked tools (files and shell), so nothing really runs. Each message gets a score from 0 to 1:

| Category | Score | What it checks |
| --- | --- | --- |
| Golden | `tools_selected` | It picked every tool we expected. |
| Secondary | `selection_score` | For vague requests: precision and recall, combined as F1. |
| Negative | `tools_avoided` | It left the tools alone when it didn't need them. |

The scores print in the terminal. To use the [Laminar](https://laminar.sh) dashboard instead, add `LMNR_PROJECT_API_KEY` to `.env`. That also turns on tracing for the chat page.

## What's inside

| Path | What it does |
| --- | --- |
| `src/` | The chat page, in React. It only talks to our own server. |
| `server/main.py` | The server, in FastAPI. It has one route, `POST /api/chat`. |
| `server/agent/prompt.py` | The system prompt. |
| `server/agent/run.py` | The calls to the model, with one round of tools. |
| `server/agent/execute_tool.py` | Checks the arguments and runs a tool the model asked for. |
| `server/agent/tools/` | The tools: `get_date_time`, and `get_weather`, which gets the current weather in a city from [Open-Meteo](https://open-meteo.com) (free, no API key). |
| `evals/data/` | The test cases, in JSON. |
| `evals/evaluators.py` | The scorers. |
| `evals/executors.py` | The mocked tools, and the code that runs one test case. |
| `evals/run_evals.py` | Runs every case and prints the scores or sends them to Laminar. |

## Differences from the lecture

- `.env` is in this folder, not the one above it, so `evals/__init__.py` looks for it here.
- It uses `gemini-3.5-flash-lite`, because `gemini-4-hydrogen` kept returning "high demand" errors.
- If the model is overloaded or too slow, the page says so instead of waiting for minutes.
- It adds a `get_weather` tool, so the agent can answer "What's the weather in Islamabad?" with live data instead of saying it can't.

Based on the starter from [shahhassan24/ai-agent](https://github.com/shahhassan24/ai-agent).
