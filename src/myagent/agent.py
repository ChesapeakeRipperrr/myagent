from __future__ import annotations

import json
import time
from enum import Enum

from .config import Config
from .environment import detect_environment
from .events import NullLogger
from .prompts import build_instance_prompt, build_system_prompt
from .tools.base import ToolContext
from .tools.registry import ToolRegistry


class StopReason(str, Enum):
    SUBMIT = "Submitted"
    FINAL_ANSWER = "FinalAnswer"
    MAX_STEPS = "MaxSteps"
    MAX_COST = "MaxCost"
    MAX_SECONDS = "MaxSeconds"


class Agent:
    def __init__(
        self,
        model,
        tools: ToolRegistry,
        config: Config,
        logger=None,
    ):
        self.model = model
        self.tools = tools
        self.config = config
        self.logger = logger or NullLogger()
        self.messages: list[dict] = []
        self.ctx = ToolContext(
            workspace=config.workspace,
            timeout_s=config.timeout_s,
            max_output_chars=config.max_output_chars,
            python_exe=config.python_exe,
            shell_backend=config.shell_backend,
        )
        self.steps = 0
        self.cost = 0.0
        self.usage = {"prompt_tokens": 0, "completion_tokens": 0, "total_tokens": 0}
        self.stop_reason: StopReason | None = None
        self.final_text = ""
        self._started = time.time()

    def run(self, task: str) -> dict:
        env = detect_environment()
        env["workspace"] = str(self.config.workspace)
        tool_names = [schema["function"]["name"] for schema in self.tools.schemas()]
        self.messages = [
            {"role": "system", "content": build_system_prompt(env, tool_names)},
            {"role": "user", "content": build_instance_prompt(task, env)},
        ]
        self.logger.run_start(task=task)
        for message in self.messages:
            self.logger.message(message)

        while True:
            reason = self.should_stop()
            if reason is not None:
                self.stop_reason = reason
                break
            self.step()

        result = {
            "exit_status": self.stop_reason.value,
            "submission": self.ctx.submission if self.ctx.submitted else self.final_text,
            "steps": self.steps,
            "cost": self.cost,
            "usage": self.usage,
        }
        self.logger.run_end(**result)
        return result

    def step(self) -> None:
        # 6. For each tool call: log tool_call, execute through self.tools,
        #    append a {"role": "tool", "tool_call_id": ..., "content": <JSON>}message,
        #    log tool_result and the message.
        self.steps += 1
        response = self.model.chat(self.messages, self.tools.schemas())
        self.cost += response.get("cost", 0.0) or 0.0
        for key, value in (response.get("usage") or {}).items():
            self.usage[key] = self.usage.get(key, 0) + (value or 0)

        assistant = response["message"]
        self.messages.append(assistant)
        self.logger.message(assistant)

        tool_calls = response.get("tool_calls") or []
        if not tool_calls:
            self.stop_reason = StopReason.FINAL_ANSWER
            self.final_text = assistant.get("content", "") or ""
            return

        for call in tool_calls:
            call_id = call["id"]
            name = call["name"]
            args = call.get("arguments", {})

            self.logger.tool_call(name, args, call_id)
            result = self.tools.execute(name, args, self.ctx)########
            #class ToolResult(
            #returncode: int = 0,
            #output: str = "",
            #error: str = "",
            #truncated: bool = False
            #)
            result_dict = result.as_dict()########
            self.logger.tool_result(call_id, result_dict)
            tool_message = {
                "role": "tool",
                "tool_call_id": call_id,
                "content": json.dumps(result_dict, ensure_ascii=False),
            }
            self.messages.append(tool_message)
            self.logger.message(tool_message)

        if self.ctx.submitted:
            self.stop_reason = StopReason.SUBMIT
            self.final_text = self.ctx.submission
            return

    def should_stop(self) -> StopReason | None:
        if self.stop_reason is not None:
            return self.stop_reason
        if self.ctx.submitted:
            return StopReason.SUBMIT
        if self.config.max_steps and self.steps >= self.config.max_steps:
            return StopReason.MAX_STEPS
        if self.config.max_cost and self.cost >= self.config.max_cost:
            return StopReason.MAX_COST
        if self.config.max_seconds and time.time() - self._started >= self.config.max_seconds:
            return StopReason.MAX_SECONDS
        return None
