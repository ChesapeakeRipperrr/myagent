from __future__ import annotations

from .base import ToolContext, ToolResult


class PythonTool:
    name = "run_python"
    description = (
        "Run Python code or a Python file with the same interpreter as the agent. "
        "Use this for file/text processing, tests, and small scripts."
    )
    parameters = {
        "type": "object",
        "properties": {
            "code": {"type": "string", "description": "Python source to run. Use either code or path."},
            "path": {"type": "string", "description": "Path to a .py file inside the workspace."},
            "timeout_s": {"type": "integer", "description": "Timeout in seconds."},
        },
    }

    def run(self, args: dict, ctx: ToolContext) -> ToolResult:
        import os
        import subprocess
        import uuid
        from pathlib import Path

        from .base import (
            decode_utf8,
            kill_process_tree,
            resolve_workspace_path,
            truncate_output,
        )

        has_code = "code" in args
        has_path = "path" in args
        if has_code == has_path:
            return ToolResult(-1, error="exactly one of 'code' or 'path' is required")

        workspace = Path(ctx.workspace).resolve()
        try:
            if has_code:
                code = args["code"]
                if not isinstance(code, str):
                    return ToolResult(-1, error="'code' must be a string")
                script_path = workspace / ".myagent" / "tmp" / f"run_{uuid.uuid4().hex}.py"
                script_path.parent.mkdir(parents=True, exist_ok=True)
                script_path.write_text(code, encoding="utf-8")
            else:
                raw_path = args["path"]
                if not isinstance(raw_path, str) or not raw_path:
                    return ToolResult(-1, error="'path' must be a non-empty string")
                script_path = resolve_workspace_path(workspace, raw_path)
        except (OSError, ValueError) as exc:
            return ToolResult(-1, error=str(exc))

        try:
            timeout = int(args.get("timeout_s", ctx.timeout_s) or ctx.timeout_s)
        except (TypeError, ValueError): 
            return ToolResult(-1, error="'timeout_s' must be an integer")
        if timeout <= 0:
            return ToolResult(-1, error="'timeout_s' must be positive")

        env = os.environ.copy()
        env.update({"PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"})
        popen_kwargs = {
            "cwd": str(workspace),
            "env": env,
            "stdout": subprocess.PIPE,
            "stderr": subprocess.STDOUT,
        }
        if os.name == "nt":
            popen_kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            popen_kwargs["start_new_session"] = True

        try:
            proc = subprocess.Popen(
                [ctx.python_exe, "-X", "utf8", str(script_path)],
                **popen_kwargs,
            )
            try:
                output, _ = proc.communicate(timeout=timeout)
            except subprocess.TimeoutExpired:
                kill_process_tree(proc.pid)
                output, _ = proc.communicate()
                text, truncated = truncate_output(
                    decode_utf8(output), ctx.max_output_chars
                )
                return ToolResult(
                    -1,
                    text,
                    error=f"timeout after {timeout}s",
                    truncated=truncated,
                )
        except OSError as exc:
            return ToolResult(-1, error=f"{type(exc).__name__}: {exc}")

        text, truncated = truncate_output(decode_utf8(output), ctx.max_output_chars)
        return ToolResult(proc.returncode, text, truncated=truncated)