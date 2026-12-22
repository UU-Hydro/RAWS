#!/usr/bin/env bash
# Build CATALOGUE/ in this clone. To update the stable catalogue, see publish.sh.
set -euo pipefail
cd "$(dirname "$0")"
pixi run python build.py
wait
pixi run python make_testcase.py


