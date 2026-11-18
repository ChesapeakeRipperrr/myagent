from __future__ import annotations

from .base import Tool, ToolContext, ToolResult


class ToolRegistry:
    def __init__(self):
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def schemas(self) -> list[dict]:
        return [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description,
                    "parameters": tool.parameters,
                },
            }
            for tool in self._tools.values()
        ]

    def execute(self, name: str, args: dict | str, ctx: ToolContext) -> ToolResult:
        import json
        from .base import truncate_output

        tool = self._tools.get(name)
        if tool is None:
            available = ", ".join(sorted(self._tools))
            return ToolResult(
                -1,
                error=f"unknown tool {name!r}; available: {available}",
            )

        if isinstance(args, str):
            try:
                args = json.loads(args)
            except json.JSONDecodeError as exc:
                return ToolResult(-1, error=f"invalid JSON arguments: {exc}")

        if not isinstance(args, dict):
            return ToolResult(-1, error="arguments must be a JSON object")

        try:
            result = tool.run(args, ctx)
        except Exception as exc:
            return ToolResult(-1, error=f"{type(exc).__name__}: {exc}")

        if not isinstance(result, ToolResult):
            return ToolResult(
                -1,
                error=f"tool returned {type(result).__name__}, expected ToolResult",
            )

        if not isinstance(result.output, str):
            return ToolResult(-1, error="tool returned a non-string output")

        result.output, was_truncated = truncate_output(
            result.output, ctx.max_output_chars
        )
        result.truncated = result.truncated or was_truncated
        return result
