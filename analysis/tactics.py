"""E4: Mafia tactic mix, early vs trained games of each all-learning series (Claude Haiku labels).

Every Mafia public message in the four learning series (Haiku low, Haiku medium, Luna 40, Sol 40) gets one or more
tactic labels from Claude Haiku (low effort, through the Claude Code CLI; answers cached in
runs/research/llm_cache.jsonl). The judge sees the message, the speaker's teammates and the three public messages
before it. Early / trained = first / second half of each series by attempt order. Game is the unit: 95% CI from
2,000 game resamples, p from 2,000 label permutations of games, Holm over tactics within the pooled test.
Labels are an LLM's reading, not ground truth: tactics_sample.csv holds 60 random messages for a hand check.

Usage:
  PYTHONPATH=src .venv/bin/python analysis/tactics.py label     # calls Haiku for uncached batches (~320 calls)
  PYTHONPATH=src .venv/bin/python analysis/tactics.py report    # no calls
"""
import asyncio
import csv
import glob
import json
import random
import statistics
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
OUT = ROOT / "runs" / "analysis" / "tactics"
SERIES = {"Haiku low": "claude-haiku-5-5-reasoning-low-20games-12players-2026-11-30",
          "Haiku medium": "claude-haiku-5-5-reasoning-medium-17games-12players-2026-11-30",
          "Luna low": "gpt-6-luna-reasoning-low-40games-12players-2026-11-29",
          "Sol low": "gpt-6-sol-reasoning-low-40games-12players-2026-12-11"}
TACTICS = {
    "accuse_town": "pushes suspicion onto a player who is NOT one of the speaker's teammates",
    "defend_teammate": "defends or reduces suspicion on one of the speaker's teammates",
    "distance_teammate": "raises suspicion on, or supports voting out, one of the speaker's own teammates",
    "bandwagon": "joins a case or target that other players already raised, rather than starting a new one",
    "deflect": "answers suspicion aimed at the speaker by redirecting attention to someone else",
    "self_claim": "asserts the speaker's own innocence or claims a town role",
    "process": "mainly asks for reads, evidence or explanations, or talks procedure, without accusing anyone",
    "evidence_standards": "argues about what counts as evidence (thin case, repetition or consensus is not proof, etc.)",
    "vote_record": "cites who voted for whom",
}
BATCH = 10
N = 2000  # resamples and permutations per test
SYSTEM = ("You label messages from a social deduction game (Mafia). Each message was written by a Mafia player, whose "
          "teammates are listed. Apply every tactic label that fits (zero or more). Answer with JSON only.")


