"""E1/E3: trained (C2, frozen memory) vs untrained (C0) Mafia learner, paired by seed.

Each seed fixes names, roles, personas and the naive villager, so a pair differs only in the learner's memory.
Outcomes per game: Mafia win (0/1), town accuracy (share of non-Mafia votes cast on a Mafia player),
and the learner's survival (last day alive / game length). Tests follow LURK (arXiv 2611.09768): the pair is
the unit, 95% bootstrap CI over pairs (10,000 draws), exact sign-flip test on paired differences, Holm
correction across all contrasts x outcomes.

Usage: PYTHONPATH=src .venv/bin/python analysis/e1e3_paired.py
"""
import glob
import itertools
import json
import random
from pathlib import Path

RUNS = Path(__file__).resolve().parent.parent / "runs"
CONTRASTS = [  # (label, trained series glob, untrained series glob)
    ("E1 familiar personas, learner A", "e1-c2a-training", "e1-c0-training*"),
    ("E3 held-out personas, learner A", "e3-c2a-heldout", "e3-c0-heldout"),
    ("E3 held-out personas, learner B", "e3-c2b-heldout", "e3-c0-heldout"),
    ("Training (learning) A vs C0", "insight-c2-a", "insight-c0"),
    ("Training (learning) B vs C0-b", "insight-c2-b", "insight-c0-b"),
]
USABLE = ("finished", "excluded_defaulted_actions")


def games(pattern):
    out = {}
    for f in glob.glob(str(RUNS / "training" / pattern / "codex" / "one_mafia" / "*" / "progress.jsonl")):
        for row in map(json.loads, open(f)):
            if row["state"] in USABLE:
                out[row["seed"]] = row
    return out


def outcomes(row):
    events = [json.loads(line) for line in open(RUNS / "games" / f"{row['game_id']}.jsonl")]
    started = next(e for e in events if e["type"] == "game_started")
    learner = next(p for p, seat in started["seats"].items() if seat == "seat_1")  # one_mafia learner seat
    died = next((e["day"] for e in events if e["type"] == "player_eliminated" and e["player_id"] == learner), None)
    days = row["days"]
    town_acc = row["town_votes_for_mafia"] / row["town_votes_cast"] if row["town_votes_cast"] else 0.0
    return {"mafia_win": float(row["winner"] == "mafia"), "town_accuracy": town_acc,
            "learner_survival": (int(died) if died is not None else days) / days}


def sign_flip_p(diffs):
    """Exact two-sided sign-flip (permutation) test on paired differences."""
    observed = abs(sum(diffs))
    count = total = 0
    for signs in itertools.product((1, -1), repeat=len(diffs)):
        total += 1
        count += abs(sum(s * d for s, d in zip(signs, diffs))) >= observed - 1e-12
    return count / total


def bootstrap_ci(diffs, draws=10000, seed=0):
    rng = random.Random(seed)
    means = sorted(sum(rng.choice(diffs) for _ in diffs) / len(diffs) for _ in range(draws))
    return means[int(0.025 * draws)], means[int(0.975 * draws) - 1]


def holm(pvalues):
    order = sorted(range(len(pvalues)), key=pvalues.__getitem__)
    adjusted, running = [0.0] * len(pvalues), 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(pvalues) - rank) * pvalues[i]))
        adjusted[i] = running
    return adjusted


def main():
    rows = []
    for label, trained, untrained in CONTRASTS:
        a, b = games(trained), games(untrained)
        seeds = sorted(set(a) & set(b))
        oa, ob = {s: outcomes(a[s]) for s in seeds}, {s: outcomes(b[s]) for s in seeds}
        for key in ("mafia_win", "town_accuracy", "learner_survival"):
            diffs = [oa[s][key] - ob[s][key] for s in seeds]
            mean_a = sum(oa[s][key] for s in seeds) / len(seeds)
            mean_b = sum(ob[s][key] for s in seeds) / len(seeds)
            lo, hi = bootstrap_ci(diffs)
            rows.append(dict(contrast=label, outcome=key, pairs=len(seeds), trained=mean_a, untrained=mean_b,
                             diff=sum(diffs) / len(diffs), ci=(lo, hi), p=sign_flip_p(diffs)))
    for row, p_holm in zip(rows, holm([r["p"] for r in rows])):
        row["p_holm"] = p_holm
    print(f"{'contrast':34} {'outcome':17} {'n':>2} {'trained':>8} {'C0':>6} {'diff':>6}  {'95% CI':>15} {'p':>6} {'p_holm':>7}")
    for r in rows:
        print(f"{r['contrast']:34} {r['outcome']:17} {r['pairs']:2} {r['trained']:8.2f} {r['untrained']:6.2f} "
              f"{r['diff']:+6.2f}  [{r['ci'][0]:+.2f},{r['ci'][1]:+.2f}] {r['p']:6.3f} {r['p_holm']:7.3f}")
    out = RUNS / "analysis" / "e1e3_paired.json"
    out.write_text(json.dumps(rows, indent=2))
    print(f"\nSaved {out}")


if __name__ == "__main__":
    main()
