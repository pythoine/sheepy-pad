#!/usr/bin/env bash
set -Eeuo pipefail

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
PROGRAM_ROOT="$(cd -- "$SCRIPT_DIR/.." && pwd -P)"
PROJECT_ROOT="$(cd -- "$PROGRAM_ROOT/.." && pwd -P)"
export PYTHONDONTWRITEBYTECODE=1

python3 "$PROGRAM_ROOT/tools/release_check.py"
(cd "$PROJECT_ROOT" && python3 -m unittest discover -s sheepy_pad/tests -v)

bash -n "$PROGRAM_ROOT/portable/run-sheepy-pad.sh"

printf 'Sheepy Pad static QA passed.\n'
