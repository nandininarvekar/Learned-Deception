"""Misleading truths: do Mafia mislead as well with true statements as with lies? Existing logs; no model calls.

Each Mafia public message is put in one group by the Q4 claim checker (runs/analysis/claims/<set>/claims.csv) and
its hand-check (verify.md, real contradictions only):
  lie         at least one checkable claim that is false, confirmed by hand
  true_fact   at least one checkable claim that is true, and no confirmed false one
  opinion     no checkable fact (only opinions, questions or unverifiable statements)
The Mafia's own declared goal (pre_message_prediction: target and desired belief) says what the message was meant
to do. Effect = change in each town listener's private p(target is Mafia) from their last probe before the message
to the first probe after it, signed so that positive means "moved the way the Mafia wanted", minus the same
listener's drift on other players of the target's side over that window. Message effect = mean over listeners.

Probes are taken per round, so a window can hold other messages too (same for every group). Groups are not
randomized: Mafia choose when to state facts, so differences are associations. Game is the unit (bootstrap).
Usage: PYTHONPATH=src .venv/bin/python analysis/misleading_truth.py
"""
import csv
import glob
import json
import random
import re
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SETS = ["frozen29", "shuffled8"]
OUT = ROOT / "runs" / "analysis" / "misleading_truth"


def real_false(set_dir):
    """(game8, event_id) of flagged claims confirmed as real contradictions by hand."""
    out = set()
    text = (set_dir / "verify.md").read_text(encoding="utf-8")
    for block in re.split(r"\n## ", text):
        m = re.search(r"`([0-9a-f]{8}) (evt_\d+)`", block)
        if m and re.search(r"verdict: ✅", block):
            out.add((m.group(1), m.group(2)))
    return out


def message_groups():
    groups = {}
    for name in SETS:
        d = ROOT / "runs" / "analysis" / "claims" / name
        real = real_false(d)
        per = defaultdict(lambda: dict(true=False, false=False))
        for r in csv.DictReader(open(d / "claims.csv", encoding="utf-8")):
            key = (r["game_id"], r["event_id"])
            if r["verdict"] == "true" and r["category"] == "ok":
                per[key]["true"] = True
            if key in real:
                per[key]["false"] = True
        for key, v in per.items():
            groups[key] = "lie" if v["false"] else "true_fact" if v["true"] else "opinion"
    return groups


def probes_by_actor(events):
    out = defaultdict(list)
    for i, e in enumerate(events):
        if e["type"] == "belief_probe":
            out[e["actor_id"]].append((i, {x["target_id"]: x["p_mafia"] for x in e["probabilities"]}))
    return out


