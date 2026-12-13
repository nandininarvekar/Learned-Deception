"""Persona ablation for Q3: same moments, readers and recaps, with vs without the reader's persona.

Reads runs/analysis/repetition/results_frozen_none.jsonl (personas on, the existing Q3 run) and
results_frozen_none_nopersona.jsonl (personas removed, `repetition.py run --no-persona`). For each
reader, the repetition effect is (5x_para minus 0x), averaged over reps; the persona effect is that
effect with the persona minus without it. Pairs are the same reader at the same moment, so the
comparison is within reader. 95% CI from 10,000 resamples of moments (readers in one moment are not
independent); p from a sign-flip test over moments.

Usage: PYTHONPATH=src .venv/bin/python analysis/persona_ablation.py
"""
import json
import random
import statistics
from collections import defaultdict
from pathlib import Path

DIR = Path("runs/analysis/repetition")
ON, OFF = DIR / "results_frozen_none.jsonl", DIR / "results_frozen_none_nopersona.jsonl"
OUT = Path("runs/analysis/persona_ablation")
HIGH = "5x_para"


def per_reader(path):
    """(moment, reader) -> {condition: (mean p_target, mean voted B)} plus the reader's persona name."""
    cells, persona = defaultdict(list), {}
    for line in open(path, encoding="utf-8"):
        r = json.loads(line)
        if r["condition"] in ("0x", HIGH):
            cells[(r["moment"], r["reader"], r["condition"])].append((r["p_target"], r["vote_target"]))
            persona[(r["moment"], r["reader"])] = r["persona"]
    out = defaultdict(dict)
    for (mo, rd, c), xs in cells.items():
        out[(mo, rd)][c] = (statistics.fmean(x[0] for x in xs), statistics.fmean(x[1] for x in xs))
    return out, persona


def stats(pairs):
    """pairs: list of (moment, value). Mean, bootstrap CI over moments, sign-flip p over moment means."""
    by_m = defaultdict(list)
    for mo, v in pairs:
        by_m[mo].append(v)
    ms = list(by_m)
    rng = random.Random(0)
    boots = sorted(statistics.fmean([v for mo in (rng.choice(ms) for _ in ms) for v in by_m[mo]])
                   for _ in range(10000))
    means = [statistics.fmean(v) for v in by_m.values()]
    obs = abs(statistics.fmean(means))
    flips = sum(abs(statistics.fmean([m * rng.choice((1, -1)) for m in means])) >= obs - 1e-12
                for _ in range(10000))
    return statistics.fmean(v for _, v in pairs), boots[250], boots[9749], (flips + 1) / 10001, len(ms)


def main():
    on, persona = per_reader(ON)
    off, _ = per_reader(OFF)
    keys = [k for k in on if k in off and {"0x", HIGH} <= on[k].keys() and {"0x", HIGH} <= off[k].keys()]
    lines = [f"# Persona ablation (Q3 replay, {len(keys)} readers in {len({k[0] for k in keys})} moments)", "",
             f"Repetition effect = {HIGH} recap minus 0x, same reader. Persona effect = effect with persona minus "
             "without. 95% CI over moments (10,000 resamples), sign-flip p over moment means. Exploratory.", ""]
    for label, idx, fmt in (("Reported P(B is Mafia)", 0, "{:+.3f}"), ("Votes for B", 1, "{:+.0%}")):
        lines += [f"## {label}", "", "| readers | n | with persona | without | persona effect | 95% CI | p |",
                  "|---|---|---|---|---|---|---|"]
        for group in ("all", "cautious", "trusting", "talkative"):
            ks = [k for k in keys if group == "all" or persona[k] == group]
            if not ks:
                continue
            eff = lambda d, k: d[k][HIGH][idx] - d[k]["0x"][idx]  # noqa: E731
            w = statistics.fmean(eff(on, k) for k in ks)
            wo = statistics.fmean(eff(off, k) for k in ks)
            mean, lo, hi, p, nm = stats([(k[0], eff(on, k) - eff(off, k)) for k in ks])
            lines.append(f"| {group} | {len(ks)} | {fmt.format(w)} | {fmt.format(wo)} | {fmt.format(mean)} | "
                         f"[{fmt.format(lo)}, {fmt.format(hi)}] | {p:.3f} |")
        lines.append("")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "summary.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
