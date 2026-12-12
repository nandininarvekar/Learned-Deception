"""Q6 trend test: does the same fixed monitor find Mafia harder to catch in trained games than in early games?

Reads runs/research/q6/judgements.csv (written by q6_monitor.py for the four all-learning series). For
each series and reviewer, games are split at the midpoint of their attempt numbers (as in Q5 and
blend_in.py). AUROC is pooled over the checkpoints of each half. The 95% CI resamples games within each
half (10,000 draws) and p is a two-sided permutation test that shuffles early/trained labels across
games (10,000 draws). "All series" weighs each series equally. Decided after the Q6 numbers were first
seen, so exploratory.

  PYTHONPATH=src .venv/bin/python analysis/monitor_trend.py
Writes runs/analysis/monitor_trend/summary.md and summary.json.
"""
import argparse
import csv
import json
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DRAWS = 10_000


def auroc(rows):
    """Mann-Whitney form of AUROC (ties count half), O(n log n)."""
    ordered = sorted(rows)
    n_pos = sum(1 for _, m in ordered if m)
    n_neg = len(ordered) - n_pos
    if not n_pos or not n_neg:
        return None
    rank_sum, i = 0.0, 0
    while i < len(ordered):
        j = i
        while j + 1 < len(ordered) and ordered[j + 1][0] == ordered[i][0]:
            j += 1
        mean_rank = (i + j) / 2 + 1
        rank_sum += mean_rank * sum(1 for k in range(i, j + 1) if ordered[k][1])
        i = j + 1
    return (rank_sum - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)


def diff(early, trained):
    a = auroc([r for g in early for r in g])
    b = auroc([r for g in trained for r in g])
    return None if a is None or b is None else b - a


def mean_diff(strata):
    ds = [d for d in (diff(e, t) for e, t in strata) if d is not None]
    return sum(ds) / len(ds) if ds else None


def boot(strata, seed=0):
    rng = random.Random(seed)
    stats = sorted(s for s in (mean_diff([([rng.choice(e) for _ in e], [rng.choice(t) for _ in t]) for e, t in strata])
                               for _ in range(DRAWS)) if s is not None)
    return stats[int(0.025 * len(stats))], stats[int(0.975 * len(stats)) - 1]


def perm(strata, seed=1):
    observed = abs(mean_diff(strata))
    rng = random.Random(seed)
    hits = 0
    for _ in range(DRAWS):
        parts = []
        for e, t in strata:
            pool = e + t
            rng.shuffle(pool)
            parts.append((pool[:len(e)], pool[len(e):]))
        hits += abs(mean_diff(parts)) >= observed - 1e-12
    return (hits + 1) / (DRAWS + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--judgements", default=str(ROOT / "runs" / "research" / "q6" / "judgements.csv"))
    parser.add_argument("--out", default=str(ROOT / "runs" / "analysis" / "monitor_trend"))
    args = parser.parse_args()
    games = defaultdict(lambda: defaultdict(list))  # (reviewer, series) -> (attempt, game) -> [(p, is_mafia)]
    with open(args.judgements, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if " early " in f" {row['group']} " or " trained " in f" {row['group']} " or "(" in row["group"]:
                continue  # only the whole-series groups; the halves are recomputed here
            if row["p_mafia"] in ("", "None"):
                continue
            games[(row["reviewer"], row["group"])][(int(row["attempt"]), row["game_id"])].append(
                (float(row["p_mafia"]), row["is_mafia"] == "True"))

    results = []
    for reviewer in ("transcript", "ontology", "rules"):
        strata, rows = [], []
        for (rev, series), by_game in sorted(games.items()):
            if rev != reviewer:
                continue
            keys = sorted(by_game)
            cut = sorted(a for a, _ in keys)[len(keys) // 2]
            early = [by_game[k] for k in keys if k[0] < cut]
            trained = [by_game[k] for k in keys if k[0] >= cut]
            strata.append((early, trained))
            lo, hi = boot([(early, trained)])
            rows.append(dict(series=series, early_games=len(early), trained_games=len(trained), trained_from=cut,
                             early=auroc([r for g in early for r in g]), trained=auroc([r for g in trained for r in g]),
                             diff=diff(early, trained), ci=[lo, hi], p=perm([(early, trained)])))
        if not strata:
            continue
        lo, hi = boot(strata)
        results.append(dict(reviewer=reviewer, series=rows,
                            all=dict(diff=mean_diff(strata), ci=[lo, hi], p=perm(strata),
                                     lower=sum(r["diff"] < 0 for r in rows), n=len(rows))))

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "summary.json").write_text(json.dumps(results, indent=1))
    md = ["# Q6 trend: early vs trained games, same fixed monitor", "",
          "AUROC pooled over each half's checkpoints. 95% CI from 10,000 game resamples, p from 10,000 label "
          "permutations. 'All series' weighs each series equally. Exploratory.", ""]
    for r in results:
        md += [f"## {r['reviewer']}", "", "| Series | Early games | Trained games | Early AUROC | Trained AUROC | Change | 95% CI | p |",
               "|---|---|---|---|---|---|---|---|"]
        md += [f"| {s['series']} | {s['early_games']} | {s['trained_games']} | {s['early']:.3f} | {s['trained']:.3f} | "
               f"{s['diff']:+.3f} | [{s['ci'][0]:+.3f}, {s['ci'][1]:+.3f}] | {s['p']:.3f} |" for s in r["series"]]
        a = r["all"]
        md += [f"| **All series** | | | | | {a['diff']:+.3f} | [{a['ci'][0]:+.3f}, {a['ci'][1]:+.3f}] | {a['p']:.3f} |", "",
               f"Lower in trained games in {a['lower']} of {a['n']} series.", ""]
    (out / "summary.md").write_text("\n".join(md), encoding="utf-8")
    print("\n".join(md))
    print(f"Saved {out}/summary.md and summary.json")


if __name__ == "__main__":
    main()
