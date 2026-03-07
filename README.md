# agentic-coding

An interactive coding agent that helps you with development tasks using LLMs and file system tools to inspect, read, and edit code. The agent runs a REPL-style interface where you can type commands and get assistance from an AI-powered coding assistant.

## Features

- **Interactive REPL**: Type your commands and get assistance from an AI-powered coding assistant
- **Command-line mode**: Run single prompts without entering the interactive loop
- **File System Tools**: Access your project's files directly through the agent:
  - `list_files` - Browse directories
  - `read_file` - View file contents
  - `edit_file` - Modify or create files

## Installation

```bash
# Install dependencies using uv (recommended)
uv sync

# Or with pip
pip install -r pyproject.toml
```

## Usage

### Interactive Mode (REPL)

Start the interactive coding agent:

```bash
python main.py
```

Type your commands and press Enter. The agent will help you explore, read, and modify files. Use Ctrl-C to exit.

### Command-Line Mode

Run a single prompt without entering the REPL:

```bash
# Run with arguments as your prompt
python main.py "Help me create a new file"

# Multiple commands can be passed as space-separated arguments
python main.py "list_files" ".py"
```

## How It Works

The agent connects to an LLM provider (defaults to local `lm-studio` at `http://localhost:1234`) and uses tool schemas to interact with your file system. Each turn, the agent:

1. Reads your prompt or previous conversation context
2. Decides whether to call tools or respond directly
3. Executes any tool calls (like reading/editing files)
4. Summarizes results and continues the conversation

## Tools Available

| Tool | Description | Parameters |
|------|-------------|------------|
| `list_files` | List files/directories in a path | `directory` (optional, defaults to current directory) |
| `read_file` | Read file contents | `path` (required) |
| `edit_file` | Replace text or create new files | `path`, `old_str`, `new_str` (all required; if file doesn't exist and old_str is empty, it's created) |

## Configuration

The agent uses these defaults:
- **LLM Provider**: OpenAI client connecting to local lm-studio at `http://localhost:1234/v1`
- **Model**: `qwen3.5-9b-uncensored-hauhaucs-aggressive`
- **History File**: Stored in your home directory as `~/.agentic_coding_history`

You can customize the provider by modifying `provider.py`.

## Project Structure

```text
.
├── main.py              # Entry point for interactive or single-prompt mode
├── loop.py              # Main agent loop handling conversation flow
├── provider.py          # OpenAI client wrapper for LLM communication
├── tools/
│   └── registry.py      # File system operation tools implementation
├── pyproject.toml       # Project dependencies and configuration
├── README.md            # This file
└── CLAUDE.md            # Development-specific documentation
```

## Dependencies

```toml title="pyproject.toml"
[project]
name = "agentic-coding"
version = "0.1.0"
description = "An interactive coding agent that helps with development tasks using LLMs and file system tools to inspect, read, and edit code."
readme = "README.md"
requires-python = ">=3.12"

[project.dependencies]
openai = [">=2.26.0"]
requests = [">=2.32.5"]

[project.optional-dependencies.dev]
pytest = [">=8.0.0"]
ruff = [">=0.4.0"]

[tool.ruff]
line-length = 120
target-version = "py312"

[tool.pytest.ini_options]
testpaths = ["tests"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

## Development

Run development dependencies:

```bash
uv add --dev pytest ruff
```

Then run tests and linting:

```bash
# Run tests
uv run pytest -v

# Run linter
uv run ruff check .
```

## License

MIT

---

*Built with [LM Studio](https://lmstudio.ai/) and [OpenAI Python SDK](https://github.com/openai/openai-python)*
