#!/usr/bin/env bash
set -euo pipefail

python -m build
python -m twine check --strict dist/*
# Production publishing is handled by GitHub Actions on master.
