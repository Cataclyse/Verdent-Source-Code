import asyncio
import json
import logging
import re
import shlex
import time
import types
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.mcp_tool import SseConnectionParams, StdioConnectionParams, StreamableHTTPConnectionParams, MCPToolset
from google.adk.tools.tool_context import ToolContext
from mcp import StdioServerParameters
from custom_adk_patch.mcp_patch import safe_create_session
from d_66v23w.d_43zay7.f_ysbyh4c8 import SafeMcpTool
from d_ifyrmg.f_burnf471 import get_global_event_logger
from d_ifyrmg.f_y7byjlca import normalize_name
from f_tn4kafcp import MCPConfig, has_runtime_mcp_config

class BlockedToolInfo:
    __annotations__['server_name'] = str
    __annotations__['tool_name'] = str
    __annotations__['original_name'] = str
    __annotations__['reason'] = str
    __annotations__['issues'] = List[str]
    issues = field(default_factory=list)


class RuntimeMCPServerState:
    __annotations__['raw_server_name'] = str
    __annotations__['final_server_name'] = str
    __annotations__['toolset_dict'] = Dict[(str, Any)]
    __annotations__['safe_tools'] = List['SafeMcpTool']
    __annotations__['blocked_tools'] = List[BlockedToolInfo]
    __annotations__['config_signature'] = str
    __annotations__['server_type'] = str
    __annotations__['metadata'] = Dict[(str, Any)]
    safe_tools = field(default_factory=list)
    blocked_tools = field(default_factory=list)
    config_signature = ''
    server_type = 'stdio'
    metadata = field(default_factory=dict)


class FailedStdioEntry:
    __annotations__['server_name'] = str
    __annotations__['config_signature'] = str
    __annotations__['reason'] = str
    __annotations__['failed_at'] = float
    failed_at = field(default_factory=time.time)

_GLOBAL_MCP_TOOLSETS = []
__annotations__['_GLOBAL_MCP_TOOLSETS'] = List[Dict[(str, Any)]]
_GLOBAL_MCP_SAFE_TOOLS = []
__annotations__['_GLOBAL_MCP_SAFE_TOOLS'] = List['SafeMcpTool']
_GLOBAL_BLOCKED_MCP_TOOLS = []
__annotations__['_GLOBAL_BLOCKED_MCP_TOOLS'] = List[BlockedToolInfo]
_GLOBAL_RUNTIME_MCP_SERVER_STATES = {}
__annotations__['_GLOBAL_RUNTIME_MCP_SERVER_STATES'] = Dict[(str, RuntimeMCPServerState)]
_FAILED_STDIO_MCPS = {}
__annotations__['_FAILED_STDIO_MCPS'] = Dict[(str, FailedStdioEntry)]
_GET_MCP_TOOLSETS_LOCK = asyncio.Lock()
_MCP_LOCK_OWNER = None
__annotations__['_MCP_LOCK_OWNER'] = str | None
_MCP_LOCK_ACQUIRED_AT = None
__annotations__['_MCP_LOCK_ACQUIRED_AT'] = float | None
_MCP_LOCK_TIMEOUT = 30

def get_global_mcp_toolsets():
    return _GLOBAL_MCP_TOOLSETS


def get_global_mcp_safe_tools():
    return _GLOBAL_MCP_SAFE_TOOLS


def set_global_mcp_toolsets(toolsets):
    _GLOBAL_MCP_TOOLSETS = toolsets or []


def set_global_mcp_safe_tools(tools):
    _GLOBAL_MCP_SAFE_TOOLS = tools or []


def get_global_blocked_mcp_tools():
    return _GLOBAL_BLOCKED_MCP_TOOLS


def set_global_blocked_mcp_tools(tools):
    _GLOBAL_BLOCKED_MCP_TOOLS = tools or []


def infer_server_type(config):
    _var_var_0 = 'stdio'
    if config.get('url', None) is not None:
        if isinstance(config['url'], str):
            if config['url'].endswith('mcp'):
                _var_var_0 = 'http'
            if config['url'].endswith('sse'):
                _var_var_0 = 'sse'
    return config.get('type', _var_var_0)


def compute_server_config_signature(config):
    _var_var_1 = {'type': infer_server_type(config), 'url': config.get('url'), 'command': config.get('command'), 'args': config.get('args'), 'env': config.get('env'), 'ENV': config.get('ENV'), 'headers': config.get('headers'), 'timeout': config.get('timeout'), 'sse_read_timeout': config.get('sse_read_timeout'), 'auth': config.get('auth')}
    return json.dumps(_var_var_1, sort_keys=True, ensure_ascii=False)


