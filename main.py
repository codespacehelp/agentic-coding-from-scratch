import argparse
import loop

parser = argparse.ArgumentParser(description="Agentic coding assistant")
parser.add_argument("prompt", nargs="*", help="Prompt to run non-interactively")
parser.add_argument("--enable-web-search", action="store_true", help="Enable web search and browser tools")
parser.add_argument("--enable-cmd", action="store_true", help="Enable shell command execution (sandboxed)")
args = parser.parse_args()

if args.prompt:
    loop.run_once(" ".join(args.prompt), enable_web=args.enable_web_search, enable_cmd=args.enable_cmd)
else:
    loop.run(enable_web=args.enable_web_search, enable_cmd=args.enable_cmd)
