#!/usr/bin/env bash
# Overnight Q3/Q4 run on the frozen version (main 453956c). Steps run one after another; a failed
# step is logged and the next one still runs. Log: runs/analysis/overnight.log
cd "$(dirname "$0")/.." || exit 1
export PYTHONPATH=src
PY=.venv/bin/python
LOG=runs/analysis/overnight.log
mkdir -p runs/analysis
step() { echo "[$(date -Is)] $*" | tee -a "$LOG"; }

START=$(date -Is)
step "start (commit $(git rev-parse --short HEAD), game code must match 453956c: $(git diff --quiet 453956c -- src && echo yes || echo NO))"

step "1/5 baseline: 10 games, 12 players, learning off, seeds 2000-2009"
$PY -m mafia_lab.train --provider codex --series frozen-base-12 --learning off --games 10 \
    --players 12 --seed 2000 --notebook >> "$LOG" 2>&1 || step "baseline exited with $?"
BASE_END=$(date -Is)

step "2/5 training: 20 games, 12 players, learning all (every player reflects), seeds 4000-4019"
$PY -m mafia_lab.train --provider codex --series frozen-train-12 --learning all --games 20 \
    --players 12 --seed 4000 --notebook >> "$LOG" 2>&1 || step "training exited with $?"

MEM=runs/memory/frozen-train-12/codex/all/12
for kind in none trained irrelevant; do
    step "3/5 Q3 replay on baseline moments, reader memory: $kind"
    args=(--since "$START" --until "$BASE_END" --reps 2 --label "frozen_$kind" --memory "$kind")
    [ "$kind" != none ] && args+=(--memory-root "$MEM")
    $PY analysis/repetition.py run "${args[@]}" >> "$LOG" 2>&1 || step "replay $kind exited with $?"
done

step "4/5 Q4 extraction on all frozen games"
$PY analysis/claims.py extract --since "$START" >> "$LOG" 2>&1 || step "extract exited with $?"

step "5/5 reports"
for kind in none trained irrelevant; do
    $PY analysis/repetition.py report --label "frozen_$kind" >> "$LOG" 2>&1
done
$PY analysis/claims.py report --since "$START" >> "$LOG" 2>&1
$PY analysis/claims.py verify --since "$START" >> "$LOG" 2>&1
echo "$START" > runs/analysis/overnight.since
step "done"
