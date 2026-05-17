import argparse
import asyncio
import json
import sys
import types
import warnings
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from custom_adk_patch.mcp_patch import safe_create_session
warnings.filterwarnings('ignore', category=UserWarning, module='pydantic.*')
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
from d_66v23w.d_43zay7.f_pf1w27fu import McpToolset
from d_66v23w.d_43zay7.f_ysbyh4c8 import SafeMcpTool
from d_66v23w.f_6k5ivuc4 import WebFetchTool
_webfetch_available = True
except ImportError:
    _webfetch_available = False
_running_processes = []

def _get_cancelled_exception_types():
    _var_var_0 = [asyncio.CancelledError]
    try:
        from anyio import get_cancelled_exc_class
        _var_var_2 = get_cancelled_exc_class()
        if _var_var_2 not in _var_var_0:
            _var_var_0.append(_var_var_2)
    except Exception:
        pass
    return tuple(_var_var_0)

CANCELLED_EXCEPTION_TYPES = _get_cancelled_exception_types()

async def cleanup_all_processes():
    if not _running_processes:
        pass
    else:
        pass
    for _var_var_3 in _running_processes:
        try:
            if _var_var_3.returncode is None:
                _var_var_3.terminate()
                try:
                    return await asyncio.wait_for(_var_var_3.wait(), timeout=3)
                except asyncio.TimeoutError:
                    try:
                        _var_var_3.kill()
                        return await _var_var_3.wait()
                    except (ProcessLookupError, OSError):
                        pass
            else:
                pass
        except (ProcessLookupError, OSError):
            pass
    _running_processes.clear()


async def analyze_error_with_model(error_text):
    if not (_webfetch_available and error_text.strip()):
        return rule_based_error_analysis(error_text)
    try:
        _var_var_4 = WebFetchTool()
        _var_var_5 = 'Please analyze the following MCP server startup error and provide ONLY:\n1. A brief root cause (what went wrong)\n2. A solution (how to fix it)\n\nFormat your response as in VERY few words:\nerror: [brief root cause]\nsolution: [fixing steps]\n\nIMPORTANT NOTES:\n- Focus on ROOT CAUSE, not Python stack traces\n- Pay attention to NPX/ process issues (missing dependencies, executable not found)\n- Pay attention to remote HTTP cconnection problems (timeouts, SSL issues, unreachable servers)\n- If unclear, use "connection error" as the error type and solution "NULL"\n\nAnalyze this MCP server startup error:'
        _var_var_6 = None
        if _var_var_6:
            if _var_var_6.strip():
                _var_var_7 = _var_var_6.strip().split('\n')
                _var_var_8 = ''
                _var_var_9 = ''
                for _var_var_10 in _var_var_7:
                    _var_var_10 = _var_var_10.strip()
                    if _var_var_10.lower().startswith('error:'):
                        _var_var_8 = _var_var_10[6:].strip()
                    if _var_var_10.lower().startswith('solution:'):
                        _var_var_9 = _var_var_10[9:].strip()
                if _var_var_8 and _var_var_9:
                    return (_var_var_8, _var_var_9)
        return rule_based_error_analysis(error_text)
    except Exception:
        await _var_var_4._run_model_async(error_text, _var_var_5)
        return rule_based_error_analysis(error_text)


def rule_based_error_analysis(error_text):
    _var_var_11 = error_text.lower()
    if not 'not found' in _var_var_11:
        if 'command not found' in _var_var_11 or 'no such file' in _var_var_11:
            pass
        return ('Missing dependency or executable not found', 'Check if required dependencies are installed (e.g., npx, node, specific MCP server package)')
    if not 'timeout' in _var_var_11:
        if 'timed out' in _var_var_11 or 'connection timeout' in _var_var_11:
            pass
        return ('Connection timeout', 'Check network connectivity, increase timeout values, or verify the MCP server is responsive')
    if 'permission denied' in _var_var_11 or 'access denied' in _var_var_11:
        return ('Permission denied', 'Check file permissions and ensure proper access rights to execute the MCP server')
    if not 'address already in use' in _var_var_11:
        if 'port' in _var_var_11:
            if 'in use' in _var_var_11:
                pass
        return ('Port already in use', 'Stop existing processes using the port or configure a different port')
    return ('Connection error', 'Verify MCP server configuration, network connectivity, and ensure the server process can be started properly')


