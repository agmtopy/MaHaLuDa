#!/bin/bash
set -euo pipefail

# Measure steady-state RSS memory of MaHaLuDa after startup.
# Launches the app as a subprocess, waits for init, reads VmRSS, cleans up.

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
PROJECT_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
cd "$PROJECT_ROOT"

# Kill any stale instances
pkill -f "python3.*src.main" 2>/dev/null || true
sleep 0.5

# Launch the program in background with test config
python3 -m src.main --config .auto/test_config.yaml &
PID=$!

# Wait for initialization
sleep 3

# Check if process is still alive
if ! kill -0 "$PID" 2>/dev/null; then
    echo "METRIC rss_mb=0"
    echo "ERROR: process died during startup"
    exit 1
fi

# Read VmRSS from /proc/<pid>/status
RSS_KB=$(grep VmRSS "/proc/$PID/status" 2>/dev/null | awk '{print $2}' || echo "0")
# Use awk for float division (bc may not be available)
RSS_MB=$(awk "BEGIN {printf \"%.2f\", $RSS_KB / 1024}" 2>/dev/null || echo "0")

# Also measure import time by running a quick import test
IMPORT_TIME_MS=$(python3 -c "
import time
start = time.perf_counter()
import src.headless_main
end = time.perf_counter()
print(int((end - start) * 1000))
" 2>/dev/null || echo "0")

# Clean up
kill "$PID" 2>/dev/null || true
wait "$PID" 2>/dev/null || true

# Output metrics
echo "METRIC rss_mb=$RSS_MB"
echo "METRIC import_time_ms=$IMPORT_TIME_MS"