import json
import os
import webbrowser
from pathlib import Path

import requests
from dotenv import load_dotenv

from tools.sandbox import SandboxViolation, validate_path, execute_cmd as _execute_cmd

load_dotenv()


def list_files(directory: str = ".") -> str:
    """List the files and directories at a given path."""
    directory = directory or "."
    resolved = validate_path(directory)
    try:
        entries = sorted(os.listdir(resolved))
        return "\n".join(entries) if entries else "(empty directory)"
    except FileNotFoundError:
        return f"Error: directory '{directory}' not found"
    except PermissionError:
        return f"Error: permission denied for '{directory}'"

def read_file(path: str) -> str:
    """Read the contents of a file."""
    resolved = validate_path(path)
    try:
        with open(resolved, "r") as f:
            return f.read()
    except FileNotFoundError:
        return f"Error: file '{path}' not found"
    except PermissionError:
        return f"Error: permission denied for '{path}'"


def edit_file(path: str, old_str: str, new_str: str) -> str:
    """Edit a file by replacing old_str with new_str. Creates the file if it doesn't exist and old_str is empty."""
    if not path or old_str == new_str:
        return "Error: invalid input parameters"

    resolved = validate_path(path)

    if not resolved.exists() and old_str == "":
        resolved.parent.mkdir(parents=True, exist_ok=True)
        resolved.write_text(new_str)
        return f"Successfully created file {path}"

    try:
        content = resolved.read_text()
    except FileNotFoundError:
        return f"Error: file '{path}' not found"
    except PermissionError:
        return f"Error: permission denied for '{path}'"

    if old_str and old_str not in content:
        preview = content[:200] + ("..." if len(content) > 200 else "")
        return f"Error: old_str not found in file. File content starts with:\n{preview}"

    new_content = content.replace(old_str, new_str)
    resolved.write_text(new_content)
    return "OK"


def web_search(query: str) -> str:
    """Search the web using Brave Search API."""
    api_key = os.environ.get("BRAVE_API_KEY")
    if not api_key:
        return "Error: BRAVE_API_KEY not set"

    resp = requests.get(
        "https://api.search.brave.com/res/v1/web/search",
        headers={"X-Subscription-Token": api_key, "Accept": "application/json"},
        params={"q": query, "count": 5},
    )
    if resp.status_code != 200:
        return f"Error: search failed ({resp.status_code})"

    results = resp.json().get("web", {}).get("results", [])
    if not results:
        return "No results found."

    lines = []
    for r in results:
        lines.append(f"**{r['title']}**")
        lines.append(r.get("url", ""))
        if r.get("description"):
            lines.append(r["description"])
        lines.append("")
    return "\n".join(lines)


def open_browser(url: str) -> str:
    """Open a URL in the default web browser."""
    webbrowser.open(url)
    return f"Opened {url} in browser"


# Each tool: (schema for the API, implementation function)
TOOLS = {
    "list_files": {
        "schema": {
            "type": "function",
            "function": {
                "name": "list_files",
                "description": "List the files and directories at a given path.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "directory": {
                            "type": "string",
                            "description": "The directory to list. Defaults to the current directory.",
                        }
                    },
                    "required": [],
                },
            },
        },
        "fn": list_files,
    },
    "read_file": {
        "schema": {
            "type": "function",
            "function": {
                "name": "read_file",
                "description": "Read the contents of a file.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "The path to the file to read.",
                        }
                    },
                    "required": ["path"],
                },
            },
        },
        "fn": read_file,
    },
    "edit_file": {
        "schema": {
            "type": "function",
            "function": {
                "name": "edit_file",
                "description": "Make edits to a text file. Replaces 'old_str' with 'new_str' in the given file. "
                "'old_str' and 'new_str' MUST be different from each other. "
                "If the file doesn't exist and old_str is empty, the file will be created with new_str as content.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "path": {
                            "type": "string",
                            "description": "The path to the file.",
                        },
                        "old_str": {
                            "type": "string",
                            "description": "Text to search for - must match exactly. Can be empty.",
                        },
                        "new_str": {
                            "type": "string",
                            "description": "Text to replace old_str with.",
                        },
                    },
                    "required": ["path", "old_str", "new_str"],
                },
            },
        },
        "fn": edit_file,
    },
    "web_search": {
        "schema": {
            "type": "function",
            "function": {
                "name": "web_search",
                "description": "Search the web for information. Returns titles, URLs, and descriptions of the top results.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query.",
                        }
                    },
                    "required": ["query"],
                },
            },
        },
        "fn": web_search,
    },
    "open_browser": {
        "schema": {
            "type": "function",
            "function": {
                "name": "open_browser",
                "description": "Open a URL or local file path in the default web browser.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "url": {
                            "type": "string",
                            "description": "The URL or file path to open.",
                        }
                    },
                    "required": ["url"],
                },
            },
        },
        "fn": open_browser,
    },
    "execute_cmd": {
        "schema": {
            "type": "function",
            "function": {
                "name": "execute_cmd",
                "description": "Execute a shell command. The command runs in a sandbox that restricts file access to the current working directory and denies network access.",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "command": {
                            "type": "string",
                            "description": "The shell command to execute.",
                        },
                        "timeout": {
                            "type": "integer",
                            "description": "Timeout in seconds (default 30).",
                        },
                    },
                    "required": ["command"],
                },
            },
        },
        "fn": _execute_cmd,
    },
}


WEB_TOOLS = {"web_search", "open_browser"}
CMD_TOOLS = {"execute_cmd"}


def get_tool_schemas(enable_web: bool = False) -> list[dict]:
    """Return all tool schemas in the format the OpenAI API expects."""
    skip = set()
    if not enable_web:
        skip |= WEB_TOOLS
    return [
        tool["schema"] for name, tool in TOOLS.items()
        if name not in skip
    ]


def call_tool(name: str, arguments: dict) -> str:
    """Look up a tool by name and call it with the given arguments."""
    if name not in TOOLS:
        return f"Error: unknown tool '{name}'"
    try:
        return TOOLS[name]["fn"](**arguments)
    except SandboxViolation as e:
        return f"Error: sandbox violation — {e}"
