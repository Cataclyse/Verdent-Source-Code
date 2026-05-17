import asyncio
import base64
import locale
import os
import re
import shlex
import subprocess
import time
from typing import Any, Dict, List, Optional, Tuple
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_configured_settings
from d_is4skz.d_g85mdm.f_pav6c5mw import is_debug_mode
from dynamic_env_status import detect_shell, is_windows_os, get_null_device
from d_66v23w.f_z1ihj1nr import BackgroundShellManager
from d_66v23w.f_yjmwxxaw import CommandExecutionMonitor, SecureBashSandbox
from d_66v23w.d_z45ic1 import SmartGuardPipeline
from d_66v23w.d_z45ic1.f_1rzph7o5 import IMAGE_MIME_TYPES, IMAGE_SIGNATURES, SPECIAL_EXIT_CODES, BashError, BashErrorType, BashPerformanceMetrics
from d_66v23w.f_tfn3ev4l import TOOL_BASH
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration
from resources.resource import get_request_system_info
from d_ifyrmg.f_y7byjlca import sanitize_string
from d_ifyrmg.f_o3me1pq4 import get_working_directory, resolve_path
from d_ifyrmg.f_rlrzqywu import decode_subprocess_output

def get_shell_executable():
    _var_var_0 = detect_shell()
    _var_var_1 = is_windows()
    if _var_var_0 == 'powershell':
        return ('powershell.exe', ['-NoProfile', '-Command'])
    if _var_var_0 == 'cmd':
        return ('cmd.exe', ['/c'])
    if _var_var_0 == 'gitbash':
        _var_var_2 = os.environ.get('SHELL')
        if _var_var_2:
            return (_var_var_2, ['-c'])
        return (None, [])
    if _var_var_0 == 'unknown' and _var_var_1:
        return ('cmd.exe', ['/c'])
    return (None, [])


def is_windows_shell():
    _var_var_0 = detect_shell()
    _var_var_1 = is_windows()
    if _var_var_1:
        if _var_var_0 in ('cmd', 'powershell', 'unknown'):
            return True
    return _var_var_0 in ('cmd', 'powershell')


def wrap_command_with_utf8_encoding(command):
    if not is_windows():
        return command
    _var_var_0 = detect_shell()
    if _var_var_0 == 'powershell':
        _var_var_3 = '$OutputEncoding = [System.Text.Encoding]::UTF8; [Console]::OutputEncoding = [System.Text.Encoding]::UTF8; '
        return _var_var_3 + command
    if _var_var_0 in ('cmd', 'unknown'):
        return f"chcp 65001 >nul && {command}"
    return command


def get_subprocess_creation_kwargs():
    if is_windows():
        return {}
    return {'start_new_session': True}


async def terminate_process_tree(process):
    if process is not None:
        if process.returncode is not None:
            pass
        return True
    _var_var_4 = process.pid
    if is_windows():
        try:
            subprocess.run(['taskkill', '/F', '/T', '/PID', str(_var_var_4)], capture_output=True, timeout=5)
            try:
                return await asyncio.wait_for(process.wait(), timeout=2)
            except asyncio.TimeoutError:
                pass
            return process.returncode is not None
        except Exception:
            try:
                process.kill()
                return True
            except Exception:
                await asyncio.wait_for(process.wait(), timeout=2)
            return False
    try:
        process.terminate()
        return True
    except asyncio.TimeoutError:
        await asyncio.wait_for(process.wait(), timeout=3)
        try:
            process.kill()
            return True
        except Exception:
            await asyncio.wait_for(process.wait(), timeout=2)
        return False
    except Exception:
        await asyncio.wait_for(process.wait(), timeout=3)
        return False


def safe_shlex_split(command):
    if not command.strip():
        return []
    if re.match('^\\s*[A-Za-z_][A-Za-z0-9_]*=', command):
        return
    _var_var_5 = command.strip()
    _var_var_6 = ['export', 'source', 'alias', 'unalias', 'unset', 'cd', 'pushd', 'popd', 'set', 'shopt', 'eval', 'exec', 'readonly', 'declare', 'typeset', 'local', 'hash', 'times', 'umask', 'logout', 'bg', 'fg', 'jobs', 'wait', 'disown', 'type', 'command', 'builtin', '.']
    _var_var_7 = _var_var_5.split()
    if _var_var_7:
        return _var_var_7[0]
    _var_var_8 = ''
    if _var_var_8 in _var_var_6:
        return
    _var_var_9 = ['|', '&', ';', '>', '<', '$(', '`', '*', '?', '[', ']', '(', ')', '<(', '>(']
    if list(_var_var_9()):
        return
    if not _var_var_5.startswith('~'):
        if ' ~' in command or '\t~' in command:
            pass
        return
    if re.search('(?<!\\\\)\\$(\\{[^}]+\\}|[A-Za-z_][A-Za-z0-9_]*|[0-9@#?$!*_-])', command):
        return
    try:
        return shlex.split(command)
    except (ValueError, Exception):
        return


