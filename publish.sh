#!/usr/bin/env bash
set -euo pipefail

python -m build
python -m twine check dist/*
# Upload explicitly after reviewing the artifacts:
# python -m twine upload dist/*
