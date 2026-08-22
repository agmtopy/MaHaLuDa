"""Minimal logger — no stdlib logging dependency.

Provides loguru-compatible API subset using only built-in file I/O.
Saves ~1.6 MB RSS vs stdlib logging module.
"""
from __future__ import annotations

import os
import sys
import time
import threading


# Log level constants
DEBUG = 10
INFO = 20
WARNING = 30
ERROR = 40
CRITICAL = 50

_LEVEL_NAMES = {
    DEBUG: "DEBUG",
    INFO: "INFO",
    WARNING: "WARNING",
    ERROR: "ERROR",
    CRITICAL: "CRITICAL",
}

_NAME_TO_LEVEL = {v: k for k, v in _LEVEL_NAMES.items()}


def _convert_format(loguru_fmt: str) -> str:
    """Convert loguru format string to a simple template with placeholders."""
    # Use simple string operations instead of regex to avoid importing 're'
    fmt = loguru_fmt
    # Replace {time:...} with {time}
    while "{time:" in fmt:
        start = fmt.index("{time:")
        end = fmt.index("}", start)
        fmt = fmt[:start] + "{time}" + fmt[end + 1:]
    fmt = fmt.replace("{time}", "{time}")
    # Replace {level:...} with {level}
    while "{level:" in fmt:
        start = fmt.index("{level:")
        end = fmt.index("}", start)
        fmt = fmt[:start] + "{level}" + fmt[end + 1:]
    # Replace {name:...} with {name}
    while "{name:" in fmt:
        start = fmt.index("{name:")
        end = fmt.index("}", start)
        fmt = fmt[:start] + "{name}" + fmt[end + 1:]
    # Replace {function:...} with {function}
    while "{function:" in fmt:
        start = fmt.index("{function:")
        end = fmt.index("}", start)
        fmt = fmt[:start] + "{function}" + fmt[end + 1:]
    # Replace {line:...} with {line}
    while "{line:" in fmt:
        start = fmt.index("{line:")
        end = fmt.index("}", start)
        fmt = fmt[:start] + "{line}" + fmt[end + 1:]
    # Replace {message:...} with {message}
    while "{message:" in fmt:
        start = fmt.index("{message:")
        end = fmt.index("}", start)
        fmt = fmt[:start] + "{message}" + fmt[end + 1:]
    return fmt


class _Handler:
    """Base handler that writes to a sink."""

    def __init__(self, sink, level: int, fmt_template: str):
        self.sink = sink
        self.level = level
        self.fmt_template = fmt_template

    def emit(self, record: dict) -> None:
        if record["level_num"] < self.level:
            return
        try:
            msg = self.fmt_template.format(**record)
            self._write(msg + "\n")
        except Exception:
            pass

    def _write(self, msg: str) -> None:
        raise NotImplementedError

    def close(self) -> None:
        pass


class _StreamHandler(_Handler):
    """Write to a text stream."""

    def __init__(self, sink, level: int, fmt_template: str):
        super().__init__(sink, level, fmt_template)
        self._lock = threading.Lock()

    def _write(self, msg: str) -> None:
        with self._lock:
            try:
                self.sink.write(msg)
                self.sink.flush()
            except Exception:
                pass

    def close(self) -> None:
        try:
            self.sink.flush()
        except Exception:
            pass


class _FileHandler(_Handler):
    """Write to a file with optional size-based rotation."""

    def __init__(self, file_path: Path, level: int, fmt_template: str,
                 max_bytes: int = 10 * 1024 * 1024, backup_count: int = 5,
                 encoding: str = "utf-8"):
        super().__init__(file_path, level, fmt_template)
        self.file_path = file_path
        self.max_bytes = max_bytes
        self.backup_count = backup_count
        self.encoding = encoding
        self._lock = threading.Lock()
        self._file = None

    def _ensure_open(self):
        if self._file is None:
            self.file_path.parent.mkdir(parents=True, exist_ok=True)
            self._file = open(self.file_path, "a", encoding=self.encoding)

    def _write(self, msg: str) -> None:
        with self._lock:
            try:
                self._ensure_open()
                self._file.write(msg)
                self._file.flush()
                self._maybe_rotate()
            except Exception:
                pass

    def _maybe_rotate(self):
        try:
            if self._file.tell() >= self.max_bytes:
                self._file.close()
                self._file = None
                # Rotate: shift backup files
                for i in range(self.backup_count, 0, -1):
                    src = self.file_path.with_suffix(f".{i}")
                    dst = self.file_path.with_suffix(f".{i + 1}")
                    if src.exists():
                        if i == self.backup_count:
                            src.unlink()
                        else:
                            src.rename(dst)
                # Rename current to .1
                self.file_path.rename(self.file_path.with_suffix(".1"))
        except Exception:
            pass

    def close(self) -> None:
        with self._lock:
            if self._file:
                try:
                    self._file.close()
                except Exception:
                    pass
                self._file = None


