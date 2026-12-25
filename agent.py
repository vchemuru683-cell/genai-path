import datetime
import json
import argparse
import pathlib
from openai import OpenAI
from dotenv import load_dotenv
import toolbox

load_dotenv()

client = OpenAI()
MODEL = "gpt-4o-mini"
MAX_STEPS = 8
# Harness job: keep the conversation
HISTORY = pathlib.Path("conversations")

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

# The harness: everything around the model. Its five jobs: keep the conversation, call the model, run the tools, turn errors into results, decide when to stop.
def ask(question, messages=None):
    """Ask a question and respond to any tool calls from the model."""
    # Harness job: keep the conversation
    if messages is None:
        messages = []
    messages.append({"role": "user", "content": question})

    # Harness job: decide when to stop
    for _ in range(MAX_STEPS):
        # Harness job: call the model
        response = client.responses.create(
            model=MODEL,
            max_output_tokens=8000,
            instructions=SYSTEM,
            tools=TOOLS,
            input=messages,
        )
        if response.usage is None:
            raise RuntimeError("The OpenAI response did not include token usage.")
        print(f"  [context: {response.usage.input_tokens} tokens]")

        # Harness job: keep the conversation
        response_items = [
            item.model_dump(exclude_none=True) for item in response.output
        ]
        messages.extend(response_items)

        # Harness job: run the tools
        tool_outputs = []
        for item in response.output:
            if item.type == "function_call":
                tool_input = json.loads(item.arguments)
                print(f"-> {item.name}({json.dumps(tool_input)})")
                # Harness job: turn errors into results
                try:
                    result = run_tool(item.name, tool_input)
                except (LookupError, ValueError, ConnectionError) as error:
                    result = f"Error: {error}"
                print(f"<- {result}")
                # Harness job: keep the conversation
                tool_outputs.append({
                    "type": "function_call_output",
                    "call_id": item.call_id,
                    "output": result,
                })

        # Harness job: decide when to stop
        if not tool_outputs:
            return response.output_text

        # Harness job: keep the conversation
        messages.extend(tool_outputs)

    # Harness job: decide when to stop
    return (
        f"Sorry, I couldn't finish that within {MAX_STEPS} steps. "
        "Could you ask it a different way?"
    )


# Harness job: keep the conversation
def _history_path(user):
    if not user or pathlib.Path(user).name != user or user in {".", ".."}:
        raise ValueError("User must be a simple name without path separators.")
    return HISTORY / f"{user}.json"


# Harness job: keep the conversation
def load_history(user):
    path = _history_path(user)
    if not path.exists():
        return []

    with path.open(encoding="utf-8") as history_file:
        messages = json.load(history_file)
    if not isinstance(messages, list):
        raise ValueError(f"Conversation history for {user!r} must be a JSON list.")
    return messages


# Harness job: keep the conversation
def save_history(user, messages):
    path = _history_path(user)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as history_file:
        json.dump(messages, history_file, indent=2)


# Harness job: keep the conversation
def chat(user):
    messages = load_history(user)
    print(f"Chatting as {user}, {len(messages)} messages so far. Type quit to stop.")

    while True:
        question = input("You: ")
        if not question.strip() or question.strip().lower() == "quit":
            break
        answer = ask(question, messages)
        save_history(user, messages)
        print(f"Assistant: {answer}")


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
    # Harness job: keep the conversation
    parser.add_argument(
        "--chat",
        action="store_true",
        help="Chat with saved conversation history.",
    )
    parser.add_argument(
        "--user",
        default="me",
        help="Name used to save and load chat history.",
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
    elif args.chat:
        chat(args.user)
    elif args.question:
        print(f"You: {args.question}")
        print(f"Assistant: {ask(args.question)}")
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
