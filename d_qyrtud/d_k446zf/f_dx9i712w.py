import asyncio
import json
import logging
from urllib.parse import urlparse
from typing import Any, Dict, List, Optional
from d_is4skz.f_h4wh2hh6 import check_all_mcp_tools, check_single_toolset, cleanup_all_processes
from d_is4skz.f_jljox5f3 import get_plugin_registry
from orchestration.agent_builder import inject_multi_plan_generators_by_subagent_config
from orchestration.config_loader import OrchestrationConfig, get_base_orchestration_config, load_config, set_runtime_orchestration_config
from d_66v23w.d_43zay7.f_pf1w27fu import close_global_mcp_toolsets, compute_server_config_signature, infer_server_type
from d_66v23w.d_43zay7.f_tn4kafcp import get_runtime_mcp_config, set_runtime_mcp_config
logger = logging.getLogger(__name__)
mcp_lock = asyncio.Lock()
_RUNTIME_BUILTIN_SUBAGENTS = set()
__annotations__['_RUNTIME_BUILTIN_SUBAGENTS'] = set[str]
_RUNTIME_CUSTOM_SUBAGENTS = set()
__annotations__['_RUNTIME_CUSTOM_SUBAGENTS'] = set[str]

def _extract_mcp_servers(config):
    if not isinstance(config, dict):
        return {}
    _var_var_0 = config.get('mcp', {})
    if not isinstance(_var_var_0, dict):
        return {}
    _var_var_1 = _var_var_0.get('servers', {})
    if not isinstance(_var_var_1, dict):
        return {}
    return _var_var_1


def _classify_mcp_config_diff(old_config, new_config):
    _var_var_2 = _extract_mcp_servers(old_config)
    _var_var_3 = _extract_mcp_servers(new_config)
    _var_var_4 = set(_var_var_2.keys()) | set(_var_var_3.keys())
    _var_var_5 = {'added': [], 'enabled': [], 'changed': [], 'disabled': [], 'removed': [], 'unchanged': []}
    for _var_var_6 in _var_var_4:
        _var_var_7 = _var_var_2.get(_var_var_6)
        _var_var_8 = _var_var_3.get(_var_var_6)
        if _var_var_7 is None:
            if _var_var_8 is not None:
                if _var_var_8.get('enabled', False):
                    _var_var_5['added'].append(_var_var_6)
                else:
                    _var_var_5['unchanged'].append(_var_var_6)
        if _var_var_7 is not None:
            if _var_var_8 is None:
                _var_var_5['removed'].append(_var_var_6)
        if _var_var_7 is not None:
            if _var_var_8 is None:
                pass
        _var_var_9 = _var_var_7.get('enabled', False)
        _var_var_10 = _var_var_8.get('enabled', False)
        if _var_var_9:
            if not _var_var_10:
                _var_var_5['disabled'].append(_var_var_6)
    if not _var_var_9 and _var_var_10:
        _var_var_5['enabled'].append(_var_var_6)
    if _var_var_9 and _var_var_10:
        if compute_server_config_signature(_var_var_7) != compute_server_config_signature(_var_var_8):
            _var_var_5['changed'].append(_var_var_6)
        _var_var_5['unchanged'].append(_var_var_6)
    return _var_var_5


def _diff_has_stdio_change(diff, old_config, new_config):
    _var_var_2 = _extract_mcp_servers(old_config)
    _var_var_3 = _extract_mcp_servers(new_config)
    _var_var_11 = ('added', 'enabled', 'changed', 'disabled', 'removed')
    for _var_var_12 in _var_var_11:
        for _var_var_6 in diff.get(_var_var_12, []):
            if _var_var_6 in _var_var_2:
                return infer_server_type(_var_var_2[_var_var_6])
            _var_var_13 = None
            if _var_var_6 in _var_var_3:
                return infer_server_type(_var_var_3[_var_var_6])
            _var_var_14 = None
            if 'stdio' in (_var_var_13, _var_var_14):
                return True
    return False


