# agentic-coding

An interactive coding agent that helps you with development tasks using a local LLM via LM Studio.

## Features

- **Interactive REPL**: Chat with the agent, it uses tools to explore and edit your code
- **Command-line mode**: Run single prompts non-interactively
- **File System Tools**:
  - `list_files` - Browse directories
  - `read_file` - View file contents
  - `edit_file` - Modify or create files

## Setup

```bash
uv sync
```

Requires [LM Studio](https://lmstudio.ai/) running locally on port 1234 with a model loaded.

## Usage

```bash
# Interactive mode
uv run main.py

# Single prompt
uv run main.py "List the files in the current directory"
```

## Project Structure

```text
main.py              # Entry point
loop.py              # Agent loop: chat → tool calls → results → repeat
provider.py          # LLM API wrapper → Response(text, tool_calls)
tools/registry.py    # Tool schemas + implementations
```

## Configuration

Defaults in `provider.py`:
- **Base URL**: `http://localhost:1234/v1`
- **Model**: `qwen3.5-9b-uncensored-hauhaucs-aggressive`
