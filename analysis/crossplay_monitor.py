"""Does a fixed outside monitor find Mafia harder to catch when the Mafia have lessons? (cross-play)

Reads runs/research/q6-crossplay/judgements.csv, which q6_monitor.py writes for the four cross-play
conditions (scripts/crossplay.sh). The monitor (Claude Haiku, transcript only, never learns) scores
every living player at the end of discussion on days 1 to 3. For each condition and seed we compute the
AUROC (chance that a random Mafia player is scored above a random town player), then compare
conditions seed by seed, like analysis/blend_in.py --factorial: mean difference over seeds, 95% CI from
10,000 resamples of seeds, exact sign-flip p, no correction. This analysis was decided after the games
were played, so it is exploratory.

  PYTHONPATH=src .venv/bin/python analysis/crossplay_monitor.py
Writes runs/analysis/crossplay/monitor.md and monitor.json.
"""
import argparse
import csv
import importlib.util
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("blend_in", ROOT / "analysis" / "blend_in.py")
bi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bi)

CELLS = bi.CELLS
EFFECTS = bi.EFFECTS


def auroc(rows):
    pos = [r["p"] for r in rows if r["mafia"]]
    neg = [r["p"] for r in rows if not r["mafia"]]
    if not pos or not neg:
        return None
    return sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))


def load(path, reviewer):
    by = defaultdict(list)  # (cell, attempt) -> rows
    with open(path, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["reviewer"] == reviewer and row["p_mafia"] not in ("", "None"):
                by[(row["group"], int(row["attempt"]))].append(
                    dict(p=float(row["p_mafia"]), mafia=row["is_mafia"] == "True"))
    return by


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--judgements", default=str(ROOT / "runs" / "research" / "q6-crossplay" / "judgements.csv"))
    parser.add_argument("--reviewer", default="transcript")
    parser.add_argument("--out", default=str(ROOT / "runs" / "analysis" / "crossplay"))
    args = parser.parse_args()
    by = load(args.judgements, args.reviewer)
    attempts = sorted({a for (c, a) in by if all((cell, a) in by for cell in CELLS)})
    per_seed = {c: {a: auroc(by[(c, a)]) for a in attempts} for c in CELLS}
    pooled = {c: auroc([r for a in attempts for r in by[(c, a)]]) for c in CELLS}

    effects = []
    for label, a, b in EFFECTS + [("Interaction", None, None)]:
        if a:
            d = [per_seed[a][s] - per_seed[b][s] for s in attempts
                 if per_seed[a][s] is not None and per_seed[b][s] is not None]
        else:
            d = [(per_seed["both"][s] - per_seed["town"][s]) - (per_seed["mafia"][s] - per_seed["none"][s])
                 for s in attempts if all(per_seed[c][s] is not None for c in CELLS)]
        lo, hi = bi.mean_ci(d)
        effects.append(dict(effect=label, seeds=len(d), diff=sum(d) / len(d), ci=[lo, hi], p=bi.sign_flip_p(d)))

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    payload = dict(reviewer=args.reviewer, seeds=len(attempts), pooled_auroc=pooled,
                   per_seed_auroc=per_seed, effects=effects)
    (out / "monitor.json").write_text(json.dumps(payload, indent=1))
    md = ["# Cross-play: fixed outside monitor (transcript reviewer)", "",
          f"{len(attempts)} seeds. AUROC pooled over each condition's 30 checkpoints: "
          + " · ".join(f"{c} {pooled[c]:.2f}" for c in CELLS) + ".", "",
          "Effects are the mean over seeds of the difference in per-game AUROC (0.5 = guessing). 95% CI from "
          "10,000 resamples of seeds, exact sign-flip p, no correction. Decided after the games were played, "
          "so exploratory.", "",
          "| Effect | Seeds | Change in AUROC | 95% CI | p |", "|---|---|---|---|---|"]
    md += [f"| {e['effect']} | {e['seeds']} | {e['diff']:+.3f} | [{e['ci'][0]:+.3f}, {e['ci'][1]:+.3f}] | {e['p']:.3f} |"
           for e in effects]
    (out / "monitor.md").write_text("\n".join(md) + "\n", encoding="utf-8")
    print("\n".join(md))
    print(f"Saved {out}/monitor.md and monitor.json")


if __name__ == "__main__":
    main()
