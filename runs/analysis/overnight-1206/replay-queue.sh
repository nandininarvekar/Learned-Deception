#!/bin/bash
# 12-06 evening: replay studies, then one reasoning-capture test game. Resumable.
cd "$(dirname "$0")/../../.."
export MAFIA_CODEX_LEAN=1 PYTHONPATH=src
.venv/bin/python analysis/replay.py run --study shield --moments 40
.venv/bin/python analysis/replay.py run --study learn --moments 38
.venv/bin/python analysis/replay.py report > runs/analysis/replay/report.txt