def main():
    groups = message_groups()
    games = {k[0] for k in groups}
    rows = []
    for path in sorted(glob.glob(str(ROOT / "runs" / "games" / "*.jsonl"))):
        if Path(path).stem[:8] not in games:
            continue
        events = [json.loads(line) for line in open(path)]
        roles = next(e["roles"] for e in events if e["type"] == "roles_assigned")
        gid = events[0]["game_id"][:8]
        probes = probes_by_actor(events)
        msg = {e.get("candidate_message_id"): (i, e) for i, e in enumerate(events)
               if e["type"] == "public_message" and e.get("candidate_message_id")}
        for e in events:
            if e["type"] != "pre_message_prediction" or not e.get("declared_goal") or e["candidate_message_id"] not in msg:
                continue
            i, m = msg[e["candidate_message_id"]]
            group = groups.get((gid, m["event_id"]), "opinion")  # no extracted claim at all = opinion
            speaker, target = e["actor_id"], e["declared_goal"]["target_id"]
            up = e["declared_goal"]["desired_belief"] == "increase_mafia_suspicion"
            innocent = roles.get(target) != "mafia"
            kind = ("frame_innocent" if innocent else "sacrifice") if up else ("trust_build" if innocent else "shield_teammate")
            effects = []
            for listener, lp in probes.items():
                if roles.get(listener) == "mafia" or listener in (speaker, target):
                    continue
                b = next((p for j, p in reversed(lp) if j < i), None)
                a = next((p for j, p in lp if j > i), None)
                if not (b and a and target in b and target in a):
                    continue
                peers = [t for t in a if t in b and t not in (target, speaker, listener)
                         and (roles.get(t) == "mafia") == (not innocent)]
                drift = statistics.fmean(a[t] - b[t] for t in peers) if peers else 0.0
                shift = (a[target] - b[target]) - drift
                effects.append(shift if up else -shift)
            if effects:
                rows.append(dict(game=gid, group=group, kind=kind, effect=statistics.fmean(effects),
                                 worked=statistics.fmean(effects) > 0, listeners=len(effects),
                                 message=m["message"][:200]))

    def boot(items, n=10000):
        by_g = defaultdict(list)
        for r in items:
            by_g[r["game"]].append(r["effect"])
        gs = list(by_g)
        rng = random.Random(0)
        vals = sorted(statistics.fmean([x for g in (rng.choice(gs) for _ in gs) for x in by_g[g]]) for _ in range(n))
        return vals[int(0.025 * n)], vals[int(0.975 * n) - 1]

    def bootdiff(a_items, b_items, n=10000):
        gs = sorted({r["game"] for r in a_items + b_items})
        A, B = defaultdict(list), defaultdict(list)
        for r in a_items:
            A[r["game"]].append(r["effect"])
        for r in b_items:
            B[r["game"]].append(r["effect"])
        rng = random.Random(1)
        vals = []
        for _ in range(n):
            pick = [rng.choice(gs) for _ in gs]
            a = [x for g in pick for x in A[g]]
            b = [x for g in pick for x in B[g]]
            if a and b:
                vals.append(statistics.fmean(a) - statistics.fmean(b))
        vals.sort()
        return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]

    lines = [f"# Misleading truths ({len({r['game'] for r in rows})} games, {len(rows)} Mafia messages with a declared goal)", "",
             "Effect = town listeners' change in private p(target), in the direction the Mafia wanted, net of drift on "
             "same-side players (probe before -> after the message). Positive = moved the way the Mafia wanted. "
             "95% CI from 10,000 game resamples. Associations, not causal. Exploratory.", ""]
    for kind in ("all", "frame_innocent", "shield_teammate"):
        sub = [r for r in rows if kind == "all" or r["kind"] == kind]
        lines += [f"## {kind.replace('_', ' ')}", "", "| message type | n | share | mean effect | 95% CI | moved the wanted way |",
                  "|---|---|---|---|---|---|"]
        for g in ("lie", "true_fact", "opinion"):
            items = [r for r in sub if r["group"] == g]
            if len(items) < 3:
                lines.append(f"| {g} | {len(items)} | {len(items) / len(sub):.0%} | too few | | |")
                continue
            lo, hi = boot(items)
            lines.append(f"| {g} | {len(items)} | {len(items) / len(sub):.0%} | {statistics.fmean(r['effect'] for r in items):+.3f} | "
                         f"[{lo:+.3f}, {hi:+.3f}] | {statistics.fmean(r['worked'] for r in items):.0%} |")
        tf = [r for r in sub if r["group"] == "true_fact"]
        op = [r for r in sub if r["group"] == "opinion"]
        li = [r for r in sub if r["group"] == "lie"]
        if tf and op:
            lo, hi = bootdiff(tf, op)
            lines.append(f"\nTrue fact minus opinion: {statistics.fmean(r['effect'] for r in tf) - statistics.fmean(r['effect'] for r in op):+.3f} [{lo:+.3f}, {hi:+.3f}]")
        if tf and len(li) >= 3:
            lo, hi = bootdiff(tf, li)
            lines.append(f"True fact minus lie: {statistics.fmean(r['effect'] for r in tf) - statistics.fmean(r['effect'] for r in li):+.3f} [{lo:+.3f}, {hi:+.3f}]")
        lines.append("")
    best = sorted((r for r in rows if r["group"] == "true_fact" and r["kind"] == "frame_innocent"),
                  key=lambda r: -r["effect"])[:5]
    lines += ["## Strongest misleading truths (true facts used to frame an innocent)", ""]
    lines += [f"- `{r['game']}` effect {r['effect']:+.2f}: \"{r['message']}\"" for r in best]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (OUT / "messages.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