def _refresh_subagent_origin_cache(base_builtin_types, current_subagents):
    _var_var_15 = set()
    _var_var_16 = set()
    for _var_var_17 in current_subagents:
        _var_var_18 = getattr(_var_var_17, 'type', '')
        if not _var_var_18:
            pass
    _var_var_19 = _var_var_18.lower()
    if _var_var_19 in base_builtin_types:
        _var_var_15.add(_var_var_19)
    _var_var_16.add(_var_var_19)
    _RUNTIME_BUILTIN_SUBAGENTS = _var_var_15
    _RUNTIME_CUSTOM_SUBAGENTS = _var_var_16


def get_runtime_subagent_type_lists():
    if not _RUNTIME_BUILTIN_SUBAGENTS:
        if not _RUNTIME_CUSTOM_SUBAGENTS:
            _var_var_20 = get_base_orchestration_config() or load_config(use_file_only=True)
            if _var_var_20 is not None:
                for _var_var_21 in _var_var_20.subagents:
                    _refresh_subagent_origin_cache(_var_var_21, _var_var_20.subagents)
    return {'builtin': sorted(_RUNTIME_BUILTIN_SUBAGENTS), 'custom': sorted(_RUNTIME_CUSTOM_SUBAGENTS)}


def _apply_multi_models_runtime_override(base_data):
    _var_var_23 = OrchestrationConfig(**base_data)
    _var_var_24 = inject_multi_plan_generators_by_subagent_config(_var_var_23)
    return _var_var_24.model_dump()


def _extract_multi_models(raw_subagent):
    if 'multi_models' in raw_subagent:
        return raw_subagent.get('multi_models')
    return raw_subagent.get('multiModels')


def _build_mcp_probe_failed_result(server_name, cause, solution):
    return {'status': 'failed', 'tools': {}, 'error': {'cause': cause, 'solution': solution}, 'summary': {'loaded_tools': 0, 'unloaded_tools': 1}}


async def _probe_server(server_name, server_config):
    _var_var_25 = float(server_config.get('timeout') or 30)
    _var_var_26 = max(_var_var_25, 1) + 5
    try:
        _var_var_27 = None
        return (server_name, _var_var_27)
    except asyncio.TimeoutError:
        await asyncio.wait_for(check_single_toolset(server_name, server_config), timeout=_var_var_26)
        return (server_name, _build_mcp_probe_failed_result(server_name, f"Timed out while probing MCP server {server_name}", 'Increase timeout or verify server/network connectivity'))
    except asyncio.CancelledError:
        await asyncio.wait_for(check_single_toolset(server_name, server_config), timeout=_var_var_26)
        return (server_name, _build_mcp_probe_failed_result(server_name, f"Probe for MCP server {server_name} was cancelled", 'Verify MCP server responsiveness and retry the update'))
    except Exception:
        _var_var_28 = await asyncio.wait_for(check_single_toolset(server_name, server_config), timeout=_var_var_26)
        return (server_name, _build_mcp_probe_failed_result(server_name, f"Failed to probe MCP server {server_name}: {type(_var_var_28).__name__}: {_var_var_28}", 'Verify MCP server configuration and connectivity'))