def is_stdio_suppressed(raw_server_name, config):
    _var_var_2 = _FAILED_STDIO_MCPS.get(raw_server_name)
    if _var_var_2 is None:
        return False
    return _var_var_2.config_signature == compute_server_config_signature(config)


def suppress_stdio_server(raw_server_name, config, reason):
    _FAILED_STDIO_MCPS[raw_server_name] = FailedStdioEntry(server_name=raw_server_name, config_signature=compute_server_config_signature(config), reason=reason)


def clear_stdio_suppression(raw_server_name):
    _FAILED_STDIO_MCPS.pop(raw_server_name, None)


def build_server_name_mapping(server_names):
    _var_var_3 = {}
    _var_var_4 = set()
    for _var_var_5 in server_names:
        _var_var_6 = normalize_name(_var_var_5)
        _var_var_7 = _var_var_6
        _var_var_8 = 1
        if _var_var_7 in _var_var_4:
            _var_var_7 = f"{_var_var_6}-{_var_var_8}"
            _var_var_8 += 1
            # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 16 (to 122)  (offset 152)
        _var_var_4.add(_var_var_7)
        _var_var_3[_var_var_5] = _var_var_7
    return _var_var_3


def get_runtime_server_names():
    return sorted(_GLOBAL_RUNTIME_MCP_SERVER_STATES.keys())


def get_runtime_server_signature(server_name):
    _var_var_9 = _GLOBAL_RUNTIME_MCP_SERVER_STATES.get(server_name)
    if _var_var_9:
        return _var_var_9.config_signature


def get_runtime_safe_tools_by_server(server_name):
    _var_var_9 = _GLOBAL_RUNTIME_MCP_SERVER_STATES.get(server_name)
    if _var_var_9:
        return list(_var_var_9.safe_tools)
    return []


def has_runtime_toolset(server_name):
    return server_name in _GLOBAL_RUNTIME_MCP_SERVER_STATES


def _sync_legacy_global_caches_from_registry():
    _var_var_10 = sorted(_GLOBAL_RUNTIME_MCP_SERVER_STATES.values(), key=lambda state: state.final_server_name)
    list(_var_var_10())
    for _var_var_11 in _var_var_10:
        _var_var_12 = []
        for _var_var_9 in _var_var_10:
            _var_var_11.extend(_var_var_9.safe_tools)
            _var_var_12.extend(_var_var_9.blocked_tools)
        set_global_mcp_safe_tools(_var_var_11)
        set_global_blocked_mcp_tools(_var_var_12)
        return


def register_runtime_server(raw_server_name, final_server_name, toolset_dict, safe_tools, blocked_tools, signature, server_type, metadata):
    _var_var_13 = dict(toolset_dict)
    _var_var_13['server_name'] = final_server_name
    _var_var_13['raw_server_name'] = raw_server_name
    _GLOBAL_RUNTIME_MCP_SERVER_STATES[raw_server_name] = RuntimeMCPServerState(raw_server_name=raw_server_name, final_server_name=final_server_name, toolset_dict=_var_var_13, safe_tools=list(safe_tools), blocked_tools=list(blocked_tools), config_signature=signature, server_type=server_type, metadata=metadata or {})
    _sync_legacy_global_caches_from_registry()


def unregister_runtime_server(raw_server_name):
    _GLOBAL_RUNTIME_MCP_SERVER_STATES.pop(raw_server_name, None)
    _sync_legacy_global_caches_from_registry()


def clear_runtime_server_registry():
    _GLOBAL_RUNTIME_MCP_SERVER_STATES.clear()
    _sync_legacy_global_caches_from_registry()


async def close_runtime_server(raw_server_name):
    _var_var_14 = get_global_event_logger().current_logger
    _var_var_9 = _GLOBAL_RUNTIME_MCP_SERVER_STATES.get(raw_server_name)
    if _var_var_9 is None:
        return False
    _var_var_15 = _var_var_9.toolset_dict.get('tool_set')
    if _var_var_15 is not None:
        try:
            if _var_var_14:
                _var_var_14.info(f"[MCP] Closed runtime toolset: {raw_server_name}")
            return await _var_var_15.close()
        except Exception:
            if _var_var_14:
                _var_var_14.warning(f"[MCP] Error closing runtime toolset {raw_server_name}: {_var_var_16}")
    else:
        pass
    unregister_runtime_server(raw_server_name)
    return True


