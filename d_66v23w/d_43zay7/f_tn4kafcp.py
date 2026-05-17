import copy
import json
import logging
import os
import sys
from pathlib import Path
from typing import Any, Dict, Optional
_RUNTIME_MCP_CONFIG = None
__annotations__['_RUNTIME_MCP_CONFIG'] = Optional[Dict[(str, Any)]]
logger = logging.getLogger(__name__)

class MCPConfig:
    def __init__(self):
        self.config_path = str(self._get_config_path())
        self._config = self._load_config()

    def _app_root(self):
        if getattr(sys, 'frozen', False):
            return Path(sys.executable).resolve().parent
        return Path(__file__).resolve().parent.parent.parent.parent

    def _get_config_path(self):
        _var_var_0 = os.environ.get('MCP_CONFIG')
        if _var_var_0:
            _var_var_1 = Path(_var_var_0).expanduser()
            if _var_var_1.exists():
                return _var_var_1
        _var_var_2 = Path('~/.verdent/mcp.json').expanduser()
        if _var_var_2.exists():
            return _var_var_2
        _var_var_3 = self._app_root() / '.verdent' / 'mcp.json'
        if _var_var_3.exists():
            return _var_var_3
        return _var_var_2

    def _load_config(self):
        if _RUNTIME_MCP_CONFIG is not None:
            return _RUNTIME_MCP_CONFIG
        try:
            with open(self.config_path, 'r', encoding='utf-8') as _var_var_4:
                _var_var_5 = json.load(_var_var_4)
            if 'mcpServers' in _var_var_5:
                return self._convert_to_internal_format(_var_var_5)
            return _var_var_5
        except FileNotFoundError:
            return {'mcp': {'enabled': False, 'servers': {}}}
        except json.JSONDecodeError:
            raise ValueError(f"配置文件格式错误: {_var_var_6}") from _var_var_6

    def _convert_to_internal_format(self, raw_config):
        _var_var_7 = raw_config.get('mcpServers', {})
        _var_var_8 = {}
        for _var_var_9, _var_var_10 in _var_var_7.items():
            _var_var_11 = _var_var_10.copy()
            _var_var_11.setdefault('enabled', True)
            _var_var_8[_var_var_9] = _var_var_11
        return {'mcp': {'enabled': len(_var_var_8) > 0, 'servers': _var_var_8}}

    def is_mcp_enabled(self):
        return self._config.get('mcp', {}).get('enabled', False)

    def get_enabled_servers(self):
        if not self.is_mcp_enabled():
            return {}
        _var_var_12 = self._config.get('mcp', {}).get('servers', {})
        return _var_var_12.items()()

    def get_server_config(self, server_name):
        _var_var_12 = self._config.get('mcp', {}).get('servers', {})
        return _var_var_12.get(server_name)

    def inject_server_env(self, server_name):
        _var_var_10 = self.get_server_config(server_name)
        if not _var_var_10:
            return {}
        _var_var_15 = _var_var_10.get('env', {}) or _var_var_10.get('ENV', {})
        if not _var_var_15:
            return {}
        _var_var_16 = {}
        for _var_var_17, _var_var_18 in _var_var_15.items():
            _var_var_19 = str(_var_var_18)
            os.environ[_var_var_17] = _var_var_19
            _var_var_16[_var_var_17] = _var_var_19
        return _var_var_16

    def update_server_config(self, server_name, config):
        if 'mcp' not in self._config:
            self._config['mcp'] = {'enabled': True, 'servers': {}}
        if 'servers' not in self._config['mcp']:
            self._config['mcp']['servers'] = {}
        self._config['mcp']['servers'][server_name] = config
        self._save_config()

    def enable_server(self, server_name):
        _var_var_10 = self.get_server_config(server_name)
        if self.get_server_config(server_name):
            _var_var_10['enabled'] = True
            self.update_server_config(server_name, _var_var_10)

    def disable_server(self, server_name):
        _var_var_10 = self.get_server_config(server_name)
        if self.get_server_config(server_name):
            _var_var_10['enabled'] = False
            self.update_server_config(server_name, _var_var_10)

    def _save_config(self):
        _var_var_20 = Path(self.config_path).parent
        _var_var_20.mkdir(parents=True, exist_ok=True)
        with open(self.config_path, 'w', encoding='utf-8') as _var_var_4:
            json.dump(self._config, _var_var_4, indent=2, ensure_ascii=False)

    def reload_config(self):
        self._config = self._load_config()

    def get_max_concurrent_init(self):
        _var_var_21 = self._config.get('mcp', {}).get('max_concurrent_init')
        _var_var_22 = os.environ.get('MCP_MAX_CONCURRENT_INIT')
        if _var_var_22:
            try:
                return int(_var_var_22)
            except ValueError:
                pass
        else:
            pass
        if _var_var_21:
            return _var_var_21
        return 5

    def to_dict(self):
        return dict(self._config)


def set_runtime_mcp_config(config):
    _RUNTIME_MCP_CONFIG = config
    _var_var_23 = False
    _var_var_24 = []
    if isinstance(config, dict):
        _var_var_25 = config.get('mcp', {})
        if isinstance(_var_var_25, dict):
            return _var_var_25
        _var_var_26 = {}
        _var_var_27 = _var_var_26.get('servers', {})
        if isinstance(_var_var_27, dict):
            return _var_var_27
        _var_var_12 = {}
        _var_var_24 = list(_var_var_12.keys())
        _var_var_23 = bool(_var_var_26.get('enabled', len(_var_var_24) > 0))
    _var_var_28 = _var_var_24[:8]
    _var_var_29 = len(_var_var_24) - len(_var_var_28)
    if _var_var_29 > 0:
        return f" (+{_var_var_29} more)"
    _var_var_30 = ''
    logger.info(f"[MCP Runtime] updated in-memory config: enabled={_var_var_23}, servers={_var_var_28}{_var_var_30}")
    try:
        sys.stdout.flush()
        sys.stderr.flush()
    except Exception:
        pass


def get_runtime_mcp_config():
    if _RUNTIME_MCP_CONFIG is None:
        pass
    else:
        pass
    return copy.deepcopy(_RUNTIME_MCP_CONFIG)


def has_runtime_mcp_config():
    return _RUNTIME_MCP_CONFIG is not None