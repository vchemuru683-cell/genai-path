import asyncio
import json
import sys

from agents import Agent, MaxTurnsExceeded, Runner, function_tool
from dotenv import load_dotenv

import toolbox
from agent import MAX_STEPS, MODEL, SYSTEM, TEST_QUESTIONS

load_dotenv()


@function_tool(
    description_override=(
        "Get live weather now and for the next 7 days in a city. Use for weather "
        "questions. The city must be a name only, like Atlanta or Hyderabad. "
        "Returns the place, current conditions, and daily forecast."
    )
)
async def get_weather(city: str) -> str:
    """Get live weather now and for the next 7 days in a city. Use for weather
    questions. The city must be a name only, like Atlanta or Hyderabad.
    Returns the place, current conditions, and daily forecast.

    Args:
        city: A city name only, like Atlanta or Hyderabad.
    """
    print(f"  -> get_weather({json.dumps({'city': city})})")
    try:
        result = toolbox.get_weather(city)
    except (LookupError, ConnectionError) as error:
        return f"Error: {error}"
    return json.dumps(result, indent=2)


@function_tool(
    description_override=(
        "Get my upcoming trips, including their cities and dates. Call this first "
        "when I mention a trip without saying its city or dates. Returns today's "
        "date and the list of upcoming trips."
    )
)
async def get_my_trips() -> str:
    """Get my upcoming trips, including their cities and dates. Call this first
    when I mention a trip without saying its city or dates. Returns today's
    date and the list of upcoming trips.
    """
    print(f"  -> get_my_trips({json.dumps({})})")
    return json.dumps(toolbox.get_my_trips(), indent=2)


@function_tool(
    description_override=(
        "Save a reminder and change my reminders. Use only when I asked to add a "
        "reminder. The date must be YYYY-MM-DD, from today up to 30 days ahead; "
        "the tool fails for a date in the past. Returns a save confirmation."
    )
)
async def add_reminder(text: str, date: str) -> str:
    """Save a reminder and change my reminders. Use only when I asked to add a
    reminder. The date must be YYYY-MM-DD, from today up to 30 days ahead;
    the tool fails for a date in the past. Returns a save confirmation.

    Args:
        text: What I asked to be reminded about.
        date: The reminder date in YYYY-MM-DD format.
    """
    print(f"  -> add_reminder({json.dumps({'text': text, 'date': date})})")
    try:
        result = toolbox.add_reminder(text, date)
    except ValueError as error:
        return f"Error: {error}"
    return json.dumps(result, indent=2)


agent = Agent(
    name="Personal Assistant",
    instructions=SYSTEM,
    tools=[get_weather, get_my_trips, add_reminder],
    model=MODEL,
)


async def ask(question: str) -> str:
    """Ask the OpenAI Agents SDK assistant a question."""
    try:
        result = await Runner.run(agent, question, max_turns=MAX_STEPS)
    except MaxTurnsExceeded as error:
        print(f"OpenAI Agents SDK error: {error}", file=sys.stderr)
        return f"Sorry, I couldn't finish that within {MAX_STEPS} steps."

    if not result.final_output:
        return f"Sorry, I couldn't finish that within {MAX_STEPS} steps."
    return result.final_output


async def main() -> None:
    if len(sys.argv) == 2 and sys.argv[1] == "--test":
        for index, question in enumerate(TEST_QUESTIONS):
            print(f"You: {question}")
            print(f"Assistant: {await ask(question)}")
            if index < len(TEST_QUESTIONS) - 1:
                print()
    elif len(sys.argv) == 2:
        question = sys.argv[1]
        print(f"You: {question}")
        print(f"Assistant: {await ask(question)}")
    else:
        print('Usage: python agent_sdk.py "a question"')
        print("       python agent_sdk.py --test")


if __name__ == "__main__":
    asyncio.run(main())
