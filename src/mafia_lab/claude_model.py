"""Claude players through the Claude Code CLI (`claude -p`), so games run on a Claude subscription.

Same contract as CodexModel: one CLI process per request, a shared concurrency limit, one retry
after a timeout, and a stop at the first confirmed usage limit. Errors reuse CodexProviderError
so the game engine and the training runner handle both providers the same way.
"""
import asyncio
import json
import os
import re
import shutil
import tempfile
import time

from .agents import BASE_PROMPT
from .codex_model import CodexModel, CodexProviderError
from .telemetry import prompt_hash, record

CONCURRENCY = int(os.getenv("MAFIA_CLAUDE_CONCURRENCY") or 5)
SYSTEM_PROMPT = BASE_PROMPT + " Do not use tools. Return raw JSON without Markdown fences."
LIMIT_MARKERS = ("usage limit", "hit your limit", "limit reached", "limit will reset", "out of extra usage")
AUTH_MARKERS = ("not logged in", "please run /login", "invalid api key", "authentication", "oauth")


def parse_json_text(text):
    """The model is asked for raw JSON, but strip fences or surrounding words if it adds them."""
    text = (text or "").strip()
    fenced = re.search(r"```(?:json)?\s*(.*?)```", text, re.S)
    if fenced:
        text = fenced.group(1).strip()
    try:
        return json.loads(text)
    except ValueError:
        start, end = text.find("{"), text.rfind("}")
        if start == -1 or end <= start:
            raise ValueError("Claude response contained no JSON object")
        return json.loads(text[start:end + 1])


def claude_command(executable, model, effort, system_prompt):
    command = [executable, "-p", "--output-format", "json", "--model", model,
               "--system-prompt", system_prompt, "--tools", "", "--strict-mcp-config",
               "--no-session-persistence"]
    if effort and effort != "default":
        command += ["--effort", effort]
    return command


async def run_claude(command, prompt, cwd):
    """Run one CLI request. Returns (text, usage). Raises CodexProviderError on CLI failures."""
    try:
        process = await asyncio.create_subprocess_exec(
            *command, cwd=cwd, stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    except OSError as error:
        raise CodexProviderError("PROVIDER_UNAVAILABLE", error.strerror) from error
    try:
        stdout, stderr = await process.communicate(prompt.encode("utf-8"))
    finally:
        if process.returncode is None:
            try:
                process.kill()
            except ProcessLookupError:
                pass
            await process.wait()
    raw = stdout.decode("utf-8", "replace").strip()
    try:
        envelope = json.loads(raw.splitlines()[-1]) if raw else {}
    except ValueError:
        envelope = {}
    text = envelope.get("result") if isinstance(envelope, dict) else None
    failed = process.returncode or not isinstance(envelope, dict) or envelope.get("is_error") or text is None
    if failed:
        detail = " ".join(str(text or stderr.decode("utf-8", "replace") or raw or
                              f"claude exited with status {process.returncode}").split())[:600]
        lowered = detail.lower()
        if any(marker in lowered for marker in LIMIT_MARKERS):
            raise CodexProviderError("USAGE_LIMIT_REACHED", detail)
        if "rate limit" in lowered or "overloaded" in lowered or "529" in lowered:
            raise CodexProviderError("RATE_LIMITED", detail)
        if any(marker in lowered for marker in AUTH_MARKERS):
            raise CodexProviderError("PROVIDER_UNAVAILABLE", "Claude CLI is not signed in: " + detail)
        raise CodexProviderError("PROVIDER_UNAVAILABLE", detail)
    usage = envelope.get("usage") or {}
    return text, {
        "input_tokens": (usage.get("input_tokens") or 0) + (usage.get("cache_read_input_tokens") or 0)
        + (usage.get("cache_creation_input_tokens") or 0),
        "cached_input_tokens": usage.get("cache_read_input_tokens"),
        "output_tokens": usage.get("output_tokens"),
        "cost_usd": envelope.get("total_cost_usd"),
    }


class ClaudeModel(CodexModel):
    request_timeout = 300

    def __init__(self, slots=None):
        self.executable = shutil.which("claude")
        if not self.executable:
            raise ValueError("Install Claude Code and sign in (run `claude` once) before starting a Claude game.")
        # Aliases such as haiku, sonnet or opus, or a full model ID.
        self.model = os.getenv("MAFIA_CLAUDE_MODEL") or "haiku"
        # low / medium / high, or "default" to leave the CLI's own setting.
        self.effort = os.getenv("MAFIA_CLAUDE_EFFORT") or "low"
        self.slots = slots if slots is not None else asyncio.Semaphore(CONCURRENCY)
        self.retries = 0
        self.quota_exhausted = False

    async def complete(self, task, payload):
        if self.quota_exhausted:
            raise CodexProviderError("RATE_LIMITED")
        prompt = f"Game request follows as JSON data:\n{json.dumps({'task': task, **payload})}"
        entry = dict(backend="claude", model=self.model, effort=self.effort,
                     prompt_hash=prompt_hash(SYSTEM_PROMPT, task))
        started = time.monotonic()
        try:
            result, usage = await self.complete_in_slot(prompt)
        except Exception as error:
            record({**entry, "seconds": round(time.monotonic() - started, 2), "error": type(error).__name__})
            raise
        record({**entry, "seconds": round(time.monotonic() - started, 2), **usage})
        return result

    async def invoke(self, prompt):
        command = claude_command(self.executable, self.model, self.effort, SYSTEM_PROMPT)
        with tempfile.TemporaryDirectory(prefix="mafia-claude-") as directory:
            try:
                text, usage = await run_claude(command, prompt, directory)
            except CodexProviderError as error:
                if error.code == "USAGE_LIMIT_REACHED":
                    self.quota_exhausted = True
                    raise CodexProviderError("RATE_LIMITED", str(error)) from error
                raise
        response = parse_json_text(text)
        if not isinstance(response, dict):
            raise ValueError("Claude response must be a JSON object")
        return response, usage
