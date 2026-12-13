#!/usr/bin/env bash
# Create per-method venvs ON THE POD. Dry-run by default.
# Usage: setup_venvs.sh [--execute --approve-install] [ufd|bfree|ss|treering|waves ...]
# Never rents a pod, creates accounts, accepts terms, or downloads weights/data.
# pip installs are the only network use, and only with both flags.
set -euo pipefail
cd "$(dirname "$0")/.."
EXECUTE=0; APPROVE=0; METHODS=()
for arg in "$@"; do
  case "$arg" in
    --execute) EXECUTE=1 ;;
    --approve-install) APPROVE=1 ;;
    ufd|bfree|ss|treering|waves) METHODS+=("$arg") ;;
    *) echo "BLOCKED: unknown argument: $arg" >&2; exit 2 ;;
  esac
done
[ ${#METHODS[@]} -eq 0 ] && METHODS=(ufd bfree ss treering waves)
if [ "$EXECUTE" -eq 1 ] && [ "$APPROVE" -eq 0 ]; then
  echo "BLOCKED: --execute requires --approve-install (explicit approval to pip-install)." >&2; exit 2
fi
for m in "${METHODS[@]}"; do
  venv=".venv-$m"; req="requirements/requirements-$m.txt"
  echo "[$m] python3 -m venv $venv && $venv/bin/pip install -r $req"
  echo "[$m] NOTE: diff $req against the pinned official repo requirements first; record pip freeze after."
  if [ "$EXECUTE" -eq 1 ]; then
    [ -d "$venv" ] && { echo "BLOCKED: $venv already exists; refusing to reuse/overwrite." >&2; exit 2; }
    python3 -m venv "$venv"
    "$venv/bin/pip" install --upgrade pip
    "$venv/bin/pip" install -r "$req"
    "$venv/bin/pip" freeze > "results/pip-freeze-$m.txt"
    echo "[$m] done; freeze -> results/pip-freeze-$m.txt"
  fi
done
[ "$EXECUTE" -eq 0 ] && echo "DRY-RUN only. On the pod: $0 --execute --approve-install [methods...]"
