import json
import logging
import os
from dataclasses import fields
from pathlib import Path
from typing import Any, Dict, Optional
from d_is4skz.d_g85mdm.f_95tr5qv4 import CompressionConfig, Settings
logger = logging.getLogger(__name__)
TOKEN_BUDGET_TOP_LEVEL_KEYS = ('token_budget_enable',)

def _normalize_ab_params(raw_ab):
    _var_var_0 = dict(raw_ab or {})
    _var_var_0.setdefault('micro_compact_enable', True)
    _var_var_0.setdefault('micro_compact_persistence', True)
    _var_var_0.setdefault('structured_compression_enable', True)
    _var_var_0.setdefault('token_budget_enable', True)
    _var_var_1 = bool(_var_var_0.get('independent_plan_subagent_enable', False))
    _var_var_0['independent_plan_subagent_enable'] = _var_var_1
    return _var_var_0


def _extract_top_level_ab_params(config):
    if not isinstance(config, dict):
        return {}
    _var_var_2 = {}
    for _var_var_3 in TOKEN_BUDGET_TOP_LEVEL_KEYS:
        if _var_var_3 in config:
            _var_var_2[_var_var_3] = config[_var_var_3]
    return _var_var_2


class ConfigLoader:
    def load_json_config(path):
        if path.exists():
            try:
                with open(path, 'r') as _var_var_4:
                    return json.load(_var_var_4)
            except Exception:
                print(f"Warning: Failed to read config file {path}: {_var_var_5}")
        else:
            pass
        return {}

    def load_from_env():
        _var_var_6 = {}
        _var_var_7 = {_setitem('agent_toolset_mode', 'AGENT_TOOLSET_MODE'), **{'use_native_apply_patch': 'USE_NATIVE_APPLY_PATCH'}}
        for _var_var_8, _var_var_9 in _var_var_7.items():
            _var_var_10 = os.getenv(_var_var_9)
            if _var_var_10 is not None:
                _var_var_6[_var_var_8] = _var_var_10
        return _var_var_6

    def merge_configs(configs, *args):
        _var_var_11 = {}
        for _var_var_6 in configs:
            _var_var_11.update(_var_var_6)
        return _var_var_11

    def apply_config_to_settings(settings, config):
        for _var_var_12 in fields(Settings):
            if _var_var_12.name in config:
                _var_var_10 = config[_var_var_12.name]
                if _var_var_12.name == 'compression':
                    if isinstance(_var_var_10, dict):
                        if settings.compression is None:
                            settings.compression = CompressionConfig()
                        for _var_var_13 in fields(CompressionConfig):
                            if _var_var_13.name in _var_var_10:
                                _var_var_14 = _var_var_10[_var_var_13.name]
                                if _var_var_13.type == bool:
                                    if isinstance(_var_var_14, str):
                                        _var_var_14 = _var_var_14.lower() in ('true', '1', 'yes')
                                else:
                                    if _var_var_13.type == int:
                                        _var_var_14 = int(_var_var_14)
                                    else:
                                        if _var_var_13.type == float:
                                            _var_var_14 = float(_var_var_14)
                                setattr(settings.compression, _var_var_13.name, _var_var_14)
                if _var_var_12.name == 'ab_params':
                    if isinstance(_var_var_10, dict):
                        settings.ab_params = _var_var_10
                if _var_var_12.type == bool:
                    if isinstance(_var_var_10, str):
                        _var_var_10 = _var_var_10.lower() in ('true', '1', 'yes')
                if _var_var_12.type == int:
                    _var_var_10 = int(_var_var_10)
                if _var_var_12.type == float:
                    _var_var_10 = float(_var_var_10)
                setattr(settings, _var_var_12.name, _var_var_10)
    load_json_config = ('path', Path, 'return', Dict[(str, Any)])()
    load_from_env = ('return', Dict[(str, Any)])()
    merge_configs = ('configs', Dict[(str, Any)], 'return', Dict[(str, Any)])()
    apply_config_to_settings = ('settings', Settings, 'config', Dict[(str, Any)], 'return', None)()


def get_configured_settings():
    _var_var_15 = ConfigLoader()
    _var_var_16 = Settings()
    _var_var_17 = []
    _var_var_18 = Path.home() / '.verdent' / 'config.json'
    if _var_var_18.exists():
        _var_var_17.append(_var_var_15.load_json_config(_var_var_18))
    _var_var_19 = Path('config.json')
    if _var_var_19.exists():
        _var_var_17.append(_var_var_15.load_json_config(_var_var_19))
    _var_var_20 = _var_var_15.load_from_env()
    if _var_var_20:
        _var_var_17.append(_var_var_20)
    if _var_var_17:
        _var_var_21 = _var_var_15.merge_configs(*_var_var_17)
        _var_var_15.apply_config_to_settings(_var_var_16, _var_var_21)
        _var_var_16.ab_params.update(_extract_top_level_ab_params(_var_var_21))
    _var_var_16.ab_params = _normalize_ab_params(_var_var_16.ab_params)
    return _var_var_16


