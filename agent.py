import datetime
import json
import argparse
from openai import OpenAI
from dotenv import load_dotenv
import toolbox

load_dotenv()

client = OpenAI()
MODEL = "gpt-4o-mini"
MAX_STEPS = 8

SYSTEM = f"""You are a friendly personal assistant. Today is {datetime.date.today().isoformat()}.
Help with weather, my trips, and reminders using the tools. Never guess the weather, a trip, or a date.
If I mention a trip without saying where or when, check get_my_trips first.
Add a reminder only when I ask; if the day is unclear, ask me.
If a question is unrelated, politely say you can only help with weather, trips, and reminders.
If a tool returns an error, explain it in plain words and don't retry the same call.
Never state weather, trip, or reminder information unless a tool actually returned it.
Keep answers short and friendly."""

TOOLS = [
    {
        "type": "function",
        "name": "get_weather",
        "description": (
            "Get live weather now and for the next 7 days in a city. Use for weather "
            "questions. The city must be a name only, like Atlanta or Hyderabad. "
            "Returns the place, current conditions, and daily forecast."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "city": {
                    "type": "string",
                    "description": "A city name only, like Atlanta or Hyderabad.",
                },
            },
            "required": ["city"],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "get_my_trips",
        "description": (
            "Get my upcoming trips, including their cities and dates. Call this first "
            "when I mention a trip without saying its city or dates. Returns today's "
            "date and the list of upcoming trips."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "required": [],
            "additionalProperties": False,
        },
        "strict": True,
    },
    {
        "type": "function",
        "name": "add_reminder",
        "description": (
            "Save a reminder and change my reminders. Use only when I asked to add a "
            "reminder. The date must be YYYY-MM-DD, from today up to 30 days ahead; "
            "the tool fails for a date in the past. Returns a save confirmation."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "text": {
                    "type": "string",
                    "description": "What I asked to be reminded about.",
                },
                "date": {
                    "type": "string",
                    "description": "The reminder date in YYYY-MM-DD format.",
                },
            },
            "required": ["text", "date"],
            "additionalProperties": False,
        },
        "strict": True,
    },
]

TEST_QUESTIONS = [
    "Is it warmer in Chicago or Hyderabad right now?",
    "Do I need an umbrella on my next trip?",
    "Remind me to pack a warm coat the day before my Chicago trip.",
    "Remind me to renew my passport on 1 January 2020.",
    "Can you book me a flight to Chicago?",
]


def run_tool(name, tool_input):
    """Run one of the toolbox functions and return its result as JSON."""
    if name == "get_weather":
        result = toolbox.get_weather(tool_input["city"])
    elif name == "get_my_trips":
        result = toolbox.get_my_trips()
    elif name == "add_reminder":
        result = toolbox.add_reminder(tool_input["text"], tool_input["date"])
    else:
        raise ValueError(f"Unknown tool: {name}")

    return json.dumps(result, indent=2)


def ask(question):
    """Ask a question and respond to any tool calls from the model."""
    input_items = [{"role": "user", "content": question}]

    for _ in range(MAX_STEPS):
        response = client.responses.create(
            model=MODEL,
            max_output_tokens=8000,
            instructions=SYSTEM,
            tools=TOOLS,
            input=input_items,
        )
        input_items.extend(response.output)

        tool_outputs = []
        for item in response.output:
            if item.type == "function_call":
                tool_input = json.loads(item.arguments)
                print(f"-> {item.name}({json.dumps(tool_input)})")
                try:
                    result = run_tool(item.name, tool_input)
                except (LookupError, ValueError, ConnectionError) as error:
                    result = f"Error: {error}"
                print(f"<- {result}")
                tool_outputs.append({
                    "type": "function_call_output",
                    "call_id": item.call_id,
                    "output": result,
                })

        if not tool_outputs:
            return response.output_text

        input_items.extend(tool_outputs)

    return (
        f"Sorry, I couldn't finish that within {MAX_STEPS} steps. "
        "Could you ask it a different way?"
    )


def main():
    parser = argparse.ArgumentParser(description="Ask the personal assistant a question.")
    parser.add_argument(
        "--try-tools",
        action="store_true",
        help="Call the weather and upcoming-trips tools.",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run the five sample assistant conversations.",
    )
    parser.add_argument("question", nargs="?", help="A question for the assistant.")
    args = parser.parse_args()

    if args.try_tools:
        print(run_tool("get_weather", {"city": "Atlanta"}))
        print(run_tool("get_my_trips", {}))
    elif args.test:
        for index, question in enumerate(TEST_QUESTIONS):
            print(f"You: {question}")
            print(f"Assistant: {ask(question)}")
            if index < len(TEST_QUESTIONS) - 1:
                print()
    elif args.question:
        print(f"You: {args.question}")
        print(f"Assistant: {ask(args.question)}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