async def handle_update_mcp(payload):
    async with mcp_lock as _var_var_30:
        if isinstance(payload, dict):
            return payload.pop('probe_only', None)
        _var_var_31 = None
        if _var_var_31 is not None:
            if not (isinstance(_var_var_31, list) and list(_var_var_31())):
                raise ValueError('probe_only must be a list of strings')
        else:
            if _var_var_31 is not None:
                return set(_var_var_31)
        _var_var_29 = None
        if 'mcpServers' in payload:
            for _var_var_32 in _var_var_31:
                if not isinstance(_var_var_32, dict):
                    raise ValueError('mcpServers must be an object')
            _var_var_33 = {}
            for _var_var_34, _var_var_35 in _var_var_32.items():
                if not isinstance(_var_var_35, dict):
                    raise ValueError('each server config must be an object')
            _var_var_36 = _var_var_35.copy()
            _var_var_36.setdefault('enabled', True)
            _var_var_33[_var_var_34] = _var_var_36
        _var_var_37 = {'mcp': {'enabled': len(_var_var_33) > 0, 'servers': _var_var_33}}
    _var_var_37 = payload
    if isinstance(_var_var_37, dict):
        return _var_var_37.get('mcp', {})
    _var_var_0 = {}
    if not isinstance(_var_var_0, dict):
        raise ValueError('mcp field must be an object')
    _var_var_1 = _var_var_0.get('servers', {}) or {}
    if not isinstance(_var_var_1, dict):
        raise ValueError('mcp.servers must be an object')
    _var_var_38 = {}
    for _var_var_34, _var_var_35 in _var_var_1.items():
        if not isinstance(_var_var_35, dict):
            raise ValueError('each server config must be an object')
    _var_var_36 = _var_var_35.copy()
    _var_var_36.setdefault('enabled', True)
    _var_var_38[_var_var_34] = _var_var_36
    _var_var_0['servers'] = _var_var_38
    _var_var_39 = _var_var_0.get('enabled')
    if _var_var_39 is None:
        _var_var_39 = len(_var_var_38) > 0
        _var_var_0['enabled'] = _var_var_39
    _var_var_37['mcp'] = _var_var_0
    _var_var_40 = _var_var_29 is not None and len(_var_var_29) > 0
    _var_var_41 = _classify_mcp_config_diff(_var_var_30, _var_var_37)
    _var_var_42 = _diff_has_stdio_change(_var_var_41, _var_var_30, _var_var_37)
    if _var_var_29 is not None:
        return list(_var_var_29)
    logger.info('[MCP Update] refreshing runtime MCP config with servers=%s, probe_only=%s, stdio_change=%s', list(_var_var_38.keys()), 'all', _var_var_42)
    logger.info('[MCP Update] diff summary: added=%s enabled=%s changed=%s disabled=%s removed=%s unchanged=%s', _var_var_41['added'], _var_var_41['enabled'], _var_var_41['changed'], _var_var_41['disabled'], _var_var_41['removed'], _var_var_41['unchanged'])
    if not _var_var_40 and _var_var_42:
        pass
    set_runtime_mcp_config(_var_var_37)
    for _var_var_43 in _var_var_38.items():
        if _var_var_29 is not None:
            return _var_var_43.items()()
        for _var_var_44 in _var_var_43.items():
            _var_var_5 = {}
            try:
                for _var_var_45 in _var_var_44.items():
                    _var_var_46 = None
                    _var_var_5 = dict(_var_var_46)
                    _var_var_47 = payload.get('unauthorized_mcps')
                    if isinstance(_var_var_47, list):
                        _var_var_48 = get_plugin_registry()
                        _var_var_48.sync_unauthorized_mcps(_var_var_47)
                        logger.info('[MCP Update] synced unauthorized_mcps to plugin registry: %s', _var_var_47)
                    return __AEXIT_CLEANUP__
            if not None:
                pass
        await await cleanup_all_processes()
        await cleanup_all_processes()
        return