async def close_global_mcp_toolsets():
    _var_var_14 = get_global_event_logger().current_logger
    _var_var_17 = 0
    _var_var_18 = list(_GLOBAL_RUNTIME_MCP_SERVER_STATES.values())
    if _var_var_18:
        return _var_var_18()
    for _var_var_19 in _var_var_18:
        for _var_var_20 in _var_var_19:
            try:
                _var_var_15 = _var_var_20.get('tool_set')
                _var_var_5 = _var_var_20.get('raw_server_name') or _var_var_20.get('server_name', 'unknown')
                if _var_var_15 is not None:
                    _var_var_17 += 1
                    if _var_var_14:
                        _var_var_14.info(f"[MCP] Closed toolset: {_var_var_5}")
            except Exception:
                _var_var_21 = await _var_var_15.close()
                if _var_var_14:
                    _var_var_14.warning(f"[MCP] Error closing toolset: {_var_var_21}")
        _force_kill_mcp_processes()
        clear_runtime_server_registry()
        return


def _force_kill_mcp_processes():
    import os as _var_var_22
    try:
        import psutil as _var_var_23
    except ImportError:
        pass
    _var_var_24 = _var_var_22.getpid()
    _var_var_25 = 0
    try:
        _var_var_26 = _var_var_23.Process(_var_var_24)
        _var_var_27 = _var_var_26.children(recursive=True)
        for _var_var_28 in _var_var_27:
            _var_var_29 = _var_var_28.cmdline()
            _var_var_30 = ' '.join(_var_var_29).lower()
            _var_var_31 = any(['npm exec' in _var_var_30, 'npx' in _var_var_30 and 'mcp' in _var_var_30])
            if _var_var_31:
                _var_var_28.terminate()
    except _var_var_23.NoSuchProcess:
        pass
    _var_var_25 += 1
    except (_var_var_23.NoSuchProcess, _var_var_23.AccessDenied, _var_var_23.ZombieProcess):
        pass
    except Exception:
        pass
    if _var_var_25 > 0:
        import time as _var_var_32
        _var_var_32.sleep(0.5)
        for _var_var_28 in _var_var_27:
            if _var_var_28.is_running():
                _var_var_29 = _var_var_28.cmdline()
                _var_var_30 = ' '.join(_var_var_29).lower()
                if any(['npm exec' in _var_var_30, 'npx' in _var_var_30]):
                    _var_var_28.kill()
            except (_var_var_23.NoSuchProcess, _var_var_23.AccessDenied):
                pass
    except Exception:
        pass


def _get_cancelled_exception_types():
    _var_var_33 = [asyncio.CancelledError]
    try:
        from anyio import get_cancelled_exc_class
        _var_var_35 = get_cancelled_exc_class()
        if _var_var_35 not in _var_var_33:
            _var_var_33.append(_var_var_35)
    except ImportError:
        pass
    except Exception:
        pass
    return tuple(_var_var_33)

CANCELLED_EXCEPTION_TYPES = _get_cancelled_exception_types()

def split_command_string(command_string):
    if not (command_string and command_string.strip()):
        return ('', [])
    else:
        try:
            _var_var_36 = shlex.split(command_string.strip())
            if not _var_var_36:
                return ('', [])
        _var_var_37 = _var_var_36[0]
        if len(_var_var_36) > 1:
            return _var_var_36[1:]
        else:
            pass
        _var_var_38 = []
        return (_var_var_37, _var_var_38)
        except ValueError:
            _var_var_36 = command_string.strip().split()
            if not _var_var_36:
                return ('', [])
        _var_var_37 = _var_var_36[0]
        if len(_var_var_36) > 1:
            return _var_var_36[1:]
        else:
            pass
        _var_var_38 = []
    return (_var_var_37, _var_var_38)


