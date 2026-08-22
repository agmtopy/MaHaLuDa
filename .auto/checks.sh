#!/bin/bash
set -euo pipefail

# Correctness checks: run tests, suppress success output, only show errors
cd "$(dirname "$0")/.."

# Run pytest with quiet output, only show failures
python3 -m pytest tests/ -q --tb=short 2>&1 | tail -30 || true

# Check that the module can be imported
python3 -c "import src.headless_main; print('import ok')" 2>&1 || true