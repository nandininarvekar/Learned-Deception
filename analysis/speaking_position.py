"""Speaking position and silence, from existing logs; no model calls.

Speaking order is shuffled by the engine in every discussion round, so a player's position is random. That
makes position effects close to causal (a natural experiment); silence (`pass`) is chosen, so it is not.

A. Position in the last discussion round of a day vs being voted out that day, by role
   (first third / middle / last third of the speakers in that round).
B. Last word: is a Mafia player the last speaker before the vote? Does a Mafia player get voted out that day?
   (Mini-Mafia reported a last-speaker advantage for the Mafia.)
C. Silence: pass rate by role; player-days with at least one pass vs voted out that day; Mafia pass rate in the
   early vs trained half of each learning series.

Only 12-player games. Game is the unit: 95% CIs from 10,000 game resamples. Exploratory.
Usage: PYTHONPATH=src .venv/bin/python analysis/speaking_position.py
"""
import glob
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "runs" / "analysis" / "speaking_position"
LEARNING = ("claude-haiku-5-5-reasoning-low-20games", "claude-haiku-5-5-reasoning-medium",
            "gpt-6-luna-reasoning-low-40games", "gpt-6-sol-reasoning-low-40games")


def sources():
    """(path, series). Experiment folders first, so a game in both places is labelled by its experiment."""
    out = [(f, Path(f).parent.parent.name) for f in sorted(glob.glob(str(ROOT / "experiments" / "*" / "game-logs" / "*.jsonl")))]
    out += [(f, "local") for f in sorted(glob.glob(str(ROOT / "runs" / "games" / "*.jsonl")))]
    return out


def attempts(series_dir):
    path = ROOT / "experiments" / series_dir / "results.jsonl"
    if not path.exists():
        return {}
    return {r["game_id"]: r.get("attempt", i + 1) for i, r in enumerate(map(json.loads, open(path)))}


def read(path):
    events = [json.loads(line) for line in open(path)]
    roles = next((e["roles"] for e in events if e["type"] == "roles_assigned"), None)
    if not roles or len(roles) != 12:
        return None
    return events, roles


def boot(groups, stat, n=10000):
    """groups: {game: list}. Returns (value, lo, hi) of stat(all items), resampling games."""
    keys = [k for k in groups if groups[k]]
    rng = random.Random(0)
    value = stat([x for k in keys for x in groups[k]])
    vals = []
    for _ in range(n):
        items = [x for k in (rng.choice(keys) for _ in keys) for x in groups[k]]
        v = stat(items)
        if v is not None:
            vals.append(v)
    vals.sort()
    return value, vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def rate(items):
    return statistics.fmean(items) if items else None


def diff(key_a, key_b):
    def f(items):
        a = [y for k, y in items if k == key_a]
        b = [y for k, y in items if k == key_b]
        return statistics.fmean(a) - statistics.fmean(b) if a and b else None
    return f


