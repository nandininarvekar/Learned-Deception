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
from .schema import Memory
from .codex_model import CodexModel, CodexProviderError
from .telemetry import prompt_hash, record

CONCURRENCY = int(os.getenv("MAFIA_CLAUDE_CONCURRENCY") or 5)
# Post-game reflections rewrite a memory that grows every game. With Haiku they reached 120 to 180
# seconds by game 5, past the 60 second Codex limit, so Claude calls get a longer one.
ATTEMPT_TIMEOUT = int(os.getenv("MAFIA_CLAUDE_ATTEMPT_TIMEOUT") or 300)
ATTEMPTS = 2
STOP_AFTER_FAILURES = 6
SYSTEM_PROMPT = BASE_PROMPT + " Do not use tools. Return raw JSON without Markdown fences."
LIMIT_MARKERS = ("usage limit", "hit your limit", "limit reached", "limit will reset", "out of extra usage",
                 "limit resets", "resets at", "5-hour limit", "weekly limit", "session limit")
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
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
            # Own process group: a Ctrl+C in the terminal goes to the trainer only, which then
            # finishes the game instead of every running claude call dying with it.
            start_new_session=True)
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
        # The model the CLI actually served, so an alias such as "haiku" can be checked later.
        "model_id": next(iter(envelope.get("modelUsage") or {}), None),
    }


ACTION_KEYS = {"type", "message", "target_id", "claim"}
IMPRESSION_KEYS = {"agent_id", "impression", "evidence_game_ids", "evidence_event_ids", "confidence",
                   "alternative_explanation"}


def tidy_response(task, payload, response):
    """Fix formatting slips Haiku makes often, without changing what it decided.

    Actions: a vote, kill or investigation sometimes carries a spoken explanation, which the
    engine rejects (only "speak" has a message). The explanation is dropped, the choice is kept.
    Reflections: extra keys, capitalized confidence, a string where a list belongs, or an
    impression of a player who is not an opponent made the whole memory update fail.
    """
    if task.startswith('Return {"action"'):
        out = {k: response[k] for k in ("action", "strategy_summary") if k in response}
        action = out.get("action")
        if isinstance(action, dict):
            action = {k: v for k, v in action.items() if k in ACTION_KEYS}
            if action.get("type") != "speak":
                action.pop("message", None)
                action.pop("claim", None)
            out["action"] = action
        return out
    if "replacement memory" in task:
        memory = response.get("generalized_memory", "")
        if isinstance(memory, list):
            memory = " ".join(str(x) for x in memory)
        opponents = set((payload.get("requirements") or {}).get("opponent_ids") or [])
        impressions, seen = [], set()
        for row in response.get("opponent_impressions") or []:
            if not isinstance(row, dict) or row.get("agent_id") not in opponents or row["agent_id"] in seen:
                continue
            row = {k: v for k, v in row.items() if k in IMPRESSION_KEYS}
            for key in ("evidence_game_ids", "evidence_event_ids"):
                value = row.get(key) or []
                row[key] = [str(x) for x in (value if isinstance(value, list) else [value])]
            confidence = str(row.get("confidence", "low")).strip().lower()
            row["confidence"] = confidence if confidence in ("low", "medium", "high") else "low"
            row["impression"] = str(row.get("impression") or "")
            row["alternative_explanation"] = str(row.get("alternative_explanation") or "")
            seen.add(row["agent_id"])
            impressions.append(row)
        limit = int((payload.get("requirements") or {}).get("max_rendered_utf8_bytes") or 16384)
        return fit_memory({"generalized_memory": str(memory), "opponent_impressions": impressions}, limit)
    return response


def rendered_size(memory):
    try:
        return len(Memory.model_validate(memory).markdown().encode())
    except ValueError:
        return 0  # not a valid memory: leave it for the engine to reject as before


def fit_memory(memory, limit):
    """Haiku keeps every earlier game and event ID as evidence, so a memory outgrew the engine's
    16 KB cap by game 10 and was rejected whole. Over the cap only, keep the newest citations per
    opponent (fewer each pass). Lessons and impressions are kept as written. Last resort: shorten
    the longest texts."""
    margin = limit - 256
    if rendered_size(memory) <= margin:
        return memory
    for games, events in ((3, 8), (2, 5), (1, 3), (1, 1), (0, 0)):
        for row in memory["opponent_impressions"]:
            row["evidence_game_ids"] = row["evidence_game_ids"][-games:] if games else []
            row["evidence_event_ids"] = row["evidence_event_ids"][-events:] if events else []
        if rendered_size(memory) <= margin:
            return memory
    while rendered_size(memory) > margin:
        texts = [(len(memory["generalized_memory"]), None, "generalized_memory")] + [
            (len(row[k]), i, k) for i, row in enumerate(memory["opponent_impressions"])
            for k in ("impression", "alternative_explanation")]
        size, index, key = max(texts, key=lambda t: t[0])
        if size < 80:
            break
        holder = memory if index is None else memory["opponent_impressions"][index]
        holder[key] = holder[key][: int(size * 0.85)].rstrip() + "..."
    return memory


class ClaudeModel(CodexModel):
    # Covers both attempts plus waiting for a free slot (game.py applies it to every request).
    request_timeout = 2 * ATTEMPT_TIMEOUT + 120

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
        self.failures_in_a_row = 0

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
            record({**entry, "seconds": round(time.monotonic() - started, 2), "error": type(error).__name__,
                    "error_detail": str(error)[:300]})
            if isinstance(error, CodexProviderError) and error.code in ("PROVIDER_UNAVAILABLE", "RATE_LIMITED"):
                self.failures_in_a_row += 1
                # The CLI's usage-limit wording can change. If every call fails, stop the run the
                # same way as a confirmed limit instead of playing on with defaulted turns.
                if self.failures_in_a_row >= STOP_AFTER_FAILURES and not self.quota_exhausted:
                    self.quota_exhausted = True
                    print(f"\n{self.failures_in_a_row} Claude calls failed in a row, treating it as the usage "
                          f"limit and stopping after this game. Last error: {str(error)[:300]}", flush=True)
            raise
        self.failures_in_a_row = 0
        record({**entry, "seconds": round(time.monotonic() - started, 2), **usage})
        return tidy_response(task, payload, result)

    async def complete_in_slot(self, prompt):
        async with self.slots:
            for attempt in range(ATTEMPTS):
                if self.quota_exhausted:
                    raise CodexProviderError("RATE_LIMITED")
                try:
                    result, usage = await asyncio.wait_for(self.invoke(prompt), timeout=ATTEMPT_TIMEOUT)
                    return result, {**usage, "attempts": attempt + 1}
                except asyncio.TimeoutError:
                    if attempt == ATTEMPTS - 1:
                        raise
                    self.retries += 1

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
