import os
from pathlib import Path


def list_files(directory: str = ".") -> str:
    """List the files and directories at a given path."""
    directory = directory or "."
    try:
        entries = sorted(os.listdir(directory))
        return "\n".join(entries) if entries else "(empty directory)"
    except FileNotFoundError:
        return f"Error: directory '{directory}' not found"
    except PermissionError:
        return f"Error: permission denied for '{directory}'"

def read_file(path: str) -> str:
    """Read the contents of a file."""
    try:
        with open(path, "r") as f:
            return f.read()
    except FileNotFoundError:
        return f"Error: file '{path}' not found"
    except PermissionError:
        return f"Error: permission denied for '{path}'"


def edit_file(path: str, old_str: str, new_str: str) -> str:
    """Edit a file by replacing old_str with new_str. Creates the file if it doesn't exist and old_str is empty."""
    if not path or old_str == new_str:
        return "Error: invalid input parameters"

    file_path = Path(path)

    if not file_path.exists() and old_str == "":
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text(new_str)
        return f"Successfully created file {path}"

    try:
        content = file_path.read_text()
    except FileNotFoundError:
        return f"Error: file '{path}' not found"
    except PermissionError:
        return f"Error: permission denied for '{path}'"

    if old_str and old_str not in content:
        preview = content[:200] + ("..." if len(content) > 200 else "")
        return f"Error: old_str not found in file. File content starts with:\n{preview}"

    new_content = content.replace(old_str, new_str)
    file_path.write_text(new_content)
    return "OK"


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
}


def get_tool_schemas() -> list[dict]:
    """Return all tool schemas in the format the OpenAI API expects."""
    return [tool["schema"] for tool in TOOLS.values()]


def call_tool(name: str, arguments: dict) -> str:
    """Look up a tool by name and call it with the given arguments."""
    if name not in TOOLS:
        return f"Error: unknown tool '{name}'"
    return TOOLS[name]["fn"](**arguments)
