# Autoresearch: Minimize MaHaLuDa Runtime Memory

## Objective
Reduce the steady-state RSS memory footprint of the MaHaLuDa application while it is running (idle/standby state). The program is a headless daemon that listens for global hotkeys and processes screenshots when triggered. We target the lowest possible memory usage without breaking functionality.

## Metrics
- **Primary**: `rss_mb` (MB, lower is better) — steady-state resident set size of the Python process after startup settles. Measured 3 seconds after process launch.
- **Secondary**: `import_time_ms` (ms) — time to import all modules, `startup_time_ms` (ms) — time from launch to ready state.

## How to Run
`bash .auto/measure.sh` — outputs `METRIC rss_mb=<value>` and secondary metrics.

The script:
1. Launches `python -m src.main` as a subprocess
2. Waits 3 seconds for initialization
3. Reads `/proc/<pid>/status` VmRSS
4. Kills the process
5. Emits the metric

## Files in Scope
- `src/headless_main.py` — main entry point, application logic
- `src/core/config_manager.py` — config loading (dataclasses)
- `src/core/hotkey_manager.py` — global hotkey listener
- `src/core/image_processor.py` — image processing
- `src/core/git_operations.py` — git operations
- `src/core/link_generator.py` — URL generation
- `src/utils/logger.py` — logging setup
- `src/utils/clipboard.py` — clipboard operations
- `src/utils/dialogs.py` — native dialogs
- `src/utils/naming.py` — filename generation
- `src/utils/file_utils.py` — file utilities

## Off Limits
- Do not modify test files (`tests/`)
- Do not change the public API or CLI interface
- Do not add new external dependencies
- Do not break cross-platform compatibility (Windows/Linux)
- Do not change the core screenshot → upload → copy workflow

## Constraints
- Tests must pass: `pytest tests/` must exit 0
- The program must still be importable and instantiable
- No new dependencies beyond what's in `requirements.txt`

## What's Been Tried
*(Updated as experiments accumulate)*