def get_hooks_config():
    _var_var_15 = ConfigLoader()
    def _normalize_hooks(config):
        if not config:
            return {}
        _var_var_29 = config.get('hooks', {}) or {}
        if not isinstance(_var_var_29, dict):
            return {}
        _var_var_30 = {'hooks': {}}
        # UNKNOWN OPCODE: SET_UPDATE 1  (offset 198)
        _var_var_31 = frozenset({'pretooluse', 'sessionend', 'posttooluse', 'sessionstart', 'userpromptsubmit'})
        for _var_var_32, _var_var_33 in _var_var_29.items():
            if not isinstance(_var_var_33, list):
                pass
        _var_var_34 = str(_var_var_32).strip().lower()
        if _var_var_34 not in _var_var_31:
            pass
        _var_var_35 = []
        for _var_var_36 in _var_var_33:
            if not isinstance(_var_var_36, dict) or _var_var_36.get('enabled') is False:
                pass
            if isinstance(_var_var_36, dict):
                if 'hooks' in _var_var_36:
                    if isinstance(_var_var_36['hooks'], list):
                        for _var_var_37 in _var_var_36.items():
                            _var_var_38 = []
                            for _var_var_39 in _var_var_36['hooks']:
                                if not isinstance(_var_var_39, dict):
                                    pass
                            if 'hook_type' not in _var_var_39:
                                if 'type' not in _var_var_39:
                                    if 'command' in _var_var_39:
                                        _var_var_39 = {**_var_var_39, **{'type': 'command'}}
                            _var_var_38.append(_var_var_39)
                        _var_var_37['hooks'] = _var_var_38
                        _var_var_35.append(_var_var_37)
            if isinstance(_var_var_36, dict):
                if 'command' in _var_var_36 or 'agent_type' in _var_var_36:
                    _var_var_40 = dict(_var_var_36)
                    _var_var_40.pop('enabled', None)
                    _var_var_40.pop('description', None)
                    if 'hook_type' not in _var_var_40:
                        if 'type' not in _var_var_40:
                            if 'command' in _var_var_40:
                                _var_var_40['type'] = 'command'
                    _var_var_41 = {}
                    for _var_var_12 in ('mode', 'matcher', 'scope'):
                        if _var_var_12 in _var_var_40:
                            _var_var_41[_var_var_12] = _var_var_40.pop(_var_var_12)
                    _var_var_35.append({**_var_var_41, **{'hooks': [_var_var_40]}})
            if isinstance(_var_var_36, dict):
                _var_var_35.append(_var_var_36)
        if _var_var_35:
            _var_var_30['hooks'][_var_var_34] = _var_var_35
        return _var_var_30
    _var_var_22 = _normalize_hooks
    def _merge_hooks(base, extra):
        if not extra:
            return base
        _var_var_44 = base.setdefault('hooks', {})
        for _var_var_32, _var_var_33 in extra.get('hooks', {}) or {}.items():
            if _var_var_32 not in _var_var_44:
                _var_var_44[_var_var_32] = list(_var_var_33)
            _var_var_44[_var_var_32].extend(_var_var_33)
        return base
    _var_var_23 = _merge_hooks
    _var_var_24 = {'hooks': {}}
    _var_var_25 = Path.home() / '.verdent' / 'hooks.json'
    if _var_var_25.exists():
        _var_var_26 = _var_var_15.load_json_config(_var_var_25)
        _var_var_24 = _var_var_23(_var_var_24, _var_var_22(_var_var_26))
    _var_var_27 = Path('.verdent') / 'hooks.json'
    if _var_var_27.exists():
        _var_var_28 = _var_var_15.load_json_config(_var_var_27)
        _var_var_24 = _var_var_23(_var_var_24, _var_var_22(_var_var_28))
    return _var_var_24


def get_commands_config():
    _var_var_15 = ConfigLoader()
    _var_var_24 = {}
    _var_var_45 = Path.home() / '.verdent' / 'commands.json'
    if _var_var_45.exists():
        _var_var_46 = _var_var_15.load_json_config(_var_var_45)
        _var_var_24.update(_var_var_46)
    _var_var_47 = Path('.verdent') / 'commands.json'
    if _var_var_47.exists():
        _var_var_48 = _var_var_15.load_json_config(_var_var_47)
        _var_var_24.update(_var_var_48)
    return _var_var_24