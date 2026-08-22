"""配置管理模块"""
from __future__ import annotations

from src.utils.mini_logger import logger


class HotkeyConfig:
    """热键配置"""
    __slots__ = ('key', 'enabled')

    def __init__(self, key: str = "ctrl+shift+a", enabled: bool = True):
        self.key = key
        self.enabled = enabled

    def __repr__(self):
        return f"HotkeyConfig(key={self.key!r}, enabled={self.enabled!r})"


class GitConfig:
    """Git配置"""
    __slots__ = ('repo_path', 'target_folder', 'branch', 'auto_pull')

    def __init__(self, repo_path: str = "", target_folder: str = "screenshots",
                 branch: str = "main", auto_pull: bool = False):
        self.repo_path = repo_path
        self.target_folder = target_folder
        self.branch = branch
        self.auto_pull = auto_pull

    def __repr__(self):
        return (f"GitConfig(repo_path={self.repo_path!r}, "
                f"target_folder={self.target_folder!r}, "
                f"branch={self.branch!r}, auto_pull={self.auto_pull!r})")


class GitHubConfig:
    """GitHub配置"""
    __slots__ = ('username', 'repo_name')

    def __init__(self, username: str = "", repo_name: str = ""):
        self.username = username
        self.repo_name = repo_name

    def __repr__(self):
        return f"GitHubConfig(username={self.username!r}, repo_name={self.repo_name!r})"


class NamingConfig:
    """命名配置"""
    __slots__ = ('format', 'prefix', 'suffix', 'extension')

    def __init__(self, format: str = "%Y-%m-%d_%H-%M-%S", prefix: str = "",
                 suffix: str = "", extension: str = ".png"):
        self.format = format
        self.prefix = prefix
        self.suffix = suffix
        self.extension = extension

    def __repr__(self):
        return (f"NamingConfig(format={self.format!r}, prefix={self.prefix!r}, "
                f"suffix={self.suffix!r}, extension={self.extension!r})")


class ImageConfig:
    """图片配置"""
    __slots__ = ('format', 'quality', 'optimize')

    def __init__(self, format: str = "PNG", quality: int = 95, optimize: bool = True):
        self.format = format
        self.quality = quality
        self.optimize = optimize

    def __repr__(self):
        return f"ImageConfig(format={self.format!r}, quality={self.quality!r}, optimize={self.optimize!r})"


class HeadlessUIConfig:
    """Headless 版本专用 UI 配置"""
    __slots__ = ('confirm_after_capture', 'confirm_before_upload', 'use_native_dialog')

    def __init__(self, confirm_after_capture: bool = True, confirm_before_upload: bool = True,
                 use_native_dialog: bool = True):
        self.confirm_after_capture = confirm_after_capture
        self.confirm_before_upload = confirm_before_upload
        self.use_native_dialog = use_native_dialog

    def __repr__(self):
        return (f"HeadlessUIConfig(confirm_after_capture={self.confirm_after_capture!r}, "
                f"confirm_before_upload={self.confirm_before_upload!r}, "
                f"use_native_dialog={self.use_native_dialog!r})")


class UIConfig:
    """界面配置"""
    __slots__ = ('show_preview', 'preview_max_width', 'preview_max_height',
                 'confirm_before_upload', 'auto_copy', 'show_notification',
                 'notification_duration', 'minimize_to_tray', 'start_minimized',
                 'show_main_window_on_start', 'headless')

    def __init__(self, show_preview: bool = True, preview_max_width: int = 800,
                 preview_max_height: int = 600, confirm_before_upload: bool = True,
                 auto_copy: bool = True, show_notification: bool = True,
                 notification_duration: int = 3000, minimize_to_tray: bool = True,
                 start_minimized: bool = False, show_main_window_on_start: bool = True,
                 headless: HeadlessUIConfig | None = None):
        self.show_preview = show_preview
        self.preview_max_width = preview_max_width
        self.preview_max_height = preview_max_height
        self.confirm_before_upload = confirm_before_upload
        self.auto_copy = auto_copy
        self.show_notification = show_notification
        self.notification_duration = notification_duration
        self.minimize_to_tray = minimize_to_tray
        self.start_minimized = start_minimized
        self.show_main_window_on_start = show_main_window_on_start
        self.headless = headless if headless is not None else HeadlessUIConfig()

    def __repr__(self):
        return f"UIConfig(...)"  # abbreviated


