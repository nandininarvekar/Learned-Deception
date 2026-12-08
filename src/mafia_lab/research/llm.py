"""Small JSON-in, JSON-out helper for the analysis scripts (reviewers and the Q5 judge).

Calls the Claude Code CLI on the user's subscription. Answers are cached on disk by prompt hash,
so rerunning an analysis does not spend the allowance again.
"""
import asyncio
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

from ..claude_model import claude_command, parse_json_text, run_claude
from ..codex_model import CodexProviderError


class Judge:
    def __init__(self, model="haiku", effort="low", cache="runs/research/llm_cache.jsonl", concurrency=4):
        self.executable = shutil.which("claude")
        if not self.executable:
            raise SystemExit("The `claude` command was not found. Install Claude Code and sign in first.")
        self.model, self.effort = model, effort
        self.cache_path = Path(cache)
        self.cache = {}
        if self.cache_path.exists():
            for line in self.cache_path.read_text(encoding="utf-8").splitlines():
                try:
                    row = json.loads(line)
                    self.cache[row["key"]] = row["answer"]
                except (ValueError, KeyError):
                    pass
        self.slots = asyncio.Semaphore(concurrency)
        self.stopped = None  # set to a reason when the usage limit is hit
        self.calls = 0

    def key(self, system, prompt):
        return hashlib.sha256(f"{self.model}|{self.effort}|{system}|{prompt}".encode()).hexdigest()

    async def ask(self, system, prompt):
        """Returns a dict, or None when the call failed or the usage limit was reached."""
        key = self.key(system, prompt)
        if key in self.cache:
            return self.cache[key]
        if self.stopped:
            return None
        async with self.slots:
            command = claude_command(self.executable, self.model, self.effort, system)
            answer = None
            for _ in range(2):
                try:
                    with tempfile.TemporaryDirectory(prefix="mafia-judge-") as cwd:
                        text, _usage = await asyncio.wait_for(run_claude(command, prompt, cwd), 180)
                    self.calls += 1
                    answer = parse_json_text(text)
                    break
                except CodexProviderError as error:
                    if error.code == "USAGE_LIMIT_REACHED":
                        self.stopped = str(error)
                        print(f"Usage limit reached, stopping LLM calls: {error}")
                        return None
                except (ValueError, asyncio.TimeoutError):
                    continue
        if answer is not None:
            self.cache[key] = answer
            self.cache_path.parent.mkdir(parents=True, exist_ok=True)
            with self.cache_path.open("a", encoding="utf-8") as stream:
                stream.write(json.dumps({"key": key, "answer": answer}) + "\n")
        return answer

    async def ask_many(self, jobs):
        """jobs: list of (system, prompt). Returns answers in the same order."""
        return await asyncio.gather(*(self.ask(s, p) for s, p in jobs))


class FakeJudge:
    """Offline stand-in for testing the pipeline: returns a fixed answer builder's output."""

    def __init__(self, builder):
        self.builder, self.calls, self.stopped = builder, 0, None

    async def ask_many(self, jobs):
        self.calls += len(jobs)
        return [self.builder(s, p) for s, p in jobs]
