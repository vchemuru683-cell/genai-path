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
- `openai` and `python-dotenv` are installed in `.venv`.
- Use the model `gpt-4o-mini`.
- Read `OPENAI_API_KEY` from `.env`. Never print or reveal the key, and
  never put it in source code.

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