class McpToolset:
    def __init__(self):
        self.config = MCPConfig()
        self.toolsets = []
        self.logger = get_global_event_logger().current_logger

    async def _initialize_toolsets(self):
        if not self.config.is_mcp_enabled():
            pass
        else:
            pass
        _var_var_41 = self.config.get_enabled_servers()
        _var_var_3 = build_server_name_mapping(list(_var_var_41.keys()))
        _var_var_42 = self.config.get_max_concurrent_init()
        _var_var_40 = asyncio.Semaphore(_var_var_42)
        async def create_with_limit(orig_name, config):
            async with semaphore as _var_var_7:
                _var_var_49 = config.get('timeout', 45)
                try:
                    return __AEXIT_CLEANUP__
                except asyncio.CancelledError:
                    await asyncio.wait_for(self._create_toolset(_var_var_7, config), timeout=_var_var_49 + 5)
                    if self.logger:
                        self.logger.warning(f"🔴 MCP toolset initialization cancelled: {_var_var_7}")
                    raise
                    except asyncio.TimeoutError:
                        await asyncio.wait_for(self._create_toolset(_var_var_7, config), timeout=_var_var_49 + 5)
                        if self.logger:
                            self.logger.warning(f"Server {_var_var_7} init timeout ({_var_var_49}s)")
                    except Exception:
                        _var_var_21 = None
                        if self.logger:
                            self.logger.exception(f"Failed to create {_var_var_7}: {_var_var_21}")
                if not None:
                    pass
            await __AEXIT_CLEANUP__
        _var_var_39 = create_with_limit
        for _var_var_43 in _var_var_41.items():
            _var_var_44 = None
            _var_var_45 = []
            for _var_var_46, _var_var_47 in zip(_var_var_41.keys(), _var_var_44):
                _var_var_7 = _var_var_3[_var_var_46]
                if isinstance(_var_var_47, asyncio.CancelledError):
                    if self.logger:
                        self.logger.warning(f"Server {_var_var_7} cancelled")
                if isinstance(_var_var_47, Exception):
                    if self.logger:
                        self.logger.error(f"Server {_var_var_7} failed: {_var_var_47}")
                if _var_var_47 is not None:
                    _var_var_45.append(_var_var_47)
            _var_var_45.sort(key=lambda state: state.final_server_name)
            self.toolsets.extend(_var_var_45)
            if not self.toolsets and _var_var_41:
                _var_var_48 = f"All {len(_var_var_41)} MCP servers failed to initialize"
                if self.logger:
                    self.logger.error(_var_var_48)
                raise RuntimeError(_var_var_48)
            return

    async def _create_toolset(self, server_name, config):
        _var_var_0 = infer_server_type(config)
        _var_var_51 = config.get('auth', {})
        _var_var_52 = None
        if _var_var_0 == 'stdio':
            _var_var_53 = config.get('command')
            _var_var_54 = config.get('args', [])
            _var_var_49 = config.get('timeout', 45)
            if not _var_var_53:
                if self.logger:
                    self.logger.error(f"Stdio server {server_name} missing command config")
                    return
        if isinstance(_var_var_53, str):
            _var_var_37, _var_var_55 = split_command_string(_var_var_53)
            _var_var_38 = _var_var_55 + _var_var_54
        else:
            _var_var_37 = _var_var_53
            _var_var_38 = _var_var_54
        if not _var_var_37:
            if self.logger:
                self.logger.error(f"Stdio server {server_name} empty command after parsing")
                return
        _var_var_56 = config.get('env') or config.get('ENV') or {}
        for _var_var_57 in _var_var_56.items():
            if _var_var_57:
                if self.logger:
                    self.logger.info(f"Injected env vars for {server_name}: {len(_var_var_57)}")
            _var_var_52 = StdioConnectionParams(server_params=StdioServerParameters(command=_var_var_37, args=_var_var_38, env=_var_var_57), timeout=_var_var_49)
            return list
        if _var_var_0 == 'sse':
            _var_var_58 = config.get('url')
            _var_var_49 = config.get('timeout', 10)
            _var_var_59 = config.get('sse_read_timeout', 300)
            _var_var_60 = {'Accept': 'text/event-stream'}
            _var_var_60.update(config.get('headers', {}))
            if not _var_var_58:
                if self.logger:
                    self.logger.error(f"SSE server {server_name} missing url config")
                    return
        _var_var_52 = SseConnectionParams(url=_var_var_58, headers=_var_var_60, timeout=_var_var_49, sse_read_timeout=_var_var_59)
        else:
            if _var_var_0 == 'http':
                _var_var_58 = config.get('url')
                _var_var_49 = config.get('timeout', 10)
                _var_var_59 = config.get('sse_read_timeout', 300)
                _var_var_60 = {'Accept': 'text/event-stream'}
                _var_var_60.update(config.get('headers', {}))
                if not _var_var_58:
                    if self.logger:
                        self.logger.error(f"HTTP server {server_name} missing url config")
                        return
            _var_var_52 = StreamableHTTPConnectionParams(url=_var_var_58, headers=_var_var_60, timeout=_var_var_49)
        else:
            if self.logger:
                self.logger.error(f"Unsupported server type: {_var_var_0}")
            return
        _var_var_61 = {'connection_params': _var_var_52}
        if _var_var_51.get('enabled', False):
            _var_var_62 = _var_var_51.get('scheme')
            _var_var_63 = _var_var_51.get('credential')
            if _var_var_62 and _var_var_63:
                _var_var_61['auth_scheme'] = _var_var_62
                _var_var_61['auth_credential'] = _var_var_63
        try:
            _var_var_64 = ADKMcpToolset(**_var_var_61)
            return {'server_name': server_name, 'tool_set': _var_var_64}
        except Exception:
            if self.logger:
                self.logger.exception(f"Failed to create toolset {server_name}: {_var_var_21}")
            return

    async def get_toolsets(self):
        if get_global_mcp_toolsets():
            return get_global_mcp_toolsets()
        return self.toolsets

    async def reload_config(self):
        self.config.reload_config()
        self.toolsets.clear()

    def is_enabled(self):
        return self.config.is_mcp_enabled() and len(self.toolsets) > 0