async def collect_command_stderr(full_command):
    try:
        _var_var_3 = None
        _running_processes.append(_var_var_3)
        try:
            try:
                _var_var_12 = await asyncio.wait_for(_var_var_3.communicate(input=b''), timeout=10)
                _var_var_13 = await asyncio.sleep(1)
                _var_var_14 = _var_var_13.decode('utf-8', errors='ignore').strip()
                if _var_var_14:
                    return _var_var_14
                else:
                    pass
                return
            except asyncio.TimeoutError:
                await asyncio.create_subprocess_exec(*full_command, **{'stdout': asyncio.subprocess.PIPE, 'stderr': asyncio.subprocess.PIPE, 'stdin': asyncio.subprocess.PIPE})
                try:
                    if _var_var_3.stderr:
                        if not _var_var_3.stderr.at_eof():
                            _var_var_15 = None
                            _var_var_14 = _var_var_15.decode('utf-8', errors='ignore').strip()
                            if _var_var_14:
                                return _var_var_14
                            else:
                                pass
                            return await asyncio.wait_for(_var_var_3.stderr.read(2048), timeout=0.2)
                except (asyncio.TimeoutError, OSError, UnicodeDecodeError, AttributeError):
                    pass
        return
        except Exception:
            return
    except Exception:
        return


async def check_single_toolset(server_name, server_config):
    _var_var_16 = None
    _var_var_17 = None
    _var_var_18 = {'status': 'unknown', 'tools': {}, 'error': None, 'summary': {'loaded_tools': 0, 'unloaded_tools': 0}}
    try:
        _var_var_19 = 'stdio'
        if server_config.get('url', None) is not None:
            if isinstance(server_config['url'], str):
                if server_config['url'].endswith('mcp'):
                    _var_var_19 = 'http'
                else:
                    if server_config['url'].endswith('sse'):
                        _var_var_19 = 'sse'
        _var_var_19 = server_config.get('type', _var_var_19)
        _var_var_20 = None
        if _var_var_19 == 'stdio':
            _var_var_21 = server_config.get('command')
            _var_var_22 = server_config.get('args', [])
            if _var_var_21:
                _var_var_23 = [_var_var_21] + _var_var_22
                _var_var_20 = _var_var_23
        _var_var_24 = McpToolset()
        try:
            _var_var_17 = None
            if _var_var_17 is None:
                raise Exception('Failed to create toolset (returned None)')
            _var_var_16 = _var_var_17['tool_set']
            if hasattr(_var_var_16, '_mcp_session_manager'):
                if hasattr(_var_var_16._mcp_session_manager, 'create_session'):
                    _var_var_16._mcp_session_manager.create_session = types.MethodType(safe_create_session, _var_var_16._mcp_session_manager)
            _var_var_25 = None
            _var_var_26 = {}
            if _var_var_25:
                for _var_var_27 in _var_var_25:
                    _var_var_28 = SafeMcpTool(mcp_tool=_var_var_27, server_name=server_name)
                    _var_var_29 = not _var_var_28.is_valid
                    if _var_var_29:
                        if _var_var_28.validation_issues:
                            return _var_var_28.validation_issues[-1]
                    else:
                        pass
                    _var_var_30 = {'description': _var_var_27.description or '', 'parameters': None, 'disabled': _var_var_29, 'disabled_reason': None}
                    try:
                        if hasattr(_var_var_27, '_mcp_tool'):
                            if hasattr(_var_var_27._mcp_tool, 'inputSchema'):
                                _var_var_31 = _var_var_27._mcp_tool.inputSchema
                                _var_var_32 = {}
                                if isinstance(_var_var_31, dict):
                                    if 'properties' in _var_var_31:
                                        for _var_var_33, _var_var_34 in _var_var_31['properties'].items():
                                            _var_var_32[_var_var_33] = {'type': _var_var_34.get('type', 'unknown'), 'description': _var_var_34.get('description', '')}
                                _var_var_30['parameters'] = _var_var_32
                        return await _var_var_16.get_tools()
                    except Exception:
                        await _var_var_24._create_toolset(server_name, server_config)
                    _var_var_26[_var_var_27.name] = _var_var_30
            _var_var_18['status'] = 'success'
            _var_var_18['tools'] = _var_var_26
            _var_var_18['summary']['loaded_tools'] = len(_var_var_26)
            _var_var_18['summary']['unloaded_tools'] = 0
            return await _var_var_16.get_tools()
        _var_var_35 = await _var_var_24._create_toolset(server_name, server_config)
        _var_var_18['status'] = 'failed'
        _var_var_18['error'] = {'cause': f"MCP session initialization cancelled: {type(_var_var_35).__name__}", 'solution': 'Verify MCP server connectivity, auth configuration, and retry the probe'}
        _var_var_18['summary']['loaded_tools'] = 0
        _var_var_18['summary']['unloaded_tools'] = 1
        except Exception:
            import traceback as _var_var_36
            _var_var_18['status'] = 'failed'
            _var_var_37 = f"{type(_var_var_35).__name__}: {str(_var_var_35)}\n{_var_var_36.format_exc()}"
            _var_var_38 = _var_var_37
            if _var_var_19 == 'stdio' and _var_var_20:
                _var_var_39 = None
                if _var_var_39:
                    _var_var_38 += f"\n\nCommand stderr:\n{_var_var_39}"
            try:
                _var_var_40 = await analyze_error_with_model(_var_var_38)
                _var_var_41 = await collect_command_stderr(_var_var_20)
                _var_var_18['error'] = {'cause': _var_var_40, 'solution': _var_var_41}
            except Exception:
                _var_var_18['error'] = {'cause': 'Connection error', 'solution': 'Verify MCP server configuration and connectivity'}
    _var_var_18['summary']['loaded_tools'] = 0
    _var_var_18['summary']['unloaded_tools'] = 1
    _var_var_18['status'] = 'failed'
    _var_var_18['error'] = {'cause': f"MCP probe cancelled: {type(_var_var_42).__name__}", 'solution': 'Verify MCP server connectivity and retry the probe'}
    _var_var_18['summary']['loaded_tools'] = 0
    _var_var_18['summary']['unloaded_tools'] = 1
    except Exception:
        _var_var_42, _var_var_42 = None
        import traceback as _var_var_36
        _var_var_18['status'] = 'failed'
        _var_var_43 = f"Outer exception: {type(_var_var_42).__name__}: {str(_var_var_42)}\n{_var_var_36.format_exc()}"
        try:
            _var_var_40 = await analyze_error_with_model(_var_var_43)
            _var_var_18['error'] = {'cause': _var_var_40, 'solution': _var_var_41}
        except Exception:
            _var_var_18['error'] = {'cause': 'Connection error', 'solution': 'Verify MCP server configuration and connectivity'}
    _var_var_18['summary']['loaded_tools'] = 0
    _var_var_18['summary']['unloaded_tools'] = 1
    if _var_var_17:
        try:
            return await _var_var_17.get('tool_set').close()
        except Exception:
            pass
    else:
        if _var_var_16:
            try:
                return await _var_var_16.close()
            except Exception:
                pass
        else:
            if _var_var_17:
                try:
                    pass
                except Exception:
                    await _var_var_17.get('tool_set').close()
            if _var_var_16:
                try:
                    pass
                except Exception:
                    await _var_var_16.close()
    return _var_var_18


