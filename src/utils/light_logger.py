"""轻量级日志模块，使用 Python 标准库 logging 替代 loguru。

提供与 loguru 兼容的 API 子集：
- logger.info/debug/warning/error(...)
- logger.add(handler, level=..., format=..., rotation=..., retention=...)
- logger.remove()
- logger.exception(...)

格式字符串使用 loguru 风格（通过 _LoguruFormatter 转换为 logging 格式）。
"""
from __future__ import annotations

import logging
import logging.handlers
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from pathlib import Path
    from typing import Optional, TextIO


# loguru 格式占位符 -> logging 格式占位符 映射
_FORMAT_MAP = {
    "time": "%(asctime)s",
    "level": "%(levelname)s",
    "name": "%(name)s",
    "function": "%(funcName)s",
    "line": "%(line)d",
    "message": "%(message)s",
}

# 预编译的格式转换：将 loguru 格式字符串转为 logging 格式
def _convert_format(loguru_fmt: str) -> str:
    """将 loguru 格式字符串转换为 logging 格式字符串。"""
    import re

    # 处理 {time:YYYY-MM-DD HH:mm:ss} 等带格式说明符的占位符
    # 先移除冒号及后面的格式说明符（简单处理）
    fmt = loguru_fmt
    # 将 {time:...} 转为 %(asctime)s
    fmt = re.sub(r"\{time(?::[^}]+)?\}", "%(asctime)s", fmt)
    # 将 {level: <8} 等转为 %(levelname)-8s
    fmt = re.sub(r"\{level(?::[^}]+)?\}", "%(levelname)s", fmt)
    # 将 {name} 转为 %(name)s
    fmt = re.sub(r"\{name(?::[^}]+)?\}", "%(name)s", fmt)
    # 将 {function} 转为 %(funcName)s
    fmt = re.sub(r"\{function(?::[^}]+)?\}", "%(funcName)s", fmt)
    # 将 {line} 转为 %(line)d
    fmt = re.sub(r"\{line(?::[^}]+)?\}", "%(line)d", fmt)
    # 将 {message} 转为 %(message)s
    fmt = re.sub(r"\{message(?::[^}]+)?\}", "%(message)s", fmt)
    return fmt


class _LoggerWrapper:
    """包装 logging.Logger 以提供 loguru 风格的 API。"""

    def __init__(self):
        self._logger = logging.getLogger("mahaluda")
        self._handlers: list[logging.Handler] = []
        self._handler_levels: dict[logging.Handler, str] = {}

    def _get_level(self, level: str | int) -> int:
        if isinstance(level, int):
            return level
        level_map = {
            "DEBUG": logging.DEBUG,
            "INFO": logging.INFO,
            "WARNING": logging.WARNING,
            "ERROR": logging.ERROR,
            "CRITICAL": logging.CRITICAL,
        }
        return level_map.get(level.upper(), logging.INFO)

    def remove(self) -> None:
        """移除所有处理器。"""
        for h in self._handlers:
            self._logger.removeHandler(h)
        self._handlers.clear()
        self._handler_levels.clear()

    def add(
        self,
        sink,
        level: str = "INFO",
        format: str = "{time:YYYY-MM-DD HH:mm:ss} | {level: <8} | {name}:{function}:{line} - {message}",
        rotation: Optional[str] = None,
        retention: Optional[str] = None,
        encoding: str = "utf-8",
    ) -> None:
        """添加处理器。

        Args:
            sink: 输出目标（文件路径或 TextIO）
            level: 日志级别
            format: 格式字符串（loguru 风格）
            rotation: 轮转大小（如 "10 MB"）
            retention: 保留时间（如 "7 days"）
            encoding: 文件编码
        """
        log_level = self._get_level(level)
        log_format = _convert_format(format)
        formatter = logging.Formatter(log_format)

        from pathlib import Path

        if isinstance(sink, (str, Path)):
            # 文件输出
            file_path = Path(sink)
            file_path.parent.mkdir(parents=True, exist_ok=True)

            if rotation:
                # 解析 rotation 大小
                max_bytes = self._parse_size(rotation)
                handler: logging.Handler = logging.handlers.RotatingFileHandler(
                    file_path,
                    maxBytes=max_bytes,
                    backupCount=5,
                    encoding=encoding,
                )
            else:
                handler = logging.FileHandler(file_path, encoding=encoding)
        elif hasattr(sink, "write"):
            # 控制台/流输出
            handler = logging.StreamHandler(sink)
        else:
            return

        handler.setFormatter(formatter)
        handler.setLevel(log_level)
        self._logger.addHandler(handler)
        self._handlers.append(handler)

    @staticmethod
    def _parse_size(size_str: str) -> int:
        """解析如 '10 MB' 的大小字符串为字节数。"""
        import re
        match = re.match(r"(\d+)\s*(KB|MB|GB)?", size_str, re.IGNORECASE)
        if not match:
            return 10 * 1024 * 1024  # 默认 10 MB
        num = int(match.group(1))
        unit = (match.group(2) or "MB").upper()
        multipliers = {"KB": 1024, "MB": 1024**2, "GB": 1024**3}
        return num * multipliers.get(unit, 1)

    def _log(self, level: int, msg: str, *args, **kwargs) -> None:
        """记录日志。"""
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
        self._logger.log(level, msg, *args, **kwargs) if args else self._logger.log(level, msg)

    def debug(self, msg: str, *args, **kwargs) -> None:
        self._log(logging.DEBUG, msg, *args, **kwargs)

    def info(self, msg: str, *args, **kwargs) -> None:
        self._log(logging.INFO, msg, *args, **kwargs)

    def warning(self, msg: str, *args, **kwargs) -> None:
        self._log(logging.WARNING, msg, *args, **kwargs)

    def error(self, msg: str, *args, **kwargs) -> None:
        self._log(logging.ERROR, msg, *args, **kwargs)

    def exception(self, msg: str, *args, **kwargs) -> None:
        self._logger.exception(msg, *args, **kwargs)

    def trace(self, msg: str, *args, **kwargs) -> None:
        self._log(logging.DEBUG, msg, *args, **kwargs)

    @property
    def level(self) -> int:
        return self._logger.level


# 全局实例
logger = _LoggerWrapper()