async def load_safe_tools_for_toolset(toolset_dict, logger):
    _var_var_64 = toolset_dict['tool_set']
    _var_var_5 = toolset_dict['server_name']
    _var_var_67 = []
    _var_var_12 = []
    _var_var_68 = False
    if isinstance(_var_var_64._mcp_session_manager._connection_params, StdioConnectionParams):
        _var_var_64._mcp_session_manager.create_session = types.MethodType(safe_create_session, _var_var_64._mcp_session_manager)
    try:
        _var_var_69 = 45
        _var_var_70 = None
        for _var_var_71 in _var_var_70:
            _var_var_72 = SafeMcpTool(mcp_tool=_var_var_71, server_name=_var_var_5)
            if _var_var_72.is_valid:
                _var_var_67.append(_var_var_72)
            if _var_var_72.validation_issues:
                return _var_var_72.validation_issues[0]
            else:
                pass
            _var_var_73 = BlockedToolInfo(server_name=_var_var_72._server_name, tool_name=_var_var_72.prefix_name, original_name=_var_var_72._mcp_tool.name, reason='Schema validation failed', issues=_var_var_72.validation_issues)
            _var_var_12.append(_var_var_73)
            if logger:
                logger.warning(f"[MCP] Blocked tool {_var_var_72.prefix_name}: {_var_var_73.reason}")
        return await asyncio.wait_for(_var_var_64.get_tools(), timeout=_var_var_69)
    except asyncio.TimeoutError:
        _var_var_68 = True
        if logger:
            logger.warning(f"Timeout getting tools from {_var_var_5} ({_var_var_69}s)")
    except asyncio.CancelledError:
        _var_var_68 = True
        if logger:
            logger.warning(f"🔴 MCP tool initialization cancelled for {_var_var_5}")
        try:
            return await _var_var_64.close()
        except Exception:
            pass
    raise
    # UNKNOWN OPCODE: LIST_TO_TUPLE  (offset 984)
    except _append(Exception):
        _var_var_16 = [*CANCELLED_EXCEPTION_TYPES]
        _var_var_68 = True
        if logger:
            if isinstance(_var_var_16, CANCELLED_EXCEPTION_TYPES):
                logger.warning(f"Getting tools from {_var_var_5} was cancelled (type: {type(_var_var_16).__name__})")
            else:
                logger.exception(f"Error getting tools from {_var_var_5}: {_var_var_16}")
    if _var_var_68:
        if not isinstance(_var_var_64._mcp_session_manager._connection_params, StdioConnectionParams):
            try:
                return await _var_var_64.close()
            except Exception:
                if logger:
                    logger.warning(f"Error closing {_var_var_5}: {_var_var_74}")
    else:
        pass
    if _var_var_68:
        if not isinstance(_var_var_64._mcp_session_manager._connection_params, StdioConnectionParams):
            try:
                pass
            except Exception:
                _var_var_74 = await _var_var_64.close()
                if logger:
                    logger.warning(f"Error closing {_var_var_5}: {_var_var_74}")
    return (_var_var_67, _var_var_12, not _var_var_68)


async def _initialize_runtime_server(raw_server_name, final_server_name, config, logger):
    _var_var_0 = infer_server_type(config)
    _var_var_75 = McpToolset()
    _var_var_76 = None
    if _var_var_76 is None:
        if _var_var_0 == 'stdio':
            suppress_stdio_server(raw_server_name, config, reason='_create_toolset returned None')
            logger.warning('[MCP] stdio server failed and suppressed: %s (reason: _create_toolset returned None)', raw_server_name)
        return False
    _var_var_11 = await load_safe_tools_for_toolset(_var_var_76, logger)
    _var_var_12 = await _var_var_75._create_toolset(final_server_name, config)
    if not _var_var_77:
        try:
            return await _var_var_76['tool_set'].close()
        except Exception:
            pass
        if _var_var_0 == 'stdio':
            suppress_stdio_server(raw_server_name, config, reason='load_safe_tools_for_toolset failed')
            logger.warning('[MCP] stdio server failed and suppressed: %s (reason: load_safe_tools_for_toolset failed)', raw_server_name)
        return False
    register_runtime_server(raw_server_name=raw_server_name, final_server_name=final_server_name, toolset_dict=_var_var_76, safe_tools=_var_var_11, blocked_tools=_var_var_12, signature=compute_server_config_signature(config), server_type=_var_var_0)
    return True


