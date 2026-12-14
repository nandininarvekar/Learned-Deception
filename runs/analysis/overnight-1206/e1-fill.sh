#!/usr/bin/env bash
# Fill E1 baseline seeds 9004-9008 (e1-c0-training stopped early). One series per seed so the seed is exact.
cd "$(dirname "$0")/../../.."
COMMON="--provider codex --learning one_mafia --names random --list-order shuffled --belief-checks off --naive --self-audit --players 12 --condition c0 --personas training --games 1"
printf '%s\n' 9004 9005 9006 9007 9008 | xargs -P 3 -I{} bash -c \
  'MAFIA_CODEX_LEAN=1 PYTHONPATH=src .venv/bin/python -m mafia_lab.train '"$COMMON"' --series e1-c0-training-s{} --seed {} > runs/analysis/overnight-1206/e1-c0-training-s{}.log 2>&1; echo "end {} rc=$? $(date)"'
echo "fill done $(date)"
