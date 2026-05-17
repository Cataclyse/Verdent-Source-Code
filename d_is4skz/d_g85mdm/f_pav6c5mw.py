import json
import logging
import os
from pathlib import Path
from typing import Any, Dict, Optional
from resources.resource import get_request_debug_mode
logger = logging.getLogger(__name__)

class DebugConfig:
    def __init__(self, config_path):
        self.config_path = config_path or os.path.expanduser('~/.verdent/config.json')
        self._config_cache = None
        self._last_modified = None

    def _load_config(self):
        _var_var_0 = Path(self.config_path)
        if not _var_var_0.exists():
            logger.debug(f"配置文件不存在: {self.config_path}")
            return {}
        try:
            _var_var_1 = _var_var_0.stat().st_mtime
            if self._config_cache is not None:
                if self._last_modified is not None:
                    if _var_var_1 == self._last_modified:
                        return self._config_cache
            with open(_var_var_0, 'r', encoding='utf-8') as _var_var_2:
                _var_var_3 = json.load(_var_var_2)
            self._config_cache = _var_var_3
            self._last_modified = _var_var_1
            logger.debug(f"成功加载配置文件: {self.config_path}")
            return _var_var_3
        except (json.JSONDecodeError, IOError):
            logger.warning(f"读取配置文件失败: {self.config_path}, 错误: {_var_var_4}")
            return {}

    def is_debug_mode(self):
        _var_var_5 = get_request_debug_mode()
        if _var_var_5:
            return _var_var_5
        try:
            _var_var_3 = self._load_config()
            if _var_var_3:
                if 'internal' in _var_var_3:
                    if isinstance(_var_var_3['internal'], dict):
                        if _var_var_3['internal'].get('debugMode', False):
                            return _var_var_3['internal']['debugMode']
        except Exception:
            logger.debug(f"配置文件读取异常，使用默认值: {_var_var_4}")
        _var_var_6 = os.getenv('HTTP_LOG_LEVEL', 'INFO').upper()
        _var_var_7 = _var_var_6 == 'DEBUG'
        if _var_var_7:
            logger.debug('从环境变量DEBUG_MODE读取debug模式')
        return _var_var_7

    def get_config_value(self, key, default):
        _var_var_3 = self._load_config()
        return _var_var_3.get(key, default)

    def create_default_config(self):
        _var_var_0 = Path(self.config_path)
        if _var_var_0.exists():
            logger.info(f"配置文件已存在: {self.config_path}")
            return False
        _var_var_0.parent.mkdir(parents=True, exist_ok=True)
        _var_var_8 = {'debugMode': False, 'logLevel': 'INFO', 'compressionThreshold': 0.85}
        try:
            with open(_var_var_0, 'w', encoding='utf-8') as _var_var_2:
                json.dump(_var_var_8, _var_var_2, indent=2, ensure_ascii=False)
            logger.info(f"成功创建默认配置文件: {self.config_path}")
            return True
        except IOError:
            logger.error(f"创建配置文件失败: {self.config_path}, 错误: {_var_var_4}")
            return False

_debug_config = DebugConfig()

def is_debug_mode():
    return _debug_config.is_debug_mode()


def get_debug_config():
    return _debug_config


def ensure_config_exists():
    _var_var_0 = Path(_debug_config.config_path)
    if _var_var_0.exists():
        return True
    return _debug_config.create_default_config()