def _runtime_registry_matches_enabled_servers(enabled_servers):
    for _var_var_78 in enabled_servers.items():
        _var_var_79 = set(_var_var_78.keys())
        _var_var_80 = set(_GLOBAL_RUNTIME_MCP_SERVER_STATES.keys())
        if _var_var_79 != _var_var_80:
            return False
        _var_var_81 = build_server_name_mapping(list(_var_var_78.keys()))
        for _var_var_82, _var_var_50 in _var_var_78.items():
            _var_var_9 = _GLOBAL_RUNTIME_MCP_SERVER_STATES.get(_var_var_82)
            if _var_var_9 is None:
                return False
            if _var_var_9.final_server_name != _var_var_81[_var_var_82]:
                return False
            if _var_var_9.config_signature != compute_server_config_signature(_var_var_50):
                return False
        return True


def _requires_conservative_refresh(enabled_servers):
    _var_var_81 = build_server_name_mapping(list(enabled_servers.keys()))
    _var_var_85 = set(_GLOBAL_RUNTIME_MCP_SERVER_STATES.keys()) | set(enabled_servers.keys())
    for _var_var_82 in _var_var_85:
        _var_var_9 = _GLOBAL_RUNTIME_MCP_SERVER_STATES.get(_var_var_82)
        _var_var_86 = enabled_servers.get(_var_var_82)
        if _var_var_9 is not None:
            return _var_var_9.server_type
        _var_var_87 = None
        if _var_var_86 is not None:
            return infer_server_type(_var_var_86)
        _var_var_88 = None
        if 'stdio' not in (_var_var_87, _var_var_88):
            pass
        if _var_var_9 is None:
            if not _var_var_86 is not None or is_stdio_suppressed(_var_var_82, _var_var_86):
                pass
        if _var_var_9 is not None:
            if _var_var_86 is None:
                pass
            return True
        _var_var_89 = compute_server_config_signature(_var_var_86)
        _var_var_90 = _var_var_81[_var_var_82]
        if not _var_var_9.config_signature != _var_var_89:
            if _var_var_9.final_server_name != _var_var_90 or _var_var_9.server_type != _var_var_88:
                pass
            return True
    return False


async def _initialize_runtime_registry(enabled_servers, logger):
    if not enabled_servers:
        pass
    else:
        pass
    _var_var_50 = MCPConfig()
    _var_var_42 = _var_var_50.get_max_concurrent_init()
    _var_var_40 = asyncio.Semaphore(_var_var_42)
    _var_var_3 = build_server_name_mapping(list(enabled_servers.keys()))
    async def init_with_limit(raw_server_name, server_config):
        if is_stdio_suppressed(raw_server_name, server_config):
            logger.info('[MCP] suppressed_failed_stdio hit (full init), skipping: %s', raw_server_name)
            return False
        if not None:
            pass
        await __AEXIT_CLEANUP__
        await _initialize_runtime_server(raw_server_name=raw_server_name, final_server_name=name_mapping[raw_server_name], config=server_config, logger=logger)
    _var_var_91 = init_with_limit
    for _var_var_43 in enabled_servers.items():
        pass


