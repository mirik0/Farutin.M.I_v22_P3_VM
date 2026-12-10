#!/bin/sh
set -eu
project_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
PYTHONPATH="$project_dir${PYTHONPATH:+:$PYTHONPATH}" \
    exec "${PYTHON:-python3}" -m src.assembler "$@"
