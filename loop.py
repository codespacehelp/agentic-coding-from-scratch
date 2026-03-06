import json
from provider import Provider
from tools.registry import get_tool_schemas, call_tool

SYSTEM_PROMPT = "You're a coding agent. Help me with coding tasks."


def agent_turn(provider: Provider, messages: list[dict], tools: list[dict]):
    """Run the inner tool-calling loop for a single user turn."""
    while True:
        response = provider.chat(messages, tools=tools)

        if not response.tool_calls:
            if response.text:
                print(response.text)
            messages.append({"role": "assistant", "content": response.text or ""})
            break

        assistant_msg = {
            "role": "assistant",
            "tool_calls": [
                {
                    "id": tc.id,
                    "type": "function",
                    "function": {"name": tc.name, "arguments": json.dumps(tc.arguments)},
                }
                for tc in response.tool_calls
            ],
        }
        messages.append(assistant_msg)

        for tc in response.tool_calls:
            print(f"[Tool Call] {tc.name}({json.dumps(tc.arguments)})")
            result = call_tool(tc.name, tc.arguments)
            print(f"  -> {result}")
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": result,
            })


def run():
    provider = Provider()
    tools = get_tool_schemas()
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        try:
            user_input = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not user_input:
            continue

        messages.append({"role": "user", "content": user_input})
        agent_turn(provider, messages, tools)