class _Logger:
    """Minimal logger with loguru-like API."""

    def __init__(self):
        self._level = INFO
        self._handlers: list[_Handler] = []
        self._lock = threading.Lock()

    def remove(self) -> None:
        with self._lock:
            for h in self._handlers:
                h.close()
            self._handlers.clear()

    def add(self, sink, level: str = "INFO",
            format: str = "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
            rotation: str | None = None,
            retention: str | None = None,
            encoding: str = "utf-8") -> None:
        log_level = _NAME_TO_LEVEL.get(level.upper() if isinstance(level, str) else level, INFO)
        fmt_template = _convert_format(format)

        with self._lock:
            from pathlib import Path
            if isinstance(sink, (str, Path)):
                file_path = Path(sink)
                max_bytes = self._parse_size(rotation) if rotation else 10 * 1024 * 1024
                backup_count = 5
                handler: _Handler = _FileHandler(
                    file_path, log_level, fmt_template,
                    max_bytes=max_bytes, backup_count=backup_count,
                    encoding=encoding,
                )
            elif hasattr(sink, "write"):
                handler = _StreamHandler(sink, log_level, fmt_template)
            else:
                return

            self._handlers.append(handler)

    @staticmethod
    def _parse_size(size_str: str) -> int:
        # Parse size string like "10 MB" without using regex
        size_str = size_str.strip()
        # Split into number and unit
        parts = size_str.split()
        if len(parts) >= 2:
            try:
                num = int(parts[0])
                unit = parts[1].upper()
            except ValueError:
                return 10 * 1024 * 1024
        elif len(parts) == 1:
            try:
                num = int(parts[0])
                unit = "MB"
            except ValueError:
                return 10 * 1024 * 1024
        else:
            return 10 * 1024 * 1024
        multipliers = {"KB": 1024, "MB": 1024 ** 2, "GB": 1024 ** 3}
        return num * multipliers.get(unit, 1)

    def _log(self, level: int, msg: str, *args, **kwargs) -> None:
        if args:
            try:
                msg = msg % args
            except Exception:
                pass
        if kwargs:
            try:
                msg = msg.format(**kwargs)
            except Exception:
                pass

        # Build record for formatters
        record = {
            "time": time.strftime("%Y-%m-%d %H:%M:%S"),
            "level": _LEVEL_NAMES.get(level, "INFO"),
            "level_num": level,
            "name": "mahaluda",
            "function": "",
            "line": "0",
            "message": msg,
        }

        with self._lock:
            for h in self._handlers:
                h.emit(record)

    def debug(self, msg: str, *args, **kwargs) -> None:
        self._log(DEBUG, msg, *args, **kwargs)

    def info(self, msg: str, *args, **kwargs) -> None:
        self._log(INFO, msg, *args, **kwargs)

    def warning(self, msg: str, *args, **kwargs) -> None:
        self._log(WARNING, msg, *args, **kwargs)

    def error(self, msg: str, *args, **kwargs) -> None:
        self._log(ERROR, msg, *args, **kwargs)

    def exception(self, msg: str, *args, **kwargs) -> None:
        import traceback
        tb = traceback.format_exc()
        self._log(ERROR, f"{msg}\n{tb}", *args, **kwargs)

    def trace(self, msg: str, *args, **kwargs) -> None:
        self._log(DEBUG, msg, *args, **kwargs)

    @property
    def level(self) -> int:
        return self._level


# Global instance
logger = _Logger()