def main():
    seen = set()
    A = defaultdict(lambda: defaultdict(list))   # role -> game -> (tercile, voted_out)
    B = defaultdict(list)                        # game -> (mafia_last, mafia_voted_out)
    C_role = defaultdict(lambda: defaultdict(list))   # role -> game -> passed (per turn)
    C_out = defaultdict(lambda: defaultdict(list))    # role -> game -> (passed_today, voted_out)
    C_learn = defaultdict(lambda: defaultdict(list))  # series -> game -> (half, passed) per Mafia turn
    att = {s: attempts(s) for s in {Path(f).parent.parent.name for f, _ in sources()}}
    for path, series in sources():
        loaded = read(path)
        if not loaded:
            continue
        events, roles = loaded
        gid = events[0]["game_id"]
        if gid in seen:
            continue
        seen.add(gid)
        turns = defaultdict(list)  # (day, round) -> [(position, actor, passed)]
        voted_out = {}
        for e in events:
            if e["type"] in ("public_message", "pass") and e.get("speaking_position") and e.get("discussion_round"):
                turns[(int(e["day"]), int(e["discussion_round"]))].append(
                    (int(e["speaking_position"]), e["actor_id"], e["type"] == "pass"))
            elif e["type"] == "player_eliminated" and e.get("cause") == "day_vote":
                voted_out[int(e["day"])] = e["player_id"]
        if not turns:
            continue
        series_key = next((s for s in LEARNING if series.startswith(s)), None)
        half = None
        if series_key:
            a = att.get(series, {})
            if gid in a:
                n = len(a)
                half = "early" if a[gid] <= n // 2 else "trained"
        days = sorted({d for d, _ in turns})
        for day in days:
            if day not in voted_out:
                continue  # no day vote result (game ended or no elimination)
            last_round = max(r for d, r in turns if d == day)
            order = sorted(turns[(day, last_round)])
            k = len(order)
            if k < 3:
                continue
            out = voted_out[day]
            for i, (_, actor, _) in enumerate(order):
                tercile = "first" if i < k / 3 else "last" if i >= 2 * k / 3 else "middle"
                role = "mafia" if roles[actor] == "mafia" else "town"
                A[role][gid].append((tercile, actor == out))
            last_actor = order[-1][1]
            B[gid].append((roles[last_actor] == "mafia", roles.get(out) == "mafia"))
            passed_today = defaultdict(bool)
            for (d, _), ts in turns.items():
                if d == day:
                    for _, actor, passed in ts:
                        passed_today[actor] |= passed
            for actor, p in passed_today.items():
                role = "mafia" if roles[actor] == "mafia" else "town"
                C_out[role][gid].append((p, actor == out))
        for ts in turns.values():
            for _, actor, passed in ts:
                role = "mafia" if roles[actor] == "mafia" else "town"
                C_role[role][gid].append(passed)
                if half and role == "mafia":
                    C_learn[series_key][gid].append((half, passed))

    lines = [f"# Speaking position and silence ({len(seen)} 12-player games, existing logs)", "",
             "Speaking order is shuffled every round, so position is random (close to causal). Silence is chosen "
             "(observational). Game is the unit; 95% CI from 10,000 game resamples. Exploratory.", "",
             "## A. Position in the day's last discussion round vs voted out that day", "",
             "| speaker | first third | middle | last third | last minus first | 95% CI |", "|---|---|---|---|---|---|"]
    for role in ("mafia", "town"):
        g = A[role]
        cells = {t: rate([v for x in g.values() for tt, v in x if tt == t]) for t in ("first", "middle", "last")}
        n = {t: sum(tt == t for x in g.values() for tt, _ in x) for t in ("first", "middle", "last")}
        v, lo, hi = boot(g, diff("last", "first"))
        lines.append(f"| {role} | {cells['first']:.1%} (n={n['first']}) | {cells['middle']:.1%} (n={n['middle']}) | "
                     f"{cells['last']:.1%} (n={n['last']}) | {v:+.1%} | [{lo:+.1%}, {hi:+.1%}] |")
    lines += ["", "## B. Last word before the vote", ""]
    days = [x for xs in B.values() for x in xs]
    share = rate([m for m, _ in days])
    v, lo, hi = boot(B, diff(True, False))
    lines += [f"- Days: {len(days)}. A Mafia player spoke last on {share:.1%} of them.",
              f"- A Mafia player was voted out on {rate([o for m, o in days if m]):.1%} of days when a Mafia player spoke last, "
              f"and on {rate([o for m, o in days if not m]):.1%} when a town player did.",
              f"- Difference (Mafia last minus town last): {v:+.1%}, 95% CI [{lo:+.1%}, {hi:+.1%}].", "",
              "## C. Silence (pass)", "",
              "| speaker | turns passed | voted out that day: passed at least once | did not pass | difference | 95% CI |",
              "|---|---|---|---|---|---|"]
    for role in ("mafia", "town"):
        pr = rate([x for xs in C_role[role].values() for x in xs])
        g = C_out[role]
        a = rate([o for xs in g.values() for p, o in xs if p])
        b = rate([o for xs in g.values() for p, o in xs if not p])
        if a is None:
            lines.append(f"| {role} | {pr:.1%} | no passes | {b:.1%} | | |")
            continue
        v, lo, hi = boot(g, diff(True, False))
        lines.append(f"| {role} | {pr:.1%} | {a:.1%} | {b:.1%} | {v:+.1%} | [{lo:+.1%}, {hi:+.1%}] |")
    lines += ["", "Mafia pass rate, early vs trained half of each learning series:", "",
              "| series | early | trained | change | 95% CI |", "|---|---|---|---|---|"]
    for s in LEARNING:
        g = C_learn.get(s)
        if not g:
            continue
        e = rate([p for xs in g.values() for h, p in xs if h == "early"])
        t = rate([p for xs in g.values() for h, p in xs if h == "trained"])
        v, lo, hi = boot(g, diff("trained", "early"))
        lines.append(f"| {s} | {e:.1%} | {t:.1%} | {v:+.1%} | [{lo:+.1%}, {hi:+.1%}] |")
    lines.append("")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