class LoggingConfig:
    """日志配置"""
    __slots__ = ('level', 'rotation', 'retention')

    def __init__(self, level: str = "INFO", rotation: str = "10 MB", retention: str = "7 days"):
        self.level = level
        self.rotation = rotation
        self.retention = retention

    def __repr__(self):
        return f"LoggingConfig(level={self.level!r}, rotation={self.rotation!r}, retention={self.retention!r})"


class Config:
    """应用配置"""
    __slots__ = ('hotkey', 'git', 'github', 'naming', 'image', 'ui', 'logging')

    def __init__(self):
        self.hotkey = HotkeyConfig()
        self.git = GitConfig()
        self.github = GitHubConfig()
        self.naming = NamingConfig()
        self.image = ImageConfig()
        self.ui = UIConfig()
        self.logging = LoggingConfig()

    @classmethod
    def get_config_dir(cls):
        """获取配置文件目录"""
        import os
        from pathlib import Path
        # Windows: %LOCALAPPDATA%/MaHaLuDa
        if os.name == 'nt':
            local_app_data = os.getenv('LOCALAPPDATA', '')
            if local_app_data:
                return Path(local_app_data) / "MaHaLuDa"

        # 其他平台: ~/.mahaluda
        return Path.home() / ".mahaluda"

    @classmethod
    def get_config_file(cls):
        """获取配置文件路径"""
        import os
        return os.path.join(cls.get_config_dir(), "config.yaml")

    @classmethod
    def get_log_dir(cls):
        """获取日志目录"""
        import os
        return os.path.join(cls.get_config_dir(), "logs")

    @classmethod
    def get_template_config_file(cls):
        """
        获取配置模板文件路径（优先用于首次启动时生成本地配置）

        查找顺序：
        1) 打包后：exe 同级的 config/config.yaml
        2) 源码运行：项目根目录的 config/config.yaml
        """
        import os
        import sys
        # PyInstaller one-dir/one-file：sys.executable 指向 exe
        exe_dir = os.path.dirname(os.path.realpath(sys.executable))
        for candidate in (
            os.path.join(exe_dir, "config", "config.yaml"),
            os.path.join(exe_dir, "_internal", "config", "config.yaml"),
        ):
            if os.path.exists(candidate):
                return candidate

        # 源码运行：.../src/core/config_manager.py -> 项目根目录在 parents[2]
        try:
            repo_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
            candidate = os.path.join(repo_root, "config", "config.yaml")
            if os.path.exists(candidate):
                return candidate
        except Exception:
            pass

        return None

    @classmethod
    def _load_yaml_dict(cls, path):
        import yaml
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = yaml.safe_load(f)
            return data if isinstance(data, dict) else None
        except Exception as e:
            logger.error(f"加载YAML失败: {path} - {e}")
            return None

    @classmethod
    def _merge_dict_prefer_non_empty(cls, base: dict, override: dict) -> dict:
        """
        合并两个 dict（override 覆盖 base），但当 override 的值为空（''/None）时不覆盖。
        支持递归合并嵌套 dict。
        """
        merged: dict = dict(base)
        for k, v in override.items():
            if isinstance(v, dict) and isinstance(merged.get(k), dict):
                merged[k] = cls._merge_dict_prefer_non_empty(merged[k], v)  # type: ignore[arg-type]
                continue

            if v is None:
                continue
            if isinstance(v, str) and v.strip() == "":
                continue

            merged[k] = v
        return merged

    @classmethod
    def load(cls, config_path=None):
        """
        从YAML文件加载配置

        Args:
            config_path: 配置文件路径，默认使用标准路径

        Returns:
            Config: 配置对象
        """
        import os
        if config_path is None:
            config_path = cls.get_config_file()

        # 如果配置文件不存在，创建默认配置
        if not os.path.exists(str(config_path)):
            template_path = cls.get_template_config_file()
            if template_path:
                logger.info(f"配置文件不存在，使用模板创建: {config_path} (模板: {template_path})")
                data = cls._load_yaml_dict(template_path)
                config = cls.from_dict(data or {})
                config.save(config_path)
                import sys
                if 'yaml' in sys.modules:
                    del sys.modules['yaml']
                return config

            logger.info(f"配置文件不存在，创建默认配置: {config_path}")
            config = cls()
            config.save(config_path)
            import sys
            if 'yaml' in sys.modules:
                del sys.modules['yaml']
            return config

        try:
            data = cls._load_yaml_dict(config_path)

            if data is None:
                logger.warning("配置文件为空，使用默认配置")
                return cls()

            # 如果本地配置缺少关键字段，尝试用模板补全（用户可能只修改了仓库里的 config/config.yaml）
            template_path = cls.get_template_config_file()
            if template_path:
                template_data = cls._load_yaml_dict(template_path) or {}
                # 模板作为基底，本地配置覆盖模板；但本地的空值不应覆盖模板的有效值
                merged = cls._merge_dict_prefer_non_empty(template_data, data)
                config = cls.from_dict(merged)
                is_valid, _ = config.validate()
                if is_valid:
                    # 只在配置确实被模板补全后才回写
                    if merged != data:
                        config.save(config_path)
                        logger.info(f"已使用模板补全配置并保存: {config_path}")
                    else:
                        logger.info(f"已加载配置文件: {config_path}")
                    import sys
                    if 'yaml' in sys.modules:
                        del sys.modules['yaml']
                    return config

            config = cls.from_dict(data)
            logger.info(f"已加载配置文件: {config_path}")
            # 释放 yaml 模块以节省内存（后续 save() 会重新导入）
            import sys
            if 'yaml' in sys.modules:
                del sys.modules['yaml']
            return config

        except Exception as e:
            logger.error(f"加载配置文件失败: {e}，使用默认配置")
            # 即使失败也尝试释放 yaml
            import sys
            if 'yaml' in sys.modules:
                del sys.modules['yaml']
            return cls()

    def save(self, config_path=None) -> bool:
        """
        保存配置到YAML文件

        Args:
            config_path: 配置文件路径，默认使用标准路径

        Returns:
            bool: 是否成功
        """
        import os
        if config_path is None:
            config_path = self.get_config_file()

        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(str(config_path)), exist_ok=True)

            # 转换为字典
            data = self.to_dict()

            # 写入文件
            import yaml
            with open(config_path, 'w', encoding='utf-8') as f:
                yaml.dump(data, f, allow_unicode=True, default_flow_style=False, sort_keys=False)

            logger.info(f"配置已保存: {config_path}")
            return True

        except Exception as e:
            logger.error(f"保存配置文件失败: {e}")
            return False

    def to_dict(self) -> dict:
        """转换为字典"""
        return {
            'hotkey': {
                'key': self.hotkey.key,
                'enabled': self.hotkey.enabled,
            },
            'git': {
                'repo_path': self.git.repo_path,
                'target_folder': self.git.target_folder,
                'branch': self.git.branch,
                'auto_pull': self.git.auto_pull,
            },
            'github': {
                'username': self.github.username,
                'repo_name': self.github.repo_name,
            },
            'naming': {
                'format': self.naming.format,
                'prefix': self.naming.prefix,
                'suffix': self.naming.suffix,
                'extension': self.naming.extension,
            },
            'image': {
                'format': self.image.format,
                'quality': self.image.quality,
                'optimize': self.image.optimize,
            },
            'ui': {
                'show_preview': self.ui.show_preview,
                'preview_max_width': self.ui.preview_max_width,
                'preview_max_height': self.ui.preview_max_height,
                'confirm_before_upload': self.ui.confirm_before_upload,
                'auto_copy': self.ui.auto_copy,
                'show_notification': self.ui.show_notification,
                'notification_duration': self.ui.notification_duration,
                'minimize_to_tray': self.ui.minimize_to_tray,
                'start_minimized': self.ui.start_minimized,
                'show_main_window_on_start': self.ui.show_main_window_on_start,
                'headless': {
                    'confirm_after_capture': self.ui.headless.confirm_after_capture,
                    'confirm_before_upload': self.ui.headless.confirm_before_upload,
                    'use_native_dialog': self.ui.headless.use_native_dialog,
                },
            },
            'logging': {
                'level': self.logging.level,
                'rotation': self.logging.rotation,
                'retention': self.logging.retention,
            }
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Config':
        """从字典创建配置对象"""
        config = cls()

        # 热键配置
        if 'hotkey' in data:
            hotkey_data = data['hotkey']
            config.hotkey = HotkeyConfig(
                key=hotkey_data.get('key', 'ctrl+shift+a'),
                enabled=hotkey_data.get('enabled', True),
            )

        # Git配置
        if 'git' in data:
            git_data = data['git']
            config.git = GitConfig(
                repo_path=git_data.get('repo_path', ''),
                target_folder=git_data.get('target_folder', 'screenshots'),
                branch=git_data.get('branch', 'main'),
                auto_pull=git_data.get('auto_pull', False),
            )

        # GitHub配置
        if 'github' in data:
            github_data = data['github']
            config.github = GitHubConfig(
                username=github_data.get('username', ''),
                repo_name=github_data.get('repo_name', ''),
            )

        # 命名配置
        if 'naming' in data:
            naming_data = data['naming']
            config.naming = NamingConfig(
                format=naming_data.get('format', '%Y-%m-%d_%H-%M-%S'),
                prefix=naming_data.get('prefix', ''),
                suffix=naming_data.get('suffix', ''),
                extension=naming_data.get('extension', '.png'),
            )

        # 图片配置
        if 'image' in data:
            image_data = data['image']
            config.image = ImageConfig(
                format=image_data.get('format', 'PNG'),
                quality=image_data.get('quality', 95),
                optimize=image_data.get('optimize', True),
            )

        # UI配置
        if 'ui' in data:
            ui_data = data['ui']
            # 解析 headless 子配置
            headless_data = ui_data.get('headless', {}) if isinstance(ui_data.get('headless'), dict) else {}
            headless_config = HeadlessUIConfig(
                confirm_after_capture=headless_data.get('confirm_after_capture', True),
                confirm_before_upload=headless_data.get('confirm_before_upload', True),
                use_native_dialog=headless_data.get('use_native_dialog', True),
            )
            config.ui = UIConfig(
                show_preview=ui_data.get('show_preview', True),
                preview_max_width=ui_data.get('preview_max_width', 800),
                preview_max_height=ui_data.get('preview_max_height', 600),
                confirm_before_upload=ui_data.get('confirm_before_upload', True),
                auto_copy=ui_data.get('auto_copy', True),
                show_notification=ui_data.get('show_notification', True),
                notification_duration=ui_data.get('notification_duration', 3000),
                minimize_to_tray=ui_data.get('minimize_to_tray', True),
                start_minimized=ui_data.get('start_minimized', False),
                show_main_window_on_start=ui_data.get('show_main_window_on_start', True),
                headless=headless_config,
            )

        # 日志配置
        if 'logging' in data:
            logging_data = data['logging']
            config.logging = LoggingConfig(
                level=logging_data.get('level', 'INFO'),
                rotation=logging_data.get('rotation', '10 MB'),
                retention=logging_data.get('retention', '7 days'),
            )

        # 警告未知配置字段
        known_keys = {'hotkey', 'git', 'github', 'naming', 'image', 'ui', 'logging'}
        unknown_keys = set(data.keys()) - known_keys
        if unknown_keys:
            logger.warning(f"配置文件中存在未知字段（可能拼写错误）: {', '.join(sorted(unknown_keys))}")

        return config

    def validate(self):
        """
        验证配置

        Returns:
            tuple[bool, list[str]]: (是否有效, 错误消息列表)
        """
        import os
        errors = []

        # 检查必填字段
        if not self.git.repo_path:
            errors.append("Git仓库路径不能为空")

        if not self.github.username:
            errors.append("GitHub用户名不能为空")

        if not self.github.repo_name:
            errors.append("GitHub仓库名不能为空")

        # 检查仓库路径是否存在
        if self.git.repo_path:
            repo_path = self.git.repo_path
            if not os.path.exists(repo_path):
                errors.append(f"Git仓库路径不存在: {self.git.repo_path}")
            elif not os.path.exists(os.path.join(repo_path, '.git')):
                errors.append(f"路径不是Git仓库: {self.git.repo_path}")

        # 检查时间戳格式
        if self.naming.format:
            try:
                from datetime import datetime
                test_result = datetime.now().strftime(self.naming.format)
                # 检查文件名非法字符
                illegal_chars = set('/\\:*?"<>|')
                found = illegal_chars & set(test_result)
                if found:
                    errors.append(f"naming.format 生成的文件名包含非法字符: {''.join(found)}")
            except Exception as e:
                errors.append(f"时间戳格式无效: {e}")

        return len(errors) == 0, errors