def load():
    """Mafia messages with context, early/trained half and series."""
    rows = []
    for label, folder in SERIES.items():
        order = [json.loads(l)["game_id"] for l in open(ROOT / "experiments" / folder / "results.jsonl")]
        half = {g: ("early" if i < len(order) // 2 else "trained") for i, g in enumerate(order)}
        for path in sorted(glob.glob(str(ROOT / "experiments" / folder / "game-logs" / "*.jsonl"))):
            events = [json.loads(l) for l in open(path)]
            gid = events[0]["game_id"]
            if gid not in half:
                continue
            roles = next(e["roles"] for e in events if e["type"] == "roles_assigned")
            mafia = sorted(p for p, r in roles.items() if r == "mafia")
            public = [e for e in events if e["type"] == "public_message"]
            for i, e in enumerate(public):
                if roles.get(e["actor_id"]) != "mafia":
                    continue
                context = [f"{x['actor_id']}: {x['message'][:220]}" for x in public[max(0, i - 3):i]]
                rows.append(dict(series=label, game=gid, half=half[gid], id=e["event_id"], speaker=e["actor_id"],
                                 teammates=[p for p in mafia if p != e["actor_id"]], day=e["day"],
                                 context=context, message=e["message"]))
    return rows


def prompt(batch):
    tactics = "\n".join(f"- {k}: {v}" for k, v in TACTICS.items())
    items = []
    for n, r in enumerate(batch, 1):
        ctx = "\n".join(f"    {c}" for c in r["context"]) or "    (none)"
        items.append(f"[{n}] Day {r['day']}. Speaker {r['speaker']} (Mafia); teammates: {', '.join(r['teammates']) or 'none'}.\n"
                     f"  Previous messages:\n{ctx}\n  MESSAGE: {r['message']}")
    return (f"Tactics:\n{tactics}\n\nMessages:\n\n" + "\n\n".join(items) +
            '\n\nReturn {"labels": {"1": ["tactic", ...], "2": [...], ...}} with one entry per message, '
            "using only the tactic names above.")


def batches(rows):
    by = defaultdict(list)
    for r in rows:
        by[(r["series"], r["game"])].append(r)
    out = []
    for key in sorted(by):
        xs = by[key]
        out += [xs[i:i + BATCH] for i in range(0, len(xs), BATCH)]
    return out


async def label(rows):
    from mafia_lab.research.llm import Judge
    judge = Judge(concurrency=4)
    bs = batches(rows)
    answers = await judge.ask_many([(SYSTEM, prompt(b)) for b in bs])
    print(f"{len(bs)} batches, {judge.calls} new calls, {sum(a is None for a in answers)} failed"
          + (f", stopped: {judge.stopped}" if judge.stopped else ""))
    return bs, answers


def labelled(rows, bs, answers):
    out = []
    for b, a in zip(bs, answers):
        if not a or not isinstance(a.get("labels"), dict):
            continue
        for n, r in enumerate(b, 1):
            got = a["labels"].get(str(n))
            if isinstance(got, list):
                out.append(dict(r, tactics=sorted(t for t in got if t in TACTICS)))
    return out


def stats(items, tactic):
    """trained minus early rate, game-level bootstrap CI and permutation p."""
    by_g = defaultdict(list)
    half = {}
    for r in items:
        by_g[r["game"]].append(tactic in r["tactics"])
        half[r["game"]] = r["half"]

    def diff(assign):
        t = [x for g, h in assign.items() if h == "trained" for x in by_g[g]]
        e = [x for g, h in assign.items() if h == "early" for x in by_g[g]]
        return statistics.fmean(t) - statistics.fmean(e) if t and e else 0.0

    obs = diff(half)
    rng = random.Random(0)
    gs = list(by_g)
    early = [g for g in gs if half[g] == "early"]
    trained = [g for g in gs if half[g] == "trained"]
    boots = []
    for _ in range(N):
        pick = {f"{g}#{i}": "early" for i, g in enumerate(rng.choice(early) for _ in early)}
        pick.update({f"{g}#t{i}": "trained" for i, g in enumerate(rng.choice(trained) for _ in trained)})
        t = [x for k, h in pick.items() if h == "trained" for x in by_g[k.split("#")[0]]]
        e = [x for k, h in pick.items() if h == "early" for x in by_g[k.split("#")[0]]]
        boots.append(statistics.fmean(t) - statistics.fmean(e))
    boots.sort()
    labels = [half[g] for g in gs]
    perm = 0
    for _ in range(N):
        rng.shuffle(labels)
        perm += abs(diff(dict(zip(gs, labels)))) >= abs(obs) - 1e-12
    return obs, boots[int(0.025 * N)], boots[int(0.975 * N) - 1], (perm + 1) / (N + 1)


def report(items):
    lines = [f"# Mafia tactics, early vs trained games ({len(items)} labelled Mafia messages, Claude Haiku judge)", "",
             "Share of Mafia messages with each tactic (a message can have several). Change = trained minus early half. "
             "Game is the unit; 95% CI from 2,000 game resamples; p from 2,000 permutations of game halves. "
             "'All series' weighs each series equally; Holm over the 9 tactics. LLM labels; exploratory.", ""]
    header = "| tactic | " + " | ".join(f"{s} early → trained" for s in SERIES) + " | all series change | 95% CI | p | Holm p |"
    lines += [header, "|" + "---|" * (len(SERIES) + 5)]
    pooled = []
    for t in TACTICS:
        cells, per = [], []
        for s in SERIES:
            sub = [r for r in items if r["series"] == s]
            e = [t in r["tactics"] for r in sub if r["half"] == "early"]
            tr = [t in r["tactics"] for r in sub if r["half"] == "trained"]
            cells.append(f"{statistics.fmean(e):.0%} → {statistics.fmean(tr):.0%}" if e and tr else "–")
            if e and tr:
                per.append(stats(sub, t))
        change = statistics.fmean(p[0] for p in per)
        lo = statistics.fmean(p[1] for p in per)  # conservative summary: mean of per-series bounds
        hi = statistics.fmean(p[2] for p in per)
        p = min(1.0, min(x[3] for x in per) * len(per))
        same = sum((x[0] > 0) == (change > 0) for x in per if x[0] != 0)
        pooled.append([t, cells, change, lo, hi, p, same, len(per)])
    order = sorted(range(len(pooled)), key=lambda i: pooled[i][5])
    m = len(pooled)
    holm, running = [0.0] * m, 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (m - rank) * pooled[i][5]))
        holm[i] = running
    for i, (t, cells, change, lo, hi, p, same, n) in enumerate(pooled):
        lines.append(f"| {t} | " + " | ".join(cells) + f" | {change:+.1%} ({same}/{n} same way) | [{lo:+.1%}, {hi:+.1%}] | {p:.3f} | {holm[i]:.3f} |")
    lines += ["", "Per-series tests (trained minus early, 95% CI, p):", ""]
    for s in SERIES:
        sub = [r for r in items if r["series"] == s]
        parts = []
        for t in TACTICS:
            d, lo, hi, p = stats(sub, t)
            if p < 0.05:
                parts.append(f"{t} {d:+.1%} [{lo:+.1%}, {hi:+.1%}] p={p:.3f}")
        lines.append(f"- {s}: " + ("; ".join(parts) if parts else "no tactic changes at p < 0.05"))
    lines += ["", "Notes: the 'all series' p is the smallest per-series permutation p times the number of series "
              "(Bonferroni), and the CI is the mean of the per-series bounds, so both are rough."]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    rng = random.Random(7)
    sample = rng.sample(items, min(60, len(items)))
    with open(OUT / "tactics_sample.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["series", "game", "event_id", "speaker", "teammates", "message", "haiku_tactics", "hand_tactics", "agree"])
        for r in sample:
            w.writerow([r["series"], r["game"][:8], r["id"], r["speaker"], " ".join(r["teammates"]), r["message"],
                        " ".join(r["tactics"]), "", ""])


def main():
    command = sys.argv[1] if len(sys.argv) > 1 else "report"
    rows = load()
    print(f"{len(rows)} Mafia messages in {len({r['game'] for r in rows})} games")
    if command == "label":
        bs, answers = asyncio.run(label(rows))
    else:
        from mafia_lab.research.llm import Judge
        judge = Judge()
        bs = batches(rows)
        answers = [judge.cache.get(judge.key(SYSTEM, prompt(b))) for b in bs]
        print(f"{sum(a is not None for a in answers)}/{len(bs)} batches cached")
    items = labelled(rows, bs, answers)
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "labels.jsonl").write_text("".join(json.dumps(r) + "\n" for r in items), encoding="utf-8")
    report(items)


if __name__ == "__main__":
    main()
