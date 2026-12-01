#!/usr/bin/env bash
# List-order experiment: 8 shuffled-list games on the baseline seeds (2000-2007), same settings as
# frozen-base-12 except --list-order shuffled. Two batches run side by side to fit ~2 hours.
# Rerunning resumes each batch at its next unfinished game.
cd "$(dirname "$0")/.." || exit 1
export PYTHONPATH=src
LOG=runs/analysis/shuffled.log
run() { .venv/bin/python -m mafia_lab.train --provider codex --series "$1" --learning off --games "$2" \
        --players 12 --seed "$3" --notebook --list-order shuffled >> "$LOG" 2>&1; }
echo "[$(date -Is)] start" >> "$LOG"
run shuffled-12-a 4 2000 & run shuffled-12-b 4 2004 & wait
echo "[$(date -Is)] done" >> "$LOG"
