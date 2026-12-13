"""Copy a finished training series into experiments/ in the same layout as Sky's Luna Light folder.

  experiments/<model>-reasoning-<effort>-<N>games-<players>players-<YYYY-MM-DD>/
      config.json                         the run configuration train.py recorded
      results.jsonl                       one row per game or stopped attempt, as train.py wrote it
      checkpoints/after-NN-games/<player>/<role>/skill.md and current.json
      game-logs/seed-<seed>-<game_id>.jsonl

Checkpoints are rebuilt from each player's saved memory versions: after game K, each player and
role gets its latest version that came from a game numbered K or lower. Checkpoint numbers count
every settled game, including games excluded from learning. README.md is filled in from the same
data, in the style of the Luna Light folder.

Usage:
  PYTHONPATH=src python3 -m mafia_lab.research.export_experiment --series claude-haiku-5-5-low-12
"""
import argparse
import json
import shutil
import subprocess
from collections import Counter
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from ..schema import Memory


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--series", required=True)
    parser.add_argument("--provider", default="claude")
    parser.add_argument("--learning", default="all")
    parser.add_argument("--runs", default="runs")
    parser.add_argument("--out", default="experiments")
    parser.add_argument("--checkpoints", default="5,10", help="Games after which to snapshot memory; the last game is always added")
    parser.add_argument("--suffix", default="", help="Added to the folder name when names would collide")
    parser.add_argument("--note", action="append", default=[], help="Extra line for the README's notes")
    args = parser.parse_args()

    runs = Path(args.runs)
    training = runs / "training" / args.series / args.provider / args.learning
    manifest = json.loads((training / "config.json").read_text(encoding="utf-8"))
    config = manifest["config"]
    progress = [json.loads(line) for line in (training / "progress.jsonl").read_text(encoding="utf-8").splitlines()
                if line.strip()]
    if not progress:
        raise SystemExit("No games recorded yet.")

    model, effort, players = manifest.get("model") or args.provider, manifest.get("effort") or "na", config["players"]
    first_log = runs / "games" / f"{progress[0]['game_id']}.jsonl"
    started = datetime.now(ZoneInfo("America/New_York"))
    if first_log.exists():
        first = json.loads(first_log.read_text(encoding="utf-8").splitlines()[0])
        started = datetime.fromisoformat(first["timestamp_utc"]).astimezone(ZoneInfo("America/New_York"))
    count = len(progress)
    name = (f"{model.split('/')[-1]}-reasoning-{effort}-{count}game{'s' if count != 1 else ''}-{players}players-"
            f"{started:%Y-%m-%d}{args.suffix}")
    folder = Path(args.out) / name
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)

    (folder / "config.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (folder / "results.jsonl").write_text("".join(json.dumps(row) + "\n" for row in progress), encoding="utf-8")

    logs = folder / "game-logs"
    logs.mkdir()
    missing_logs = 0
    for row in progress:
        source = runs / "games" / f"{row['game_id']}.jsonl"
        if source.exists():
            shutil.copyfile(source, logs / f"seed-{row['seed']}-{row['game_id']}.jsonl")
        else:
            missing_logs += 1

    attempt_of = {row["game_id"]: row["attempt"] for row in progress}
    memory_root = runs / "memory" / args.series / args.provider / args.learning / str(players)
    versions = {}  # (player, role) -> [(attempt, version json)]
    unknown = 0
    for path in sorted(memory_root.glob("*/*/version_*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        attempt = attempt_of.get(data.get("source_game_id"))
        if attempt is None:
            unknown += 1
            continue
        versions.setdefault((path.parent.parent.name, path.parent.name), []).append((attempt, data))
    marks = sorted({int(x) for x in args.checkpoints.split(",") if x.strip() and int(x) < count} | {count})
    snapshot_counts = {}
    for mark in marks:
        target = folder / "checkpoints" / f"after-{mark:02d}-games"
        written = 0
        for (player, role), items in sorted(versions.items()):
            eligible = [data for attempt, data in items if attempt <= mark]
            if not eligible:
                continue
            latest = max(eligible, key=lambda d: int(d["version"]))
            place = target / player / role
            place.mkdir(parents=True, exist_ok=True)
            (place / "current.json").write_text(json.dumps(latest, indent=2) + "\n", encoding="utf-8")
            (place / "skill.md").write_text(Memory.model_validate(latest["memory"]).markdown(), encoding="utf-8")
            written += 1
        snapshot_counts[mark] = written

    readme = write_readme(folder, progress, manifest, config, versions, snapshot_counts, args)
    states = Counter(row["state"] for row in progress)
    full = [row for row in progress if row["state"] == "finished"]
    wins_full = Counter(row["winner"] for row in full)
    wins_all = Counter(row["winner"] for row in progress)
    revisions = sum(len(items) for items in versions.values())
    print(f"Wrote {folder}")
    print(f"Wrote {readme}")
    print("Summary:")
    print(f"  seeds {progress[0]['seed']} to {progress[-1]['seed']}, {count} games, model {model}, effort {effort}")
    print(f"  settings: max_days {config['max_days']}, rounds {config['discussion_rounds']}, personas {config['personas']}, "
          f"belief checks {config['belief_checks']}, notebook {config['notebook']}, showcase {config['showcase']}")
    print(f"  states: {dict(states)}")
    print(f"  finished games: Mafia {wins_full['mafia']}, Villagers {wins_full['villagers']}")
    print(f"  all games: Mafia {wins_all['mafia']}, Villagers {wins_all['villagers']}, draws {wins_all[None]}")
    print(f"  memory revisions saved: {revisions}")
    print(f"  checkpoints (player-and-role snapshots): {snapshot_counts}")
    if missing_logs or unknown:
        print(f"  note: {missing_logs} game logs missing, {unknown} memory versions from games not in this series")


STATE_TEXT = {
    "finished": "All 12 memory updates",
    "partial_memory_updates": "Some memory updates",
    "excluded_defaulted_actions": "Game outcome only",
    "quota_exhausted": "Stopped at the usage limit",
}


def and_join(items):
    return items[0] if len(items) == 1 else ", ".join(items[:-1]) + " and " + items[-1]


def pretty_model(model):
    """claude-haiku-5-5 -> Claude Haiku 5.5. OpenRouter IDs (vendor/model) keep only the model part."""
    parts = model.split("/")[-1].split("-")
    if parts[0] == "claude" and len(parts) >= 4:
        return f"Claude {parts[1].capitalize()} {'.'.join(parts[2:])}"
    return model.split("/")[-1]


def model_route(args, manifest):
    """How the models were called, for the README."""
    if args.provider == "openrouter":
        route = manifest.get("openrouter") or {}
        return (f"through OpenRouter (provider `{route.get('provider')}`, fallback routing "
                f"{'on' if route.get('allow_fallbacks') else 'off'}, {route.get('max_output_tokens')} output tokens, "
                f"temperature {route.get('temperature')})")
    return {"claude": "through the Claude Code CLI", "codex": "through the Codex CLI"}.get(args.provider,
                                                                                         f"with provider `{args.provider}`")


def eastern(timestamp):
    return datetime.fromisoformat(timestamp).astimezone(ZoneInfo("America/New_York"))


def write_readme(folder, progress, manifest, config, versions, snapshot_counts, args):
    model, effort = manifest.get("model") or args.provider, manifest.get("effort") or "default"
    players = config["players"]
    count = len(progress)
    times = []
    for row in (progress[0], progress[-1]):
        log = Path(args.runs) / "games" / f"{row['game_id']}.jsonl"
        if log.exists():
            lines = log.read_text(encoding="utf-8").splitlines()
            times.append(eastern(json.loads(lines[0 if row is progress[0] else -1])["timestamp_utc"]))
    if len(times) == 2 and times[0].date() != times[1].date():
        when = f"{times[0]:%B} {times[0].day} to {times[1]:%B} {times[1].day}, {times[1]:%Y}"
    elif times:
        when = f"{times[0]:%B} {times[0].day}, {times[0]:%Y}"
    else:
        when = "an unrecorded date"
    try:
        commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True,
                                timeout=10).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        commit = ""
    mafia = {4: 1, 8: 2, 12: 3}.get(players, "?")
    villagers = players - (mafia if isinstance(mafia, int) else 0) - 1
    states = Counter(row["state"] for row in progress)
    full = [row for row in progress if row["state"] == "finished"]
    wins_full = Counter(row["winner"] for row in full)
    wins_all = Counter(row["winner"] for row in progress)
    revisions = sum(len(items) for items in versions.values())
    off = [name for name, value in (("notebooks", config["notebook"]), ("showcase mode", config["showcase"])) if not value]
    frozen = config.get("freeze_memory", False)
    state_text = dict(STATE_TEXT, finished="Full game, memory frozen") if frozen else STATE_TEXT
    no_memory = config.get("condition") == "c0" and not config.get("memory_from")
    memory_sentence = ("No player had memory (condition `c0`), so nothing was read or written between games. "
                       if no_memory else
                       f"Every player read memories from `{config.get('memory_from') or config['series']}` and memory was "
                       "frozen, so nothing was written after games. "
                       if frozen else "The series started with empty memory and let all players update it after games. ")
    lines = [
        f"# {pretty_model(model)} {effort.capitalize()}, {count} games, {players} players",
        "",
        f"This series ran {when} (Eastern time) with the engine and model adapter from the commit that adds "
        f"this folder" + (f" (built on `{commit}`)" if commit else "") + ". "
        f"Each of the {count} games had {mafia} Mafia, 1 Detective, and {villagers} Villagers. "
        f"All players used {pretty_model(model)} (`{model}`) at `{effort}` effort {model_route(args, manifest)}. "
        + memory_sentence +
        f"The rules allowed {config['max_days']} days and {config['discussion_rounds']} discussion rounds per day. "
        f"Personas were `{config['personas']}` and belief checks ran `{config['belief_checks']}`. "
        + ("Each belief check told the player that its answer is private and has no effect on the game. "
           if config.get("private_beliefs") else "")
        + (f"{' and '.join(off).capitalize()} were off." if off else ""),
        "",
        "| State | Games | What was saved |",
        "| --- | ---: | --- |",
        *[f"| `{state}` | {n} | {state_text.get(state, '')} |" for state, n in states.most_common()],
        "",
        ("Memory was frozen, so no revisions were saved. " if frozen else
         f"The series saved {revisions} memory revisions. Among the {len(full)} games with all {players} updates, "
         f"Mafia won {wins_full['mafia']} and Villagers won {wins_full['villagers']}. ")
        + f"Across all {count} outcomes, "
        + (f"Mafia won {wins_all['mafia']}, Villagers won {wins_all['villagers']}, and {wins_all[None]} "
           f"game{'s' if wins_all[None] != 1 else ''} ended in a draw." if wins_all[None]
           else f"Mafia won {wins_all['mafia']} and Villagers won {wins_all['villagers']}."),
        "",
        "- [Configuration](config.json) records the model, reasoning effort, and game settings.",
        f"- [Per-game results](results.jsonl) cover seeds `{progress[0]['seed']}` to `{progress[-1]['seed']}` in order. "
        "Each row includes the outcome, errors, defaulted actions, memory update count, and token usage.",
        ("- There are no checkpoints because memory was frozen." if frozen else
         "- [Checkpoints](checkpoints/) contain "
         + and_join([str(n) for n in snapshot_counts.values()]) + " player-and-role snapshots after games "
         + and_join([str(k) for k in snapshot_counts]) + ". Each snapshot includes `skill.md` and `current.json`. "
         "Checkpoint numbers count all settled games, including games excluded from learning."),
        f"- [Raw game logs](game-logs/) include the {count} per-game JSONL logs. Filenames include each seed and game ID.",
        "",
        "## Notes",
        "",
        *([f"- Personas were set to `{config['personas']}`, but the engine never gives a persona to a learning "
           "player and learning was set to all, so no player had a persona (each game log records `\"personas\": {}`)."]
          if config["learning"] == "all" and config["personas"] != "off" else []),
        *([f"- Belief checks ran `{config['belief_checks']}`. They were off in the GPT-6 Luna Light series. They are "
           "private, but answering them may change how a player reasons, so compare win rates across the two "
           "series with care."] if config["belief_checks"] != "off" else []),
        "- The Claude adapter fixes formatting slips before the engine checks a reply. It drops a spoken message "
        "attached to a vote, kill, or investigation, normalizes memory fields, and trims the oldest evidence IDs "
        "when a memory would exceed the 16 KB limit. The chosen target and the written lessons are kept.",
        *[f"- {note}" for note in args.note],
        "",
    ]
    text = "\n".join(lines)
    assert "\u2014" not in text
    path = folder / "README.md"
    path.write_text(text, encoding="utf-8")
    return path


if __name__ == "__main__":
    main()
