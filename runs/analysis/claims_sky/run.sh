#!/usr/bin/env bash
cd "$(dirname "$0")/../../.." || exit 1
export PYTHONPATH=src CLAIMS_GAMES=runs/sky/games CLAIMS_OUT=runs/analysis/claims_sky
for i in 1 2 3; do .venv/bin/python analysis/claims.py extract && break; done
.venv/bin/python analysis/claims.py report
.venv/bin/python analysis/claims.py verify
echo done
