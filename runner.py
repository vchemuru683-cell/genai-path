# Tool Runner: it keeps the conversation, calls the model, runs tools, turns tool errors into results, and decides when to stop. This file still handles display and the final text.
import json
import os
import sys

from anthropic import Anthropic, beta_tool
from anthropic.lib.tools import ToolError
from dotenv import load_dotenv

import toolbox
from agent import MAX_STEPS, SYSTEM, TEST_QUESTIONS

load_dotenv()

client = Anthropic()
ANTHROPIC_MODEL = "claude-sonnet-5-6"


@beta_tool
def get_weather(city: str):
    """Get live weather now and for the next 7 days in a city. Use for weather
    questions. The city must be a name only, like Atlanta or Hyderabad.
    Returns the place, current conditions, and daily forecast.

    Args:
        city: A city name only, like Atlanta or Hyderabad.
    """
    try:
        result = toolbox.get_weather(city)
    except (LookupError, ConnectionError) as error:
        raise ToolError(str(error))
    return json.dumps(result, indent=2)


@beta_tool
def get_my_trips():
    """Get my upcoming trips, including their cities and dates. Call this first
    when I mention a trip without saying its city or dates. Returns today's
    date and the list of upcoming trips.
    """
    result = toolbox.get_my_trips()
    return json.dumps(result, indent=2)


@beta_tool
def add_reminder(text: str, date: str):
    """Save a reminder and change my reminders. Use only when I asked to add a
    reminder. The date must be YYYY-MM-DD, from today up to 30 days ahead;
    the tool fails for a date in the past. Returns a save confirmation.

    Args:
        text: What I asked to be reminded about.
        date: The reminder date in YYYY-MM-DD format.
    """
    try:
        result = toolbox.add_reminder(text, date)
    except ValueError as error:
        raise ToolError(str(error))
    return json.dumps(result, indent=2)


def ask(question):
    """Ask a question using the Anthropic Tool Runner."""
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise RuntimeError("Set ANTHROPIC_API_KEY in .env before running runner.py.")

    runner = client.beta.messages.tool_runner(
        model=ANTHROPIC_MODEL,
        max_tokens=8000,
        system=SYSTEM,
        tools=[get_weather, get_my_trips, add_reminder],
        messages=[{"role": "user", "content": question}],
        max_iterations=MAX_STEPS,
    )

    last_text = ""
    for message in runner:
        for block in message.content:
            if block.type == "tool_use":
                print(f"  -> {block.name}({json.dumps(block.input)})")

        last_text = "".join(
            block.text
            for block in message.content
            if block.type == "text"
        )

    if last_text:
        return last_text
    return f"Sorry, I couldn't finish that within {MAX_STEPS} steps."


def main():
    if len(sys.argv) == 2 and sys.argv[1] == "--test":
        for index, question in enumerate(TEST_QUESTIONS):
            print(f"You: {question}")
            print(f"Assistant: {ask(question)}")
            if index < len(TEST_QUESTIONS) - 1:
                print()
    elif len(sys.argv) == 2:
        question = sys.argv[1]
        print(f"You: {question}")
        print(f"Assistant: {ask(question)}")
    else:
        print('Usage: python runner.py "a question"')
        print("       python runner.py --test")


if __name__ == "__main__":
    main()
