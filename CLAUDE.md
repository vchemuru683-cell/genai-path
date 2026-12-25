# Personal Assistant Agent Plan

## Goal

Build `agent.py`, a small personal assistant that answers a question by calling
these tools:

- `get_weather`: live weather for a city
- `get_my_trips`: upcoming trips
- `add_reminder`: save a reminder

## Existing Toolbox

`toolbox.py` is provided and must never be edited. `agent.py` imports `toolbox`
and calls `toolbox.get_weather`, `toolbox.get_my_trips`, and
`toolbox.add_reminder`.

## Environment

- Use Python 3.10 or newer.
- Run commands from this project folder.
- Use the virtual environment in this folder: `.venv`.
- `openai`, `openai-agents`, `anthropic`, and `python-dotenv` are installed in
  `.venv`.
- Use the model `gpt-4o-mini`.
- Read `OPENAI_API_KEY` from `.env`. Never print or reveal the key, and
  never put it in source code.
- `runner.py` uses Claude Sonnet 5.6 and needs `ANTHROPIC_API_KEY` in `.env`.
- `agent_sdk.py` uses `gpt-4o-mini` through the OpenAI Agents SDK.

## Build Plan

Build one file, `agent.py`, incrementally. Only implement the step requested:

1. `SYSTEM`: the assistant's system prompt.
2. `TOOLS`: tool definitions as plain dictionaries.
3. `run_tool(name, tool_input)`: dispatch to the matching function in
   `toolbox.py`.
4. `ask(question)`: the agent loop using the OpenAI Responses API.
5. `TEST_QUESTIONS` and the `--test` flag: run the sample conversations in order.
6. `main()`: command-line arguments using `argparse`, including `--try-tools`,
   `--test`, and a question argument.

The standard OpenAI SDK does not have the same Tool Runner as Anthropic's SDK.
Keep using the manual tool loop rather than adding an agent framework.

## Working Rules

- Keep the code simple and well commented for a beginner.
- Do not use classes or agent frameworks.
- Do not edit `toolbox.py`.
- After each requested code change, report the exact command to test that step.

## Agents Part 2

- `agent.py` is the hand-built harness: it keeps the conversation, calls the
  model, runs tools, turns errors into results, and decides when to stop.
- `runner.py` provides the same assistant on the Tool Runner.
- `agent_sdk.py` provides the same assistant on the OpenAI Agents SDK.
- All three use `toolbox.py`, `SYSTEM`, `MAX_STEPS`, and `TEST_QUESTIONS` from
  `agent.py`. The OpenAI harnesses use `MODEL`; `runner.py` uses Claude Sonnet
  5.6 because it calls Anthropic's API.
- `agent.py` also supports `--chat` and `--user` for saved conversations.
- `agent.py` must keep working after the runner and SDK versions are added.
