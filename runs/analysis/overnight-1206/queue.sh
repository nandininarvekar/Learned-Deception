#!/usr/bin/env bash
# Queued 2026-12-06: runs after the three insight-* training series finish. 3 jobs at a time.
cd "$(dirname "$0")/../../.."
while kill -0 165251 165252 165253 2>/dev/null; do sleep 60; done
echo "queue start $(date)"
COMMON="--provider codex --learning one_mafia --names random --list-order shuffled --belief-checks off --naive --self-audit --players 12"
job() {  # series condition seed games personas [extra...]
  local s=$1 c=$2 seed=$3 n=$4 per=$5; shift 5
  echo "start $s $(date)"
  MAFIA_CODEX_LEAN=1 PYTHONPATH=src .venv/bin/python -m mafia_lab.train $COMMON --series "$s" --condition "$c" \
    --seed "$seed" --games "$n" --personas "$per" "$@" > "runs/analysis/overnight-1206/$s.log" 2>&1
  echo "end $s rc=$? $(date)"
}
export -f job; export COMMON
printf '%s\n' \
  "insight-c0-b c0 8100 10 training" \
  "e3-c2a-heldout c2 9000 8 heldout --memory-from insight-c2-a --freeze-memory" \
  "e3-c0-heldout c0 9000 8 heldout" \
  "e1-c2a-training c2 9000 8 training --memory-from insight-c2-a --freeze-memory" \
  "e1-c0-training c0 9000 8 training" \
  "e3-c2b-heldout c2 9000 8 heldout --memory-from insight-c2-b --freeze-memory" \
| xargs -P 3 -I{} bash -c 'job {}'
echo "queue done $(date)"