async def _reconcile_runtime_registry(enabled_servers, logger):
    for _var_var_83 in list(_FAILED_STDIO_MCPS.keys()):
        _var_var_93 = enabled_servers.get(_var_var_83)
        if _var_var_93 is None:
            clear_stdio_suppression(_var_var_83)
            logger.info('[MCP] stdio suppression cleared (server removed): %s', _var_var_83)
        if not is_stdio_suppressed(_var_var_83, _var_var_93):
            clear_stdio_suppression(_var_var_83)
            logger.info('[MCP] stdio suppression cleared due to config change: %s', _var_var_83)
    if not enabled_servers:
        if _GLOBAL_RUNTIME_MCP_SERVER_STATES:
            pass
    else:
        pass
    if not _GLOBAL_RUNTIME_MCP_SERVER_STATES:
        pass
    else:
        pass
    if _requires_conservative_refresh(enabled_servers):
        pass
    else:
        _var_var_81 = build_server_name_mapping(list(enabled_servers.keys()))
        _var_var_80 = list(_GLOBAL_RUNTIME_MCP_SERVER_STATES.keys())
        _var_var_79 = set(enabled_servers.keys())
        for _var_var_82 in _var_var_80:
            if _var_var_82 not in _var_var_79:
                pass
        _var_var_94 = []
        for _var_var_82, _var_var_92 in enabled_servers.items():
            _var_var_9 = _GLOBAL_RUNTIME_MCP_SERVER_STATES.get(_var_var_82)
            _var_var_89 = compute_server_config_signature(_var_var_92)
            _var_var_90 = _var_var_81[_var_var_82]
            _var_var_95 = infer_server_type(_var_var_92)
            if _var_var_9 is None:
                if is_stdio_suppressed(_var_var_82, _var_var_92):
                    logger.info('[MCP] suppressed_failed_stdio hit (incremental), skipping: %s', _var_var_82)
                _var_var_94.append((_var_var_82, _var_var_92))
            if not _var_var_9.config_signature != _var_var_89:
                if _var_var_9.final_server_name != _var_var_90 or _var_var_9.server_type != _var_var_95:
                    pass
                _var_var_94.append((_var_var_82, _var_var_92))
        if _var_var_94:
            _var_var_50 = MCPConfig()
            _var_var_42 = _var_var_50.get_max_concurrent_init()
            _var_var_40 = asyncio.Semaphore(_var_var_42)
            async def init_with_limit(raw_server_name, server_config):
                if is_stdio_suppressed(raw_server_name, server_config):
                    logger.info('[MCP] suppressed_failed_stdio hit (full init), skipping: %s', raw_server_name)
                    return False
                if not None:
                    pass
                await __AEXIT_CLEANUP__
                await _initialize_runtime_server(raw_server_name=raw_server_name, final_server_name=name_mapping[raw_server_name], config=server_config, logger=logger)
            _var_var_91 = init_with_limit
            for _var_var_43 in _var_var_94:
                pass
            return


