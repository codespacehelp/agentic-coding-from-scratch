import subprocess
from pathlib import Path


class SandboxViolation(ValueError):
    """Raised when a path escapes the allowed directory."""
    pass


def validate_path(path: str, allowed_dir: Path = None) -> Path:
    """Resolve path and verify it's within allowed_dir (defaults to cwd)."""
    if allowed_dir is None:
        allowed_dir = Path.cwd()
    allowed_dir = allowed_dir.resolve()
    resolved = (allowed_dir / path).resolve()
    if not resolved.is_relative_to(allowed_dir):
        raise SandboxViolation(
            f"Path '{path}' resolves to '{resolved}', which is outside the allowed directory '{allowed_dir}'"
        )
    return resolved


def build_seatbelt_profile(allowed_dir: str) -> str:
    """Generate a macOS Seatbelt (SBPL) profile that restricts file writes to allowed_dir and denies network."""
    return f"""\
(version 1)
(deny default)

; Allow reading any file (system libs, dyld cache, locale data, etc.)
(allow file-read*)

; Allow writing only within the working directory and temp dirs
(allow file-write* (subpath "{allowed_dir}"))
(allow file-write* (subpath "/private/tmp"))
(allow file-write* (subpath "/var/folders"))
(allow file-write* (subpath "/private/var/folders"))
(allow file-write* (literal "/dev/null"))

; Allow process execution for system binaries, Xcode toolchain, cwd, and tmp
(allow process-exec (subpath "/usr/bin"))
(allow process-exec (subpath "/bin"))
(allow process-exec (subpath "/Applications/Xcode.app"))
(allow process-exec (subpath "/Library/Developer"))
(allow process-exec (subpath "{allowed_dir}"))
(allow process-exec (subpath "/private/tmp"))
(allow process-exec (subpath "/var/folders"))
(allow process-exec (subpath "/private/var/folders"))

; Allow forking and sysctl reads (needed for subprocesses)
(allow process-fork)
(allow sysctl-read)

; Deny all network access
(deny network*)
"""


def execute_cmd(command: str, timeout: int = 30) -> str:
    """Execute a shell command inside a macOS Seatbelt sandbox."""
    cwd = str(Path.cwd().resolve())
    profile = build_seatbelt_profile(cwd)
    try:
        result = subprocess.run(
            ["sandbox-exec", "-p", profile, "bash", "-c", command],
            capture_output=True,
            timeout=timeout,
            cwd=cwd,
        )
        stdout = result.stdout.decode("utf-8", errors="replace")
        stderr = result.stderr.decode("utf-8", errors="replace")
        output = stdout + stderr
        if result.returncode != 0:
            return f"[exit code {result.returncode}]\n{output}".strip()
        return output.strip() if output.strip() else "(no output)"
    except subprocess.TimeoutExpired as e:
        if e.stdout or e.stderr:
            partial = (e.stdout or b"").decode("utf-8", errors="replace") + (e.stderr or b"").decode("utf-8", errors="replace")
            return f"Error: command timed out after {timeout}s\nPartial output:\n{partial}"
        return f"Error: command timed out after {timeout}s"
