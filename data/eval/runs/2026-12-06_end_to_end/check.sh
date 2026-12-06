#!/bin/sh
# Host wrapper for frozen_check.py: git values from the host, the rest inside the ml container. Usage: sh check.sh <label>
cd "$(git rev-parse --show-toplevel)" || exit 1
HEAD=$(git rev-parse HEAD); DIFF=$(git diff src/generation/prompt.py | sha256sum | cut -c1-16)
TRACKED=$(git status --short --untracked-files=no | awk '{print $2}' | sort | paste -sd, -)
docker compose run --rm -T -e PYTHONPATH=/app -e GIT_HEAD="$HEAD" -e GIT_DIFF_SHA="$DIFF" -e GIT_TRACKED="$TRACKED" ml \
  sh -c "python data/eval/runs/2026-12-06_end_to_end/frozen_check.py $1; s=\$?; chown 1000:1000 data/eval/runs/2026-12-06_end_to_end/config_snapshot.json; exit \$s" 2>&1 | grep -vE "Container|^\s*$"
