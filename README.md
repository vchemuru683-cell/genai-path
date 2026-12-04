# Personal Assistant Agent

This beginner-friendly assistant answers questions about weather, upcoming trips,
and reminders by using the functions in `toolbox.py` and the OpenAI Responses API.

## Tools

- **Weather:** Gets current conditions and a 7-day forecast from Open-Meteo.
- **Upcoming trips:** Reads the pretend trips in `toolbox.py`.
- **Reminders:** Adds a reminder to the in-memory list in `toolbox.py`. Reminders
  start fresh each time the program runs.

## Install

Use Python 3.10 or newer and the virtual environment in this folder:

```powershell
.\.venv\Scripts\Activate.ps1
python -m pip install openai python-dotenv
```

Create a `.env` file in this folder with your OpenAI API key:

```dotenv
OPENAI_API_KEY=your_openai_api_key
```

Keep `.env` private; do not commit it.

## Run

Ask a question:

```powershell
python agent.py "What is the weather in Atlanta?"
```

Run the five sample conversations (this makes real model requests):

```powershell
python agent.py --test
```

Check the weather and trip tools directly:

```powershell
python agent.py --try-tools
```

`--runner` is not available in this OpenAI-only version. The standard OpenAI
SDK does not provide Anthropic's Tool Runner; `ask()` runs the Responses API
tool loop manually.

## What I saw
