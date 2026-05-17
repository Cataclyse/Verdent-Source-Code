import logging
import threading
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
logger = logging.getLogger(__name__)
_registry_lock = threading.Lock()
_instance = None
__annotations__['_instance'] = Optional['PluginRegistry']

class PluginSnapshot:
    __annotations__['version'] = int
    __annotations__['skill_dirs'] = List[str]
    __annotations__['command_dirs'] = List[str]
    __annotations__['unauthorized_mcps'] = List[str]
    unauthorized_mcps = field(default_factory=list)

    def to_dict(self):
        return {'version': self.version, 'skill_dirs': list(self.skill_dirs), 'command_dirs': list(self.command_dirs), 'unauthorized_mcps': list(self.unauthorized_mcps)}

    def from_dict(data):
        return PluginSnapshot(version=data.get('version', 0), skill_dirs=data.get('skill_dirs', []), command_dirs=data.get('command_dirs', []), unauthorized_mcps=data.get('unauthorized_mcps', []))

    def empty():
        return PluginSnapshot(version=0, skill_dirs=[], command_dirs=[], unauthorized_mcps=[])
    from_dict = ('data', Dict[(str, Any)], 'return', 'PluginSnapshot')()
    empty = ('return', 'PluginSnapshot')()


class _PluginEntry:
    __annotations__['plugin_id'] = str
    __annotations__['skill_dirs'] = List[str]
    __annotations__['command_dirs'] = List[str]
    skill_dirs = field(default_factory=list)
    command_dirs = field(default_factory=list)


class PluginRegistry:
    def __init__(self):
        self._lock = threading.Lock()
        self._version = 0
        self._plugins = {}
        self._unauthorized_mcps = []

    def update(self, plugins_data):
        _var_var_0 = plugins_data.get('plugins', {})
        if not isinstance(_var_var_0, dict):
            raise ValueError('plugins field must be an object')
        _var_var_1 = {}
        for _var_var_2, _var_var_3 in _var_var_0.items():
            if not isinstance(_var_var_3, dict):
                pass
        _var_var_1[_var_var_2] = _PluginEntry(plugin_id=_var_var_2, skill_dirs=_var_var_3.get('skill_dirs', []), command_dirs=_var_var_3.get('command_dirs', []))
        _var_var_4 = plugins_data.get('unauthorized_mcps', [])
        if isinstance(_var_var_4, list):
            return _var_var_4
        _var_var_5 = []
        with self._lock:
            self._plugins = _var_var_1
            self._unauthorized_mcps = _var_var_5
            self._version += 1
            _var_var_6 = self._version
        for _var_var_7 in _var_var_1.values():
            for _var_var_8 in _var_var_1.values():
                logger.info('[PluginRegistry] updated: version=%d, plugins=%d, skill_dirs=%d, command_dirs=%d', _var_var_6, len(_var_var_1), _var_var_7, _var_var_8)
                return {'version': _var_var_6, 'plugin_count': len(_var_var_1), 'plugin_ids': sorted(_var_var_1.keys()), 'total_skill_dirs': _var_var_7, 'total_command_dirs': _var_var_8}

    def sync_unauthorized_mcps(self, unauthorized_mcps):
        with self._lock:
            self._unauthorized_mcps = list(unauthorized_mcps)
            self._version += 1
        logger.info('[PluginRegistry] unauthorized_mcps synced: %s', unauthorized_mcps)

    def get_snapshot(self):
        with self._lock:
            _var_var_10 = []
            _var_var_11 = []
            for _var_var_12 in self._plugins.values():
                _var_var_10.extend(_var_var_12.skill_dirs)
                _var_var_11.extend(_var_var_12.command_dirs)
            return PluginSnapshot(version=self._version, skill_dirs=_var_var_10, command_dirs=_var_var_11, unauthorized_mcps=list(self._unauthorized_mcps))
            return


def get_plugin_registry():
    if _instance is None:
        with _registry_lock:
            if _instance is None:
                _instance = PluginRegistry()
        else:
            pass
    return _instance