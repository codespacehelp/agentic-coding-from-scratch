import json
import os
import re
import readline
from provider import Provider
from tools.registry import get_tool_schemas, call_tool

THINK_RE = re.compile(r"<think>.*?</think>\s*", re.DOTALL)

SYSTEM_PROMPT = """
You're a coding agent. Help me with coding tasks.
You can call tools to help you with this. Always use tools to take action.
Never describe what you would do — just do it.
You can run multiple tools in a row as you want.
At the end of a turn, explain to the user what you did.
""".strip()


HISTORY_FILE = os.path.expanduser("~/.agentic_coding_history")

MAX_RESULT_LINES = 5

# ANSI colors
CYAN = "\033[36m"
YELLOW = "\033[33m"
DIM = "\033[2m"
GREEN = "\033[32m"
RESET = "\033[0m"


def truncate(text: str, max_lines: int = MAX_RESULT_LINES) -> str:
    lines = text.splitlines()
    if len(lines) <= max_lines:
        return text
    return "\n".join(lines[:max_lines]) + f"\n{DIM}... ({len(lines) - max_lines} more lines){RESET}"


def strip_thinking(text: str) -> str:
    """Remove <think>...</think> blocks from model output."""
    return THINK_RE.sub("", text).strip()


def agent_turn(provider: Provider, messages: list[dict], tools: list[dict], max_nudges: int = 3):
    """Run the inner tool-calling loop for a single user turn."""
    nudges = 0
    while True:
        response = provider.chat(messages, tools=tools)

        if not response.tool_calls:
            text = strip_thinking(response.text or "")

            # Model thought about acting but didn't — nudge it to continue
            if not text and response.text and nudges < max_nudges:
                nudges += 1
                print(f"{DIM}(nudging model to continue...){RESET}")
                messages.append({"role": "assistant", "content": response.text})
                messages.append({"role": "user", "content": "Continue — use your tools to do this."})
                continue

            if text:
                print(f"\n{GREEN}{text}{RESET}")
            messages.append({"role": "assistant", "content": text})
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
            print(f"\n{CYAN}[Tool Call] {tc.name}({json.dumps(tc.arguments)}){RESET}")
            result = call_tool(tc.name, tc.arguments)
            print(f"{DIM}{truncate(result)}{RESET}")
            messages.append({
                "role": "tool",
                "tool_call_id": tc.id,
                "content": result,
            })


def run():
    provider = Provider()
    tools = get_tool_schemas()
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    try:
        readline.read_history_file(HISTORY_FILE)
    except FileNotFoundError:
        pass

    print(f"{DIM}Agent ready. Type your message (Ctrl-C to exit).{RESET}")

    while True:
        try:
            user_input = input(f"\n{YELLOW}> {RESET}").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        if not user_input:
            continue

        readline.write_history_file(HISTORY_FILE)
        messages.append({"role": "user", "content": user_input})
        agent_turn(provider, messages, tools)
