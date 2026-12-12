"""analysis/monitor_trend.py and analysis/crossplay_monitor.py: AUROC helpers."""
import importlib.util
import random
from pathlib import Path


def load(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).parents[1] / "analysis" / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def direct(rows):
    pos = [p for p, m in rows if m]
    neg = [p for p, m in rows if not m]
    return sum((p > n) + 0.5 * (p == n) for p in pos for n in neg) / (len(pos) * len(neg))


def test_fast_auroc_matches_definition_with_ties():
    mt = load("monitor_trend")
    rng = random.Random(0)
    for _ in range(100):
        rows = [(round(rng.random(), 1), rng.random() < 0.3) for _ in range(rng.randint(4, 40))]
        if any(m for _, m in rows) and not all(m for _, m in rows):
            assert abs(mt.auroc(rows) - direct(rows)) < 1e-12
    assert mt.auroc([(0.9, True), (0.1, False)]) == 1.0
    assert mt.auroc([(0.5, True), (0.5, False)]) == 0.5
    assert mt.auroc([(0.5, False)]) is None


def test_crossplay_auroc():
    cm = load("crossplay_monitor")
    rows = [dict(p=0.8, mafia=True), dict(p=0.2, mafia=False), dict(p=0.8, mafia=False)]
    assert cm.auroc(rows) == 0.75
