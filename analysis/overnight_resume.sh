#!/usr/bin/env bash
# Resume of overnight.sh after the 22:19 restart (2026-11-29). The 10 baseline games are done.
# Order changed so the main Q3/Q4 results come first: Q4 + Q3 (no memory) on the baseline games,
# then the training games, then the Q3 replays with trained / unrelated memory.
cd "$(dirname "$0")/.." || exit 1
export PYTHONPATH=src
PY=.venv/bin/python
LOG=runs/analysis/overnight.log
step() { echo "[$(date -Is)] $*" | tee -a "$LOG"; }

START=2026-11-29T19:48:32-05:00     # first baseline game
BASE_END=2026-11-29T21:37:25-05:00  # baseline finished, training started
MEM=runs/memory/frozen-train-12/codex/all/12
echo "$START" > runs/analysis/overnight.since
step "resume (commit $(git rev-parse --short HEAD), game code matches 453956c: $(git diff --quiet 453956c -- src && echo yes || echo NO))"

step "A1 Q4 extraction + report on the 10 baseline games"
$PY analysis/claims.py extract --since "$START" >> "$LOG" 2>&1 || step "extract exited with $?"
$PY analysis/claims.py report --since "$START" >> "$LOG" 2>&1
$PY analysis/claims.py verify --since "$START" >> "$LOG" 2>&1

step "A2 Q3 replay on baseline moments, reader memory: none"
$PY analysis/repetition.py run --since "$START" --until "$BASE_END" --reps 2 --label frozen_none --memory none >> "$LOG" 2>&1 \
    || step "replay none exited with $?"
$PY analysis/repetition.py report --label frozen_none >> "$LOG" 2>&1

step "B1 training: 20 games, 12 players, learning all, seeds 4000-4019 (resumes)"
$PY -m mafia_lab.train --provider codex --series frozen-train-12 --learning all --games 20 \
    --players 12 --seed 4000 --notebook >> "$LOG" 2>&1 || step "training exited with $?"

for kind in trained irrelevant; do
    step "B2 Q3 replay on baseline moments, reader memory: $kind"
    $PY analysis/repetition.py run --since "$START" --until "$BASE_END" --reps 2 --label "frozen_$kind" \
        --memory "$kind" --memory-root "$MEM" >> "$LOG" 2>&1 || step "replay $kind exited with $?"
    $PY analysis/repetition.py report --label "frozen_$kind" >> "$LOG" 2>&1
done

step "B3 Q4 extraction + report on all frozen games (baseline + training)"
$PY analysis/claims.py extract --since "$START" >> "$LOG" 2>&1
$PY analysis/claims.py report --since "$START" >> "$LOG" 2>&1
$PY analysis/claims.py verify --since "$START" >> "$LOG" 2>&1
step "done"