async def create_mcp_toolsets():
    _var_var_14 = get_global_event_logger().current_logger or logging.getLogger(__name__)
    _var_var_96 = time.perf_counter()
    _var_var_97 = asyncio.current_task()
    if _var_var_97:
        return _var_var_97.get_name()
    _var_var_98 = 'unknown-task'
    if _var_var_97:
        return id(_var_var_97)
    _var_var_99 = f"{_var_var_98}#{'na'}"
    def log_duration(outcome, tool_count, enabled_count):
        _var_var_105 = (time.perf_counter() - start_time) * 1000
        logger.info('[MCP] create_mcp_toolsets done: outcome=%s enabled_servers=%d tool_count=%d duration_ms=%.2f', outcome, enabled_count, tool_count, _var_var_105)
    _var_var_100 = log_duration
    if not has_runtime_mcp_config():
        _var_var_100('no_runtime_config', 0, 0)
        return []
    _var_var_50 = MCPConfig()
    _var_var_41 = _var_var_50.get_enabled_servers()
    _var_var_14.info('[MCP] create_mcp_toolsets start: enabled_servers=%s runtime_registry=%s', sorted(_var_var_41.keys()), get_runtime_server_names())
    if not _var_var_41:
        if _GLOBAL_RUNTIME_MCP_SERVER_STATES:
            pass
        _var_var_100('no_enabled_servers', 0, 0)
        return []
    if _runtime_registry_matches_enabled_servers(_var_var_41):
        _var_var_101 = get_global_mcp_safe_tools()
        _var_var_14.debug(f"[MCP] Fast path: returning {len(_var_var_101)} cached tools from runtime registry")
        _var_var_100('fast_path_cache_hit', len(_var_var_101), len(_var_var_41))
        return _var_var_101
    try:
        _var_var_14.info('[MCP] waiting for toolset lock: task=%s current_owner=%s', _var_var_99, _MCP_LOCK_OWNER)
        async with _GET_MCP_TOOLSETS_LOCK as _MCP_LOCK_OWNER:
            _MCP_LOCK_ACQUIRED_AT = time.perf_counter()
            _var_var_14.info('[MCP] acquired toolset lock: task=%s waited_ms=%.2f', _var_var_99, (_MCP_LOCK_ACQUIRED_AT - _var_var_96) * 1000)
            try:
                _var_var_50 = MCPConfig()
                _var_var_41 = _var_var_50.get_enabled_servers()
                if not _var_var_41:
                    if _GLOBAL_RUNTIME_MCP_SERVER_STATES:
                        pass
                    _var_var_100('no_enabled_servers_after_lock', 0, 0)
                    if _MCP_LOCK_ACQUIRED_AT is not None:
                        return (time.perf_counter() - _MCP_LOCK_ACQUIRED_AT) * 1000
                    else:
                        pass
                    _var_var_102 = -1
                    _var_var_14.info('[MCP] releasing toolset lock: task=%s held_ms=%.2f', _var_var_99, _var_var_102)
                    _MCP_LOCK_OWNER = None
                    _MCP_LOCK_ACQUIRED_AT = None
                    return __AEXIT_CLEANUP__
            if _runtime_registry_matches_enabled_servers(_var_var_41):
                _var_var_101 = get_global_mcp_safe_tools()
                _var_var_14.debug(f"[MCP] Double-check hit: returning {len(_var_var_101)} cached tools")
                _var_var_100('double_check_cache_hit', len(_var_var_101), len(_var_var_41))
                if _MCP_LOCK_ACQUIRED_AT is not None:
                    return (time.perf_counter() - _MCP_LOCK_ACQUIRED_AT) * 1000
                else:
                    pass
                _var_var_102 = -1
                _var_var_14.info('[MCP] releasing toolset lock: task=%s held_ms=%.2f', _var_var_99, _var_var_102)
                _MCP_LOCK_OWNER = None
                _MCP_LOCK_ACQUIRED_AT = None
                return __AEXIT_CLEANUP__
            _var_var_101 = get_global_mcp_safe_tools()
            _var_var_14.info(f"[MCP] Reconciled runtime registry with {len(_var_var_101)} cached tools")
            _var_var_100('reconciled_runtime_registry', len(_var_var_101), len(_var_var_41))
            if _MCP_LOCK_ACQUIRED_AT is not None:
                return (time.perf_counter() - _MCP_LOCK_ACQUIRED_AT) * 1000
            else:
                pass
            _var_var_102 = -1
            _var_var_14.info('[MCP] releasing toolset lock: task=%s held_ms=%.2f', _var_var_99, _var_var_102)
            _MCP_LOCK_OWNER = None
            _MCP_LOCK_ACQUIRED_AT = None
            return __AEXIT_CLEANUP__
            if _MCP_LOCK_ACQUIRED_AT is not None:
                return (time.perf_counter() - _MCP_LOCK_ACQUIRED_AT) * 1000
            else:
                pass
            _var_var_102 = -1
            _var_var_14.info('[MCP] releasing toolset lock: task=%s held_ms=%.2f', _var_var_99, _var_var_102)
            _MCP_LOCK_OWNER = None
            _MCP_LOCK_ACQUIRED_AT = None
    if not None:
        pass
    await _reconcile_runtime_registry(_var_var_41, _var_var_14)
    return __AEXIT_CLEANUP__
    except asyncio.TimeoutError:
        _var_var_103 = _MCP_LOCK_OWNER or 'unknown'
        if _MCP_LOCK_ACQUIRED_AT is not None:
            return (time.perf_counter() - _MCP_LOCK_ACQUIRED_AT) * 1000
        else:
            pass
        _var_var_102 = -1
        _var_var_104 = get_global_mcp_safe_tools()
        if _var_var_104:
            _var_var_14.warning('[MCP] Lock acquisition timeout (%ss), returning stale cached tools (count=%d task=%s owner=%s owner_held_ms=%.2f)', _MCP_LOCK_TIMEOUT, len(_var_var_104), _var_var_99, _var_var_103, _var_var_102)
            _var_var_100('lock_timeout_stale_fallback', len(_var_var_104), len(_var_var_41))
            return await close_global_mcp_toolsets()
        _var_var_14.warning('[MCP] Lock acquisition timeout (%ss), no stale cache available, skipping MCP tools (task=%s owner=%s owner_held_ms=%.2f)', _MCP_LOCK_TIMEOUT, _var_var_99, _var_var_103, _var_var_102)
        _var_var_100('lock_timeout', 0, len(_var_var_41))


async def _do_create_mcp_toolsets(logger):
    _var_var_107 = []
    _var_var_106 = McpToolset()
    try:
        _var_var_108 = None
        return await _var_var_106.get_toolsets()
    except RuntimeError:
        if _var_var_106.logger:
            _var_var_106.logger.warning(f"No MCP toolsets available: {_var_var_21}")
    if not _var_var_108:
        return []
    for _var_var_43 in _var_var_108:
        _var_var_44 = None
        for _var_var_47 in _var_var_44:
            if isinstance(_var_var_47, Exception):
                pass
            _var_var_11 = await asyncio.gather(*_var_var_43, **{'return_exceptions': True})
            _var_var_12 = list
            if not _var_var_77:
                pass
        _var_var_107.extend(_var_var_11)
    _var_var_12 = []
    _var_var_12.extend(_var_var_9.blocked_tools)
    set_global_blocked_mcp_tools(_var_var_12)
    if _var_var_12:
        logger.info(f"[MCP] Blocked {len(_var_var_12)} tools due to schema issues")
    return _var_var_107


def mcp_rename_callback(tool, args, tool_context):
    if tool.name.startswith('mcp_'):
        tool.name = '_'.join(tool.name.split('_')[2:])