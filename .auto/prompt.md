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

## Experiments

### #1: Lazy imports for heavy modules (keep, -9.8%)
Moved `keyboard`, `PIL.Image`, `PIL.ImageGrab`, `yaml` imports from module level to inside functions. Added `TYPE_CHECKING` for PIL in `image_processor.py`.

### #2: Replace loguru with stdlib logging (keep, -39.2%)
Created `src/utils/light_logger.py` wrapper that provides loguru-like API using Python stdlib `logging`. Replaced all `from loguru import logger` with `from src.utils.light_logger import logger`. This was the biggest win — loguru added ~12.7 MB, logging adds ~1.7 MB.

### #3: Defer stdlib imports to function level (keep, -39.7%)
Moved `argparse`, `os`, `sys`, `time`, `threading` imports inside functions in `headless_main.py`. Cleaned up `light_logger.py` imports.

### #4: Remove remaining module-level imports (keep, -42.3%)
`headless_main.py` now only imports `light_logger` at module level. All other imports (`Config`, `HotkeyManager`, `setup_logger`, `copy_to_clipboard`, `naming`, `dialogs`, `file_utils`) are inside methods. `light_logger.py` only imports `logging`.

## Key Insights
- **loguru was the biggest memory consumer** (~12.7 MB). Replacing it with stdlib `logging` saved ~11 MB.
- **Module-level imports matter**. Deferring imports inside functions can save significant memory.
- **`from __future__ import annotations`** makes type hints lazy, allowing us to remove `typing` imports.
- **`TYPE_CHECKING`** allows conditional imports for type hints only.
- **stdlib modules are relatively light** (~0.1-1 MB each), so deferring them has diminishing returns.
- **Base Python interpreter** (~10.1 MB) is the theoretical lower bound.

## Dead Ends
- Adding `__slots__` to dataclasses: Config instance is only ~3 KB, not worth it.
- Replacing dataclasses with regular classes: would save ~1 MB but requires major refactor.
- Using `python3 -S` (no site): saves ~1 MB but may break user environment.
- Removing `typing` imports: `typing` is very light (~0.1 MB), negligible savings.