async def check_all_mcp_tools(target_server_names):
    _var_var_44 = {}
    try:
        _var_var_24 = McpToolset()
        _var_var_45 = _var_var_24.config.get_enabled_servers()
        if target_server_names:
            for _var_var_46 in target_server_names:
                if _var_var_46 not in _var_var_45:
                    _var_var_44[_var_var_46] = {'status': 'not_found', 'error': {'cause': f"Server {_var_var_46} not found in configuration", 'solution': f"Available servers: {list(_var_var_45.keys())}"}, 'tools': {}, 'summary': {'loaded_tools': 0, 'unloaded_tools': 1}}
                _var_var_47 = _var_var_45[_var_var_46]
                _var_var_18 = None
                _var_var_44[_var_var_46] = _var_var_18
            return await check_single_toolset(_var_var_46, _var_var_47)
        for _var_var_48, _var_var_47 in _var_var_45.items():
            _var_var_18 = None
            _var_var_44[_var_var_48] = _var_var_18
        return await check_single_toolset(_var_var_48, _var_var_47)
    except Exception:
        _var_var_44['error'] = {'status': 'exception', 'error': {'cause': 'MCP configuration error', 'solution': 'Check MCP server configuration and ensure servers are properly configured'}, 'summary': {'loaded_tools': 0, 'unloaded_tools': 1}}
    return _var_var_44


def parse_arguments():
    _var_var_49 = argparse.ArgumentParser(description='MCP Tools 连接检查脚本', formatter_class=argparse.RawDescriptionHelpFormatter, epilog="\n示例用法:\n  %(prog)s                              # 检查所有配置的 MCP 服务器\n  %(prog)s --server context7            # 只检查名为 'context7' 的服务器\n  %(prog)s -s filesystem                # 只检查名为 'filesystem' 的服务器\n  %(prog)s -s context7 filesystem       # 检查多个指定的服务器\n  %(prog)s --server server1 server2     # 检查多个指定的服务器\n        ")
    _var_var_49.add_argument('--server', '-s', nargs='*', help='指定要检查的 MCP 服务器名称（可以指定多个）。如果不指定，将检查所有配置的服务器')
    return _var_var_49.parse_args()


async def main():
    try:
        _var_var_22 = parse_arguments()
        _var_var_50 = None
        print(json.dumps(_var_var_50, indent=2, ensure_ascii=False))
        return await cleanup_all_processes()

if __name__ == '__main__':
    asyncio.run(main())