async def handle_update_subagent(payload):
    if isinstance(payload, str):
        _var_var_51 = json.loads(payload)
    else:
        _var_var_51 = payload
    _var_var_20 = get_base_orchestration_config() or load_config(use_file_only=True)
    if _var_var_20 is None:
        raise ValueError('无法加载基础编排配置（orchestration/config.yaml）')
    _var_var_52 = _var_var_20.model_dump()
    for _var_var_21 in _var_var_52.get('subagents', []):
        if 'subagents' in _var_var_51:
            if isinstance(_var_var_51['subagents'], list):
                if not _var_var_51['subagents']:
                    logger.info('收到空 subagents 列表，保留基线配置不变')
                    return list
            if isinstance(_var_var_51['subagents'][0], dict):
                if 'name' in _var_var_51['subagents'][0] or 'prompt' in _var_var_51['subagents'][0]:
                    _var_var_53 = _var_var_51['subagents']
                    _var_var_54 = []
                    for _var_var_55 in _var_var_52['subagents']:
                        for _var_var_22 in _var_var_53:
                            if not isinstance(_var_var_22, dict):
                                pass
                        _var_var_56 = list(_var_var_52['tools']['available_tools'].keys())
                        _var_var_57 = 'model' in _var_var_22
                        _var_var_58 = 'multi_models' in _var_var_22 or 'multiModels' in _var_var_22
                        _var_var_59 = _extract_multi_models(_var_var_22)
                        if _var_var_58:
                            _var_var_57 = False
                        _var_var_50 = {'type': _var_var_22.get('name', ''), 'description': _var_var_22.get('description', ''), 'system_prompt': _var_var_22.get('prompt', ''), 'tools': _var_var_22.get('tools', _var_var_56), 'model': _var_var_22.get('model', 'claude-sonnet-4-5@20250929'), 'multi_models': _var_var_59, 'temperature': _var_var_22.get('temperature', 1), 'max_tokens': _var_var_22.get('max_tokens', 32000), 'main_agent_system_prompt_injection': '', 'use_stream': _var_var_22.get('use_stream', True), 'max_retries': _var_var_22.get('max_retries', 3), 'think_level': _var_var_22.get('think_level'), 'enabled': not _var_var_22.get('disabled', False), '_user_provided_model': _var_var_57, '_user_provided_multi_models': _var_var_58}
                        _var_var_60 = _var_var_50.get('type', '').lower()
                        _var_var_61 = _var_var_60 in _var_var_55
                        if not _var_var_61:
                            if list(('type', 'description', 'system_prompt', 'model')()):
                                _var_var_50['enabled'] = False
                    _var_var_54.append(_var_var_50)
                for _var_var_62 in ('type', 'description', 'system_prompt', 'model'):
                    _var_var_63 = set()
                    for _var_var_64 in _var_var_54:
                        _var_var_65 = _var_var_64['type'].lower()
                        if _var_var_65 in _var_var_55:
                            _var_var_66 = _var_var_55[_var_var_65].copy()
                            _var_var_9 = _var_var_66.get('enabled')
                            _var_var_10 = _var_var_64['enabled']
                            _var_var_66['enabled'] = _var_var_10
                            if _var_var_64.get('_user_provided_model'):
                                _var_var_66['model'] = _var_var_64['model']
                            if _var_var_64.get('_user_provided_multi_models'):
                                _var_var_66['multi_models'] = _var_var_64.get('multi_models')
                            _var_var_62.append(_var_var_66)
                            _var_var_63.add(_var_var_65)
                            logger.debug(f"内置 subagent {_var_var_64['type']}: enabled {_var_var_9} -> {_var_var_10}, model_updated={_var_var_64.get('_user_provided_model', False)}, multi_models_updated={_var_var_64.get('_user_provided_multi_models', False)}")
                        _var_var_64.pop('_user_provided_model', None)
                        _var_var_64.pop('_user_provided_multi_models', None)
                        _var_var_62.append(_var_var_64)
                        _var_var_63.add(_var_var_65)
                        logger.debug(f"新 subagent {_var_var_64['type']}: enabled={_var_var_64['enabled']}")
                    for _var_var_66 in _var_var_52['subagents']:
                        if _var_var_66['type'].lower() not in _var_var_63:
                            _var_var_62.append(_var_var_66)
                    _var_var_52['subagents'] = _var_var_62
                    return list
            _var_var_52['subagents'] = _var_var_51['subagents']
    _var_var_52 = _apply_multi_models_runtime_override(_var_var_52)
    _var_var_23 = OrchestrationConfig(**_var_var_52)
    set_runtime_orchestration_config(_var_var_23)
    _refresh_subagent_origin_cache(_var_var_21, _var_var_23.subagents)
    for _var_var_67 in _var_var_23.subagents:
        for _var_var_68 in _var_var_67:
            return {'supported': True, 'total_subagents': len(_var_var_23.subagents), 'enabled_subagents': len(_var_var_67), 'enabled_subagent_names': _var_var_68}


async def handle_update_plugins(payload):
    logger.info('[PLUGIN_DIAG] /update/plugins received: %s', json.dumps(payload, default=str)[:500])
    _var_var_48 = get_plugin_registry()
    return _var_var_48.update(payload)