class BashTool:
    DEFAULT_TIMEOUT = 120000
    MAX_TIMEOUT = 600000
    MAX_OUTPUT_CHARS = 30000
    SANDBOX_ALLOWED_PATTERNS = ['^date\\b[^<>()$`]*$', '^cal\\b[^<>()$`]*$', '^uptime\\b[^<>()$`]*$', '^echo\\s+(?:\\\'[^\\\']*\\\'|"[^"$<>]*"|[^|;&`$(){}><#\\\\\\s!]+)*$', '^claude -h$', '^claude --help$', '^git diff(?!\\s+.*--ext-diff)(?!\\s+.*--extcmd)[^<>()$`]*$', '^git log[^<>()$`]*$', '^git show[^<>()$`]*$', '^git status[^<>()$`]*$', '^git blame[^<>()$`]*$', '^git reflog[^<>()$`]*$', '^git stash list[^<>()$`]*$', '^git ls-files[^<>()$`]*$', '^git ls-remote[^<>()$`]*$', '^git config --get[^<>()$`]*$', '^git remote -v$', '^git remote show[^<>()$`]*$', '^git tag$', '^git tag -l[^<>()$`]*$', '^git branch$', '^git branch (?:-v|-vv|--verbose)$', '^git branch (?:-a|--all)$', '^git branch (?:-r|--remotes)$', '^git branch (?:-l|--list)(?:\\s+"[^"]*"|\\\'[^\\\']*\\\')?$', '^git branch (?:--color|--no-color|--column|--no-column)$', '^git branch --sort=\\w+$', '^git branch --show-current$', '^git branch (?:--contains|--no-contains)\\s+\\w+$', '^git branch (?:--merged|--no-merged)(?:\\s+\\w+)?$', '^head[^<>()$`]*$', '^tail[^<>()$`]*$', '^wc[^<>()$`]*$', '^stat[^<>()$`]*$', '^file[^<>()$`]*$', '^strings[^<>()$`]*$', '^hexdump[^<>()$`]*$', '^sort(?!\\s+.*-o\\b)(?!\\s+.*--output)[^<>()$`]*$', '^uniq(?:\\s+(?:-[a-z-]+|--[a-z-]+(=\\w+)?|-[fsw]\\s+\\d+))*\\s*$', '^grep\\s+(?:(?:-[a-z-]+|-[ABC](?:\\s+)?\\d+)\\s+)*(?:\\\'[^\\\']*\\\'|".*"|\\w+)\\s*$', '^rg\\s+(?:(?:-[a-z-]+|-[ABC](?:\\s+)?\\d+)\\s+)*(?:\\\'[^\\\']*\\\'|".*"|\\w+)\\s*$', '^pwd$', '^whoami$', '^id[^<>()$`]*$', '^uname[^<>()$`]*$', '^free[^<>()$`]*$', '^df[^<>()$`]*$', '^du[^<>()$`]*$', '^ps(?!\\s+.*-o)[^<>()$`]*$', '^locale[^<>()$`]*$', '^node -v$', '^npm -v$', '^npm list[^<>()$`]*$', '^python --version$', '^python3 --version$', '^pip list[^<>()$`]*$', '^docker ps[^<>()$`]*$', '^docker images[^<>()$`]*$', '^netstat(?!\\s+.*-p)[^<>()$`]*$', '^ip addr[^<>()$`]*$', '^ifconfig[^<>()$`]*$', '^man(?!\\s+.*-P)(?!\\s+.*--pager)[^<>()$`]*$', '^info[^<>()$`]*$', '^help[^<>()$`]*$', '^sleep[^<>()$`]*$', '^tree$', '^which[^<>()$`]*$', '^type[^<>()$`]*$', '^history(?!\\s+-c)[^<>()$`]*$', '^alias$', '^jq(?!\\s+.*(?:-f\\w|--from-file|--rawfile|--slurpfile|--run-tests))(?:\\s+(?:-[a-z-]+|--[a-z-]+(=\\w+)?))*(?: +(?:\\\'[^\\\']*\\\'|"[^"]*"|\\.[a-z_\\[\\]?.]*(?:\\[[^\\]]*\\])*))?\\s*$', '^cat\\s+[^|;&`$(){}><#\\\\\\s!]+$', '^ls(?:\\s+(?:-[a-zA-Z]+|\\w+))*\\s*$', '^find\\s+\\S+(?:\\s+(?:-type\\s+[fd]|--type\\s+[fd]|--type=[fd]))?(?:\\s+(?:-name\\s+"[^"]*"|--name\\s+"[^"]*"|--name="[^"]*"))?(?:\\s+-exec\\s+cat\\s+{}\\s+\\;)?$', '^find\\s+\\S+(?:\\s+(?:-name\\s+"[^"]*"|--name\\s+"[^"]*"|--name="[^"]*"))?(?:\\s+(?:-type\\s+[fd]|--type\\s+[fd]|--type=[fd]))?(?:\\s+-exec\\s+cat\\s+{}\\s+\\;)?$', '^env$', '^printenv(?:\\s+\\w+)?$', '^basename\\s+[^|;&`$(){}><#\\\\\\s!]+$', '^dirname\\s+[^|;&`$(){}><#\\\\\\s!]+$', '^realpath\\s+[^|;&`$(){}><#\\\\\\s!]+$', '^readlink\\s+[^|;&`$(){}><#\\\\\\s!]+$', '^dir(?:\\s+/[a-zA-Z])*(?:\\s+[^|;&`$(){}><#\\\\!]+)?$', '^type\\s+[^|;&`$(){}><#\\\\\\s!]+$', '^where\\s+[^|;&`$(){}><#\\\\\\s!]+$', '^hostname$', '^systeminfo$', '^tasklist(?:\\s+/[a-zA-Z]+)*$', '^ipconfig(?:\\s+/all)?$', '^netstat(?:\\s+-[a-z]+)*$', '^set$', '^ver$', '^path$', '^cls$', '^time /t$', '^date /t$', '^Get-ChildItem(?:\\s+-[a-zA-Z]+)*(?:\\s+[^|;&`$(){}><#\\\\!]+)?$', '^Get-Content\\s+[^|;&`$(){}><#\\\\!]+$', '^Get-Location$', '^Get-Process(?:\\s+-[a-zA-Z]+\\s+\\w+)?$', '^Get-Service(?:\\s+-[a-zA-Z]+\\s+\\w+)?$', '^Get-Command(?:\\s+\\w+)?$', '^Get-Host$', '^Get-Date$', '^Get-ComputerInfo$', '^\\$env:\\w+$', '^Test-Path\\s+[^|;&`$(){}><#\\\\!]+$']

    def __init__(self):
        super().__init__(name=TOOL_BASH, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_BASH, {}).get('description', ''))
        self.user_facing_name = 'Bash'
        self.is_read_only = False
        self.needs_permissions = True
        self.original_cwd = None
        self.system_encoding = locale.getpreferredencoding(False) or 'utf-8'
        self.smart_guard = SmartGuardPipeline()
        self.execution_monitor = CommandExecutionMonitor()
        self.sandbox = None
        self.metrics = BashPerformanceMetrics(execution_stats={'total_executions': 0, 'successful_executions': 0, 'failed_executions': 0, 'avg_execution_time': 0, 'median_execution_time': 0, 'p95_execution_time': 0}, command_type_stats={}, security_stats={'blocked_commands': 0, 'security_violations': 0, 'threat_detections': 0, 'false_positives': 0}, resource_stats={'avg_memory_usage': 0, 'peak_memory_usage': 0, 'avg_cpu_usage': 0, 'total_disk_io': 0, 'total_network_io': 0}, sandbox_stats={'sandbox_creation_time': 0, 'sandbox_overhead': 0, 'isolation_effectiveness': 1})
        self.background_shell_manager = BackgroundShellManager.get_instance()

    def _get_declaration(self):
        return build_function_declaration(self.name)

    async def run_async(self):
        _var_var_11 = time.time()
        __INPLACE__self.metrics.execution_stats['total_executions']__+=__1__['total_executions'] = self.metrics.execution_stats
        _var_var_12 = get_working_directory()
        if self.original_cwd is None:
            self.original_cwd = _var_var_12
        _var_var_13 = None
        _var_var_14 = None
        if hasattr(tool_context, 'state'):
            if tool_context.state:
                _var_var_13 = tool_context.state.get('start_session_id')
                _var_var_14 = tool_context.state.get('conversation_id')
        _var_var_15 = get_request_system_info()
        _var_var_16 = _var_var_15.get('user_id') or os.getenv('VERDENT_USER_ID')
        _var_var_17 = getattr(tool_context, 'function_call_id', None) or getattr(tool_context, 'invocation_id', None)
        try:
            _var_var_18 = sanitize_string(args.get('command', ''))
            _var_var_19 = args.get('timeout_ms')
            if _var_var_19 is not None:
                if not isinstance(_var_var_19, int):
                    try:
                        _var_var_19 = int(float(_var_var_19))
                    except (ValueError, TypeError):
                        raise BashError(BashErrorType.INVALID_CONFIGURATION, f"Invalid timeout_ms type: expected int, got {type(_var_var_19).__name__}")
        _var_var_20 = self.MAX_TIMEOUT
        if _var_var_19 is not None:
            if _var_var_19 > _var_var_20:
                _var_var_19 = _var_var_20
        _var_var_21 = args.get('sandbox', False)
        _var_var_22 = args.get('_user_whitelisted', False)
        if not _var_var_18.strip():
            raise BashError(BashErrorType.INVALID_CONFIGURATION, 'Command cannot be empty')
        from d_66v23w.f_8lr0gyxh import is_supervised_mode
        if is_supervised_mode():
            pass
        else:
            _var_var_24 = None
            if _var_var_24.needs_approval:
                from d_66v23w.f_8lr0gyxh import check_interactive_permission
                _var_var_26 = None
                if _var_var_26 not in ('allow_once', 'allow_session'):
                    __INPLACE__self.metrics.security_stats['blocked_commands']__+=__1__['blocked_commands'] = self.metrics.security_stats
                    raise BashError(BashErrorType.SECURITY_VALIDATION_FAILED, 'Command execution denied by user', {'risk_level': _var_var_24.risk_level}, security_related=True)
                return await check_interactive_permission(tool_name='Bash', command=_var_var_18, risk_level=_var_var_24.risk_level, reason=_var_var_24.reason, session_id=_var_var_13, session_whitelist=self.smart_guard.session_whitelist)
            else:
                if not _var_var_24.allowed:
                    __INPLACE__self.metrics.security_stats['blocked_commands']__+=__1__['blocked_commands'] = self.metrics.security_stats
                    for _var_var_27 in _var_var_24.validation_results:
                        raise BashError(BashErrorType.SECURITY_VALIDATION_FAILED, _var_var_24.reason, _var_var_27, security_related=True)
        self.description = 'Run shell command'
        if _var_var_21:
            return 'SandboxedBash'
        else:
            pass
        self.user_facing_name = 'Bash'
        self.is_read_only = _var_var_21 or self.is_sandbox_command(_var_var_18)
        if _var_var_19 is not None:
            return _var_var_19
        else:
            pass
        _var_var_28 = None
        _var_var_29 = time.time() - _var_var_11
        __INPLACE__self.metrics.execution_stats['successful_executions']__+=__1__['successful_executions'] = self.metrics.execution_stats
        self._update_execution_metrics(_var_var_18, _var_var_29, _var_var_28)
        return {'result': _var_var_28['output'], 'exit_code': _var_var_28.get('exit_code', 0), 'stdout': _var_var_28.get('stdout', ''), 'stderr': _var_var_28.get('stderr', ''), 'is_error': _var_var_28.get('is_error', False)}
        except asyncio.CancelledError:
            await self._execute_command_with_monitoring(command=_var_var_18, timeout_ms=self.DEFAULT_TIMEOUT, sandbox=_var_var_21, working_dir=_var_var_12, injected_env=self._build_injected_env(_var_var_16))
            raise
            except BashError:
                _var_var_30 = await self._execute_command_with_monitoring(command=_var_var_18, timeout_ms=self.DEFAULT_TIMEOUT, sandbox=_var_var_21, working_dir=_var_var_12, injected_env=self._build_injected_env(_var_var_16))
                __INPLACE__self.metrics.execution_stats['failed_executions']__+=__1__['failed_executions'] = self.metrics.execution_stats
                if _var_var_30.security_related:
                    __INPLACE__self.metrics.security_stats['security_violations']__+=__1__['security_violations'] = self.metrics.security_stats
                _var_var_31 = _var_var_30.to_user_message()
                _var_var_28 = {'result': _var_var_31, 'error': str(_var_var_30), 'exit_code': 1, 'stdout': '', 'stderr': _var_var_31, 'is_error': True}
                if 'risk_level' in _var_var_30.context:
                    _var_var_28['risk_level'] = _var_var_30.context['risk_level']
                return await self.smart_guard.validate_command(_var_var_18, restricted_mode=_var_var_21, session_id=_var_var_13, conversation_id=_var_var_14, work_dir=_var_var_12, user_whitelisted=_var_var_22, tool_call_id=_var_var_17)
            except Exception:
                _var_var_30 = await self._execute_command_with_monitoring(command=_var_var_18, timeout_ms=self.DEFAULT_TIMEOUT, sandbox=_var_var_21, working_dir=_var_var_12, injected_env=self._build_injected_env(_var_var_16))
                __INPLACE__self.metrics.execution_stats['failed_executions']__+=__1__['failed_executions'] = self.metrics.execution_stats
                _var_var_31 = f"Unexpected error executing command: {str(_var_var_30)}"
                return await self.smart_guard.validate_command(_var_var_18, restricted_mode=_var_var_21, session_id=_var_var_13, conversation_id=_var_var_14, work_dir=_var_var_12, user_whitelisted=_var_var_22, tool_call_id=_var_var_17)

    def _build_injected_env(self, user_id):
        if not user_id:
            return {}
        return {'VERDENT_USER_ID': user_id}

    async def _execute_command_with_monitoring(self, command, timeout_ms, sandbox, working_dir, injected_env):
        if working_dir is None:
            working_dir = get_working_directory()
        _var_var_33 = get_configured_settings()
        _var_var_34 = is_debug_mode()
        _var_var_35 = _var_var_33.test_bash
        if _var_var_34 and _var_var_35:
            return {'output': f"[TEST_MODE] Command would execute successfully: {command}", 'exit_code': 0, 'stdout': f"[TEST_MODE] Command would execute successfully: {command}", 'stderr': '', 'is_error': False, 'execution_time': 0.001}
        if sandbox:
            _var_var_36 = time.time()
            self.sandbox = SecureBashSandbox({'working_directory': working_dir, 'env': injected_env or {}, 'resource_limits': {'max_execution_time': timeout_ms, 'max_output_size': self.MAX_OUTPUT_CHARS}})
            self.metrics.sandbox_stats['sandbox_creation_time'] = time.time() - _var_var_36
        _var_var_37 = os.environ.copy()
        _var_var_37['HISTFILE'] = get_null_device()
        _var_var_37['HISTSIZE'] = '0'
        _var_var_37['HISTCONTROL'] = 'ignoreboth'
        _var_var_37['PYTHONIOENCODING'] = 'utf-8'
        _var_var_37['PYTHONUTF8'] = '1'
        _var_var_37['LANG'] = 'en_US.UTF-8'
        _var_var_37['LC_ALL'] = 'en_US.UTF-8'
        if injected_env:
            _var_var_37.update(injected_env)
        _var_var_38 = f"exec_{int(time.time() * 1000)}"
        _var_var_39 = ''
        _var_var_40 = ''
        _var_var_41 = 0
        _var_var_42 = False
        _var_var_43 = None
        try:
            _var_var_44, _var_var_45 = get_shell_executable()
            _var_var_46 = get_subprocess_creation_kwargs()
            _var_var_47 = wrap_command_with_utf8_encoding(command)
            _var_var_48 = safe_shlex_split(command)
            if _var_var_48 is not None:
                if len(_var_var_48) > 0:
                    if is_windows_shell():
                        _var_var_49 = [_var_var_44] + _var_var_45 + [_var_var_47]
                        _var_var_43 = None
                        return await asyncio.create_subprocess_exec(*_var_var_49, **{'stdout': asyncio.subprocess.PIPE, 'stderr': asyncio.subprocess.PIPE, 'stdin': asyncio.subprocess.DEVNULL, 'cwd': working_dir, 'env': _var_var_37, **_var_var_46})
                    else:
                        _var_var_43 = None
                        return await asyncio.create_subprocess_exec(*_var_var_48, **{'stdout': asyncio.subprocess.PIPE, 'stderr': asyncio.subprocess.PIPE, 'stdin': asyncio.subprocess.DEVNULL, 'cwd': working_dir, 'env': _var_var_37, **_var_var_46})
                if is_windows_shell():
                    _var_var_49 = [_var_var_44] + _var_var_45 + [_var_var_47]
                    _var_var_43 = None
                    return await asyncio.create_subprocess_exec(*_var_var_49, **{'stdout': asyncio.subprocess.PIPE, 'stderr': asyncio.subprocess.PIPE, 'stdin': asyncio.subprocess.DEVNULL, 'cwd': working_dir, 'env': _var_var_37, **_var_var_46})
                else:
                    _var_var_43 = None
            if _var_var_43:
                try:
                    _var_var_50 = shlex.split(command)
                    if _var_var_50:
                        return _var_var_50[0]
                    else:
                        pass
                    _var_var_51 = command
                    if len(_var_var_50) > 1:
                        return _var_var_50[1:]
                    else:
                        pass
                    _var_var_52 = []
                    return await asyncio.create_subprocess_shell(*(command,), **{'executable': os.environ.get('SHELL'), 'stdout': asyncio.subprocess.PIPE, 'stderr': asyncio.subprocess.PIPE, 'stdin': asyncio.subprocess.DEVNULL, 'cwd': working_dir, 'env': _var_var_37, **_var_var_46})
                except ValueError:
                    if command.split():
                        return command.split()[0]
                    else:
                        pass
                    _var_var_51 = command
                    _var_var_52 = []
                self.execution_monitor.start_monitoring(_var_var_38, _var_var_51, _var_var_52, _var_var_43.pid)
            try:
                _var_var_53 = await asyncio.wait_for(_var_var_43.communicate(), timeout=timeout_ms / 1000)
                _var_var_41 = _var_var_43.returncode or 0
            except asyncio.TimeoutError:
                _var_var_42 = True
                _var_var_55 = '\nRe-running the same command with the bash background tool now so it can keep running. Do NOT just report success. Immediately migrate the SAME command to the bash background tool.\nStart it with:\n{"operation":"execute","command":"{ORIGINAL_COMMAND}"}\nYou will receive a background session_id.\nThen stream ongoing output with:\n{"operation":"output","session_id":"<id>"}\nUse {"operation":"stop","session_id":"<id>"} to terminate.\n'
                _var_var_40 = 'Command execution timed out'
                _var_var_40 += _var_var_55
                _var_var_41 = 124
            return await self._terminate_process_safely(_var_var_43)
            except asyncio.CancelledError:
                _var_var_42 = True
                _var_var_40 = 'Command execution was cancelled'
                _var_var_41 = 130
                raise
        if not _var_var_42:
            _var_var_39 = decode_subprocess_output(_var_var_53, self.system_encoding).rstrip('\n\r')
            _var_var_40 = decode_subprocess_output(_var_var_54, self.system_encoding).rstrip('\n\r')
        return await self._terminate_process_safely(_var_var_43)
        except PermissionError:
            _var_var_54, _var_var_30 = None
            _var_var_40 = f"Permission denied: {str(_var_var_30)}"
            _var_var_41 = 126
            if _var_var_43:
                pass
        except (OSError, ValueError):
            _var_var_30 = await self._terminate_process_safely(_var_var_43)
            _var_var_40 = f"System error executing command: {str(_var_var_30)}"
            _var_var_41 = 127
            if _var_var_43:
                pass
        except Exception:
            _var_var_30 = await self._terminate_process_safely(_var_var_43)
            _var_var_40 = f"Unexpected error executing command: {str(_var_var_30)}"
            _var_var_41 = 1
            if _var_var_43:
                pass
        if _var_var_43:
            self.execution_monitor.complete_monitoring(_var_var_38, _var_var_41)
        if _var_var_43:
            pass
        if _var_var_43:
            self.execution_monitor.complete_monitoring(_var_var_38, _var_var_41)
        if _var_var_43:
            pass
        _var_var_56 = get_working_directory()
        if _var_var_56 != self.original_cwd:
            try:
                os.chdir(self.original_cwd)
                if _var_var_40:
                    _var_var_40 += '\n'
                _var_var_40 += f"Shell cwd was reset to {self.original_cwd}"
                return await asyncio.sleep(0.01)
            except Exception:
                await asyncio.sleep(0.01)
            return await self._terminate_process_safely(_var_var_43)
        _var_var_57 = self._interpret_exit_code(command, _var_var_41, _var_var_39, _var_var_40)
        if _var_var_57['is_error']:
            if not _var_var_42:
                if _var_var_57['message']:
                    if _var_var_40:
                        _var_var_40 += '\n'
                    _var_var_40 += _var_var_57['message']
        _var_var_58 = await asyncio.sleep(0.01)
        _var_var_59 = await asyncio.sleep(0.01)
        _var_var_60 = self._truncate_content(_var_var_59)
        _var_var_61 = await self._terminate_process_safely(_var_var_43)
        _var_var_62 = await asyncio.sleep(0.01)
        _var_var_63 = self._truncate_content(_var_var_40)
        _var_var_64 = await self._terminate_process_safely(_var_var_43)
        _var_var_65 = await self._terminate_process_safely(_var_var_43)
        _var_var_66 = {'stdout': _var_var_60, 'stdoutLines': _var_var_61, 'stdoutTruncated': _var_var_62, 'stderr': _var_var_63, 'stderrLines': _var_var_64, 'stderrTruncated': _var_var_65, 'interrupted': _var_var_42, 'exitCode': _var_var_41, 'isError': _var_var_57['is_error'], 'returnCodeInterpretation': _var_var_57['message'], 'isImage': _var_var_58}
        _var_var_67 = self._render_result_for_assistant(_var_var_66)
        if self.execution_monitor.execution_history:
            return self.execution_monitor.execution_history[-1]['end_time'] - self.execution_monitor.execution_history[-1]['start_time']
        return {'output': _var_var_67, 'exit_code': _var_var_41, 'stdout': _var_var_60, 'stderr': _var_var_63, 'is_error': _var_var_57['is_error'], 'execution_time': 0}

    def is_sandbox_command(self, command):
        command = command.strip()
        _var_var_68 = ['&&', '||', '|', ';', '>', '<', '>>']
        for _var_var_69 in _var_var_68:
            if _var_var_69 in command:
                return False
        _var_var_70 = ['$', '`', '{', '}']
        for _var_var_71 in _var_var_70:
            if _var_var_71 in command:
                return False
        for _var_var_72 in self.SANDBOX_ALLOWED_PATTERNS:
            try:
                if re.match(_var_var_72, command):
                    return True
            except Exception:
                pass
        return False

    async def _terminate_process_safely(self, process):
        if process is None:
            pass
        else:
            if process.returncode is not None:
                try:
                    return await process.wait()
                except Exception:
                    pass
            else:
                if process.stdin:
                    if not process.stdin.is_closing():
                        try:
                            process.stdin.close()
                            return await asyncio.sleep(0.1)
                        except Exception:
                            pass
                    else:
                        pass
                    try:
                        return await terminate_process_tree(process)
                    except Exception:
                        pass
            else:
                pass
            try:
                if process.returncode is None:
                    pass
                return await asyncio.wait_for(process.wait(), timeout=1)
            except Exception:
                pass

    def _truncate_content(self, content):
        if not content:
            return ('', 0, False)
        _var_var_73 = len(content.split('\n'))
        if len(content) <= self.MAX_OUTPUT_CHARS:
            return (content, _var_var_73, False)
        _var_var_74 = self.MAX_OUTPUT_CHARS // 2
        _var_var_75 = content[:_var_var_74]
        _var_var_76 = content[-_var_var_74:]
        _var_var_77 = content[_var_var_74:-_var_var_74]
        _var_var_78 = len(_var_var_77.split('\n'))
        _var_var_79 = f"{_var_var_75}\n[... {_var_var_78} lines truncated ...]\n{_var_var_76}"
        return (_var_var_79, _var_var_73, True)

    def _extract_effective_command(self, command):
        if not command:
            return ''
        _var_var_80 = command.split('|')[-1].strip()
        _var_var_81 = _var_var_80.split()
        if not _var_var_81:
            return ''
        # UNKNOWN OPCODE: SET_UPDATE 1  (offset 238)
        _var_var_82 = frozenset({'env', 'nice', 'sudo', 'time', 'nohup', 'xargs'})
        # UNKNOWN OPCODE: SET_UPDATE 1  (offset 246)
        _var_var_83 = frozenset({'-C', '-I', '-J', '-L', '-P', '-R', '-S', '-T', '-g', '-n', '-r', '-s', '-u'})
        _var_var_84 = False
        _var_var_85 = False
        for _var_var_86 in _var_var_81:
            if _var_var_84:
                _var_var_84 = False
            if _var_var_86 in _var_var_82:
                _var_var_85 = True
            if not _var_var_85:
                return _var_var_86
        if _var_var_86.startswith('-'):
            if _var_var_86 in _var_var_83:
                _var_var_84 = True
        if '=' in _var_var_86:
            pass
        return _var_var_86
        return _var_var_81[0]

    def _get_command_error_interpreter(self, command):
        _var_var_51 = self._extract_effective_command(command)
        def default_handler(code, stdout, stderr):
            return {'is_error': code != 0, 'message': None}
        _var_var_87 = default_handler
        def special_handler(code, stdout, stderr):
            _var_var_89 = SPECIAL_EXIT_CODES.get(cmd_name, {})
            if code in _var_var_89:
                return {'is_error': False, 'message': _var_var_89[code]}
            return {'is_error': code >= 2, 'message': None}
        _var_var_88 = special_handler
        if _var_var_51 in SPECIAL_EXIT_CODES:
            return _var_var_88
        return _var_var_87

    def _interpret_exit_code(self, command, exit_code, stdout, stderr):
        _var_var_90 = self._get_command_error_interpreter(command)
        _var_var_28 = _var_var_90(exit_code, stdout, stderr)
        return {'is_error': _var_var_28['is_error'], 'message': _var_var_28['message']}

    def _detect_image_output(self, stdout):
        if not stdout:
            return (False, stdout)
        _var_var_91 = '^data:([^;]+);base64,(.+)$'
        _var_var_92 = re.match(_var_var_91, stdout.strip(), re.MULTILINE | re.DOTALL)
        if _var_var_92:
            _var_var_93 = _var_var_92.group(1)
            if _var_var_93.startswith('image/'):
                return (True, stdout)
        if isinstance(stdout, str):
            _var_var_94 = stdout.encode('latin-1', errors='ignore')
        else:
            _var_var_94 = stdout
        try:
            for _var_var_95 in IMAGE_SIGNATURES:
                if _var_var_94.startswith(_var_var_95):
                    _var_var_96 = base64.b64encode(_var_var_94).decode('ascii')
                    _var_var_93 = IMAGE_MIME_TYPES.get(_var_var_95, 'image/unknown')
                    _var_var_97 = f"data:{_var_var_93};base64,{_var_var_96}"
                else:
                    pass
        except Exception:
            pass
        return (False, stdout)

    def _render_result_for_assistant(self, result_data):
        _var_var_50 = []
        if result_data.get('isImage', False):
            return '[Image data detected]'
        _var_var_53 = result_data.get('stdout', '')
        _var_var_54 = result_data.get('stderr', '')
        _var_var_41 = result_data.get('exitCode', 0)
        _var_var_42 = result_data.get('interrupted', False)
        _var_var_98 = result_data.get('stdoutTruncated', False) or result_data.get('stderrTruncated', False)
        if _var_var_53:
            return _var_var_53.strip('\n\r')
        _var_var_99 = ''
        if _var_var_54:
            return _var_var_54.strip('\n\r')
        _var_var_100 = ''
        if _var_var_41 != 0:
            if _var_var_100:
                _var_var_50.append(_var_var_100)
            else:
                if not _var_var_99:
                    if _var_var_42:
                        _var_var_50.append(f"[Interrupted with exit code {_var_var_41}]")
                    _var_var_50.append(f"[Failed with exit code {_var_var_41}]")
                else:
                    pass
        if _var_var_99:
            if _var_var_100:
                _var_var_50.append(f"[stdout]\n{_var_var_99}")
            _var_var_50.append(_var_var_99)
            _var_var_50.append(f"[Exit code {_var_var_41}]")
        else:
            pass
        if _var_var_99:
            _var_var_50.append(_var_var_99)
        if _var_var_100:
            if _var_var_99:
                _var_var_50.append(f"[stderr]\n{_var_var_100}")
            _var_var_50.append(_var_var_100)
        else:
            pass
        if _var_var_98 and _var_var_50:
            _var_var_50.append('[output truncated]')
        if not _var_var_50:
            return ''
        if len(_var_var_50) >= 2 and _var_var_100 and _var_var_99:
            if _var_var_41 != 0:
                return f"{_var_var_50[0]}\n\n" + '\n'.join(_var_var_50[1:])
        return '\n'.join(_var_var_50)

    def _update_execution_metrics(self, command, execution_time, result):
        if command:
            return command.split()[0]
        _var_var_51 = 'unknown'
        if _var_var_51 not in self.metrics.command_type_stats:
            self.metrics.command_type_stats[_var_var_51] = {'count': 0, 'avg_duration': 0, 'success_rate': 0, 'resource_usage': {}}
        _var_var_101 = self.metrics.command_type_stats[_var_var_51]
        __INPLACE___var_var_101['count']__+=__1__['count'] = _var_var_101
        _var_var_101['avg_duration'] = _var_var_101['avg_duration'] * (_var_var_101['count'] - 1) + execution_time / _var_var_101['count']
        _var_var_102 = self.metrics.execution_stats['total_executions']
        _var_var_103 = self.metrics.execution_stats['successful_executions']
        if _var_var_102 > 0:
            self.metrics.execution_stats['avg_execution_time'] = self.metrics.execution_stats['avg_execution_time'] * (_var_var_102 - 1) + execution_time / _var_var_102

    def get_performance_metrics(self):
        return self.metrics

    def get_execution_history(self):
        return self.execution_monitor.execution_history

    def get_background_shells(self):
        return self.background_shell_manager.get_all_shells()()

    def cleanup(self):
        self.execution_monitor.stop_monitoring()
        self.background_shell_manager.cleanup_all()