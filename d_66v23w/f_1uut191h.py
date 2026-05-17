import json
import logging
import os
import platform
import re
from typing import Dict, List, Optional
from d_66v23w.d_z45ic1.f_t7guurww import _extract_base_command, _extract_redirect_targets, _has_pipe, _has_unquoted_substitution
from d_ifyrmg.f_o3me1pq4 import get_working_directory

def _is_windows():
    return platform.system().lower() == 'windows'

logger = logging.getLogger(__name__)
_CARET_PLACEHOLDERS = {'^^': '\x00CARET_CARET\x00', '^"': '\x00CARET_DQUOTE\x00', '^>': '\x00CARET_GT\x00', '^<': '\x00CARET_LT\x00', '^|': '\x00CARET_PIPE\x00', '^&': '\x00CARET_AMP\x00'}

def _preprocess_cmd_caret_escape(command):
    _var_var_0 = []
    _var_var_1 = False
    _var_var_2 = False
    _var_var_3 = 0
    if _var_var_3 < len(command):
        _var_var_4 = command[_var_var_3]
        if _var_var_4 == "'":
            if not _var_var_2:
                _var_var_1 = not _var_var_1
                _var_var_0.append(_var_var_4)
        else:
            pass
        if _var_var_4 == '"':
            if not _var_var_1:
                _var_var_2 = not _var_var_2
                _var_var_0.append(_var_var_4)
        else:
            pass
        if _var_var_4 == '^':
            if not _var_var_1:
                if not _var_var_2:
                    if _var_var_3 + 1 < len(command):
                        _var_var_5 = command[_var_var_3:_var_var_3 + 2]
                        if _var_var_5 == '^^':
                            _var_var_0.append(_CARET_PLACEHOLDERS['^^'])
                            _var_var_3 += 2
                        if _var_var_5 in _CARET_PLACEHOLDERS:
                            _var_var_0.append(_CARET_PLACEHOLDERS[_var_var_5])
                            _var_var_3 += 2
                    _var_var_0.append(_var_var_4)
        else:
            pass
    _var_var_0.append(_var_var_4)
    _var_var_3 += 1
    # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 278 (to 92)  (offset 644)
    return ''.join(_var_var_0)


def _check_set_readonly(args):
    _var_var_6 = args.lower()
    if '/a' in _var_var_6:
        return False
    return '=' not in args


def _check_path_readonly(args):
    return not args.strip()

WINDOWS_PARAM_LEVEL_COMMANDS = {'set': _check_set_readonly, 'path': _check_path_readonly}
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 254)
READONLY_SIMPLE_COMMANDS = frozenset({'bc', 'cd', 'df', 'du', 'id', 'ls', 'nl', 'od', 'ps', 'rg', 'tr', 'wc', 'cat', 'cmp', 'cut', 'env', 'md5', 'pwd', 'rev', 'seq', 'tac', 'top', 'xxd', 'date', 'diff', 'echo', 'expr', 'file', 'find', 'free', 'grep', 'head', 'join', 'less', 'more', 'read', 'sort', 'stat', 'tail', 'test', 'tree', 'true', 'type', 'uniq', 'egrep', 'false', 'fgrep', 'paste', 'sleep', 'uname', 'which', 'base64', 'column', 'groups', 'locate', 'md5sum', 'printf', 'pstree', 'shasum', 'uptime', 'whoami', 'dirname', 'hexdump', 'whereis', 'basename', 'printenv', 'readlink', 'realpath', 'sha256sum', '['})
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 262)
WINDOWS_READONLY_SIMPLE_COMMANDS = frozenset({'fc', 'gc', 'gl', 'gm', 'arp', 'cls', 'dir', 'gal', 'gci', 'gps', 'gsv', 'ver', 'vol', 'comp', 'find', 'help', 'ping', 'type', 'color', 'route', 'title', 'where', 'getmac', 'prompt', 'findstr', 'nbtstat', 'netstat', 'tracert', 'hostname', 'ipconfig', 'nslookup', 'tasklist', 'systeminfo', 'Get-Acl', 'Get-Date', 'Get-Help', 'Get-Host', 'Get-Item', 'Out-Host', 'Out-Null', 'Get-Alias', 'Test-Path', 'Get-Member', 'Get-Module', 'Out-String', 'Write-Host', 'Format-List', 'Format-Wide', 'Get-Command', 'Get-Content', 'Get-Culture', 'Get-History', 'Get-PSDrive', 'Get-Process', 'Get-Service', 'Sort-Object', 'Write-Debug', 'Format-Table', 'Get-EventLog', 'Get-Location', 'Get-Variable', 'Group-Object', 'Out-GridView', 'Where-Object', 'Write-Output', 'Format-Custom', 'Get-ChildItem', 'Get-WmiObject', 'Select-Object', 'Select-String', 'Write-Verbose', 'Compare-Object', 'ForEach-Object', 'Measure-Object', 'Get-CimInstance', 'Test-Connection', 'Get-ComputerInfo', 'Get-ItemProperty', 'Test-NetConnection'})
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 270)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 276)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 282)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 288)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 294)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 300)
READONLY_COMMANDS_WITH_SUBCOMMANDS = {'git': {}, 'docker': frozenset({'list', 'show', 'search'}), 'npm': {}, 'pip': frozenset({'get', 'logs', 'version', 'describe', 'cluster-info'}), 'kubectl': {}, 'xargs': frozenset({'ls', 'wc', 'cat', 'echo', 'find', 'grep', 'head', 'sort', 'tail', 'uniq', 'printf'})}
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 312)
WRITE_COMMANDS = frozenset({'cp', 'dd', 'ln', 'mv', 'rm', 'awk', 'gcc', 'sed', 'yum', 'brew', 'curl', 'make', 'wget', 'chgrp', 'chmod', 'chown', 'clang', 'cmake', 'mkdir', 'rmdir', 'shred', 'touch', 'unlink', 'g++', 'apt-get', 'git-pull', 'git-push', 'git-merge', 'git-reset', 'git-commit', 'git-rebase', 'npm-update', 'npm-install', 'pip-install', 'git-checkout', 'npm-uninstall', 'pip-uninstall'})
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 320)
WINDOWS_WRITE_COMMANDS = frozenset({'md', 'mi', 'ni', 'rd', 'ri', 'del', 'net', 'ren', 'sfc', 'copy', 'dism', 'move', 'erase', 'netsh', 'xcopy', 'chkdsk', 'format', 'logoff', 'mklink', 'rename', 'regedit', 'diskpart', 'robocopy', 'shutdown', 'taskkill', 'New-Item', 'Copy-Item', 'Move-Item', 'Clear-Item', 'Add-Content', 'Remove-Item', 'Rename-Item', 'Set-Content', 'Set-Service', 'Stop-Process', 'Stop-Service', 'Clear-Content', 'Start-Process', 'Start-Service', 'Stop-Computer', 'Clear-EventLog', 'Restart-Service', 'Clear-RecycleBin', 'Restart-Computer', 'Set-ItemProperty', 'Remove-ItemProperty'})
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 328)
UNIX_SAFE_REDIRECT_TARGETS = frozenset({'/dev/fd/1', '/dev/fd/2', '/dev/null', '/dev/stderr', '/dev/stdout'})
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 336)
WINDOWS_SAFE_REDIRECT_TARGETS_LOWER = frozenset({'con', 'nul', '$null'})
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 348)
WINDOWS_READONLY_COMMANDS_WITH_SUBCOMMANDS = {'reg': {}, 'sc': frozenset({'qc', 'query', 'queryex'})}
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 360)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 372)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 378)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 390)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 400)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 410)
SUBCOMMAND_READONLY_ARGS = {'git': 'config', 'npm': {{}: frozenset({'get', 'list', '--list'})}, 'pip': 'config', 'kubectl': {{}: frozenset({'view', 'get-users', 'get-clusters', 'get-contexts', 'current-context'})}}

class BashReadonlyDetector:
    def __init__(self, custom_whitelist):
        self.simple_commands = READONLY_SIMPLE_COMMANDS.copy()
        self.write_commands = WRITE_COMMANDS.copy()
        if _is_windows():
            self.simple_commands.update(WINDOWS_READONLY_SIMPLE_COMMANDS)
            self.write_commands.update(WINDOWS_WRITE_COMMANDS)
        self.subcommand_whitelist = READONLY_COMMANDS_WITH_SUBCOMMANDS.copy()
        if _is_windows():
            for _var_var_7, _var_var_8 in WINDOWS_READONLY_COMMANDS_WITH_SUBCOMMANDS.items():
                if _var_var_7 in self.subcommand_whitelist:
                    self.subcommand_whitelist[_var_var_7].update(_var_var_8)
                self.subcommand_whitelist[_var_var_7] = _var_var_8.copy()
        if custom_whitelist is None:
            custom_whitelist = self._load_config_from_file()
        if custom_whitelist:
            if 'simple' in custom_whitelist:
                self.simple_commands.update(custom_whitelist['simple'])
            if 'with_subcommands' in custom_whitelist:
                for _var_var_7, _var_var_8 in custom_whitelist['with_subcommands'].items():
                    if _var_var_7 in self.subcommand_whitelist:
                        self.subcommand_whitelist[_var_var_7].update(_var_var_8)
                    self.subcommand_whitelist[_var_var_7] = set(_var_var_8)
        self._simple_commands_lower = self.simple_commands()
        self._write_commands_lower = self.write_commands()
        self._subcommand_whitelist_lower = self.subcommand_whitelist.items()()

    def _load_config_from_file(self):
        _var_var_12 = os.path.join(get_working_directory(), '.verdent_permissions.json')
        _var_var_13 = os.path.expanduser('~/.verdent/.verdent_permissions.json')
        if os.path.exists(_var_var_12):
            return _var_var_12
        _var_var_14 = _var_var_13
        if not os.path.exists(_var_var_14):
            pass
        else:
            pass
        try:
            with open(_var_var_14, 'r') as _var_var_15:
                _var_var_16 = json.load(_var_var_15)
        if not None:
            _var_var_16.get('readonly_commands', None)
        except Exception:
            logger.warning(f"Failed to load readonly commands config: {_var_var_17}")

    def is_readonly_command(self, command):
        if not (command and command.strip()):
            return False
        else:
            _var_var_18 = command.strip()
            if _is_windows():
                if self._has_scriptblock(_var_var_18):
                    return False
                _var_var_19 = _preprocess_cmd_caret_escape(_var_var_18)
            else:
                _var_var_19 = _var_var_18
            _var_var_20 = _extract_redirect_targets(_var_var_19)
            if _is_windows():
                for _var_var_21 in _var_var_20:
                    return list
                for _var_var_21 in _var_var_20:
                    if _var_var_21:
                        return False
                    if _has_unquoted_substitution(_var_var_19):
                        return False
                    if _has_pipe(_var_var_19):
                        return self._check_pipeline_readonly(_var_var_19)
                    if self._has_chain_operators(_var_var_19):
                        return self._check_chain_readonly(_var_var_19)
                return self._check_single_command_readonly(_var_var_18)

    def _has_scriptblock(self, command):
        from dynamic_env_status import detect_shell
        _var_var_24 = detect_shell()
        _var_var_25 = _var_var_24 in ('powershell', 'pwsh')
        _var_var_26 = self._extract_first_token_basename(command)
        # UNKNOWN OPCODE: SET_UPDATE 1  (offset 122)
        _var_var_27 = frozenset({'pwsh', 'powershell', 'pwsh.exe', 'powershell.exe'})
        # UNKNOWN OPCODE: SET_UPDATE 1  (offset 130)
        _var_var_28 = frozenset({'sc', 'cmd', 'git', 'net', 'npm', 'pip', 'reg', 'curl', 'node', 'type', 'netsh', 'where', 'python', 'findstr', 'ipconfig', 'tasklist', 'systeminfo', 'sc.exe', 'cmd.exe', 'git.exe', 'net.exe', 'npm.cmd', 'pip.exe', 'reg.exe', 'curl.exe', 'node.exe', 'netsh.exe', 'where.exe', 'python.exe', 'findstr.exe', 'ipconfig.exe', 'tasklist.exe', 'systeminfo.exe'})
        if _var_var_25:
            if _var_var_26 in _var_var_28:
                return False
            return {}
        if _var_var_26 not in _var_var_27:
            if not self._contains_powershell_call(command):
                return False
        _var_var_1 = False
        _var_var_2 = False
        _var_var_3 = 0
        _var_var_29 = {'cmd', 'cmd.exe'}
        _var_var_30 = _is_windows() and _var_var_26 in _var_var_29
        if _var_var_3 < len(command):
            _var_var_4 = command[_var_var_3]
            if _var_var_30:
                if _var_var_4 == '^':
                    if _var_var_3 + 1 < len(command):
                        if command[_var_var_3 + 1] == '"':
                            _var_var_3 += 2
            if _var_var_4 == "'":
                if not _var_var_2:
                    _var_var_1 = not _var_var_1
        if _var_var_4 == '"':
            if not _var_var_1:
                _var_var_2 = not _var_var_2
        if not _var_var_1:
            if not _var_var_2:
                if _var_var_4 in '{}':
                    return True
        _var_var_3 += 1
        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 130 (to 352)  (offset 610)
        return False

    def _extract_first_token_basename(self, command):
        import ntpath as _var_var_31
        import posixpath as _var_var_32
        _var_var_7 = command.strip()
        if not _var_var_7:
            return ''
        if _var_var_7[0] in ('"', "'"):
            _var_var_33 = _var_var_7[0]
            _var_var_34 = _var_var_7.find(_var_var_33, 1)
            if _var_var_34 != -1:
                _var_var_35 = _var_var_7[1:_var_var_34]
            if _var_var_7[1:].split():
                return _var_var_7[1:].split()[0]
            _var_var_35 = _var_var_7[1:]
        if _var_var_7.split():
            return _var_var_7.split()[0]
        _var_var_35 = _var_var_7
        _var_var_36 = _var_var_31.basename(_var_var_35)
        _var_var_36 = _var_var_32.basename(_var_var_36)
        return _var_var_36.lower()

    def _contains_powershell_call(self, command):
        _var_var_37 = command.lower()
        _var_var_38 = ('powershell', 'pwsh')
        for _var_var_39 in _var_var_38:
            if _var_var_39 in _var_var_37:
                return True
        return False

    def _has_chain_operators(self, command):
        _var_var_1 = False
        _var_var_2 = False
        _var_var_3 = 0
        if _var_var_3 < len(command):
            _var_var_4 = command[_var_var_3]
            if _var_var_4 == "'":
                if not _var_var_2:
                    _var_var_1 = not _var_var_1
        if _var_var_4 == '"':
            if not _var_var_1:
                _var_var_2 = not _var_var_2
        if not _var_var_1:
            if not _var_var_2:
                if command[_var_var_3:_var_var_3 + 2] in ('&&', '||'):
                    return True
                if _var_var_4 == ';':
                    if _var_var_3 + 1 >= len(command) or command[_var_var_3 + 1] != ';':
                        return True
                if _is_windows():
                    if _var_var_4 == '&':
                        if _var_var_3 + 1 >= len(command) or command[_var_var_3 + 1] != '&':
                            return True
        _var_var_3 += 1
        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 220 (to 84)  (offset 522)
        return False

    def _check_pipeline_readonly(self, command):
        _var_var_40 = self._split_by_pipe(command)
        return list(_var_var_40())

    def _check_chain_readonly(self, command):
        _var_var_40 = self._split_by_chain_operators(command)
        return list(_var_var_40())

    def _check_single_command_readonly(self, command):
        if not command:
            return True
        _var_var_42 = _extract_base_command(command)
        if not _var_var_42:
            return True
        if _is_windows():
            _var_var_43 = _var_var_42.lower()
            if _var_var_43 in WINDOWS_PARAM_LEVEL_COMMANDS:
                _var_var_44 = command[len(_var_var_42):].strip()
                return WINDOWS_PARAM_LEVEL_COMMANDS[_var_var_43](_var_var_44)
            if _var_var_43 in self._write_commands_lower:
                return False
            if _var_var_43 in self._simple_commands_lower:
                return True
            if _var_var_43 in self._subcommand_whitelist_lower:
                _var_var_40 = command.split()
                if _var_var_40:
                    if '=' in _var_var_40[0]:
                        if not _var_var_40[0].startswith('-'):
                            _var_var_40.pop(0)
                            if _var_var_40:
                                if '=' in _var_var_40[0]:
                                    # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_FALSE 60 (to 602)  (offset 720)
            if len(_var_var_40) > 1:
                _var_var_45 = _var_var_40[1].lower()
                if _var_var_45 in self._subcommand_whitelist_lower[_var_var_43]:
                    return True
                if _var_var_43 in SUBCOMMAND_READONLY_ARGS:
                    if _var_var_45 in SUBCOMMAND_READONLY_ARGS[_var_var_43]:
                        _var_var_46 = SUBCOMMAND_READONLY_ARGS[_var_var_43][_var_var_45]
                        _var_var_47 = _var_var_40[2:]
                        if not _var_var_47:
                            # UNKNOWN OPCODE: SET_UPDATE 1  (offset 986)
                            _var_var_48 = frozenset({'tag', 'branch', 'remote'})
                            return _var_var_45 in _var_var_48
                    for _var_var_49 in _var_var_47:
                        _var_var_50 = _var_var_49.lower()
                        if _var_var_50 in _var_var_46 or _var_var_50.startswith('--get'):
                            return True
                    return False
        return {}
        if _var_var_42 in self.write_commands:
            return False
        if _var_var_42 in self.simple_commands:
            return True
        if _var_var_42 in self.subcommand_whitelist:
            _var_var_40 = command.split()
            if _var_var_40:
                if '=' in _var_var_40[0]:
                    if not _var_var_40[0].startswith('-'):
                        _var_var_40.pop(0)
                        if _var_var_40:
                            if '=' in _var_var_40[0]:
                                # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_FALSE 60 (to 1448)  (offset 1566)
        if len(_var_var_40) > 1:
            _var_var_51 = _var_var_40[1]
            if _var_var_51 in self.subcommand_whitelist[_var_var_42]:
                return True
            if _var_var_42 in SUBCOMMAND_READONLY_ARGS:
                if _var_var_51 in SUBCOMMAND_READONLY_ARGS[_var_var_42]:
                    _var_var_46 = SUBCOMMAND_READONLY_ARGS[_var_var_42][_var_var_51]
                    _var_var_47 = _var_var_40[2:]
                    if not _var_var_47:
                        # UNKNOWN OPCODE: SET_UPDATE 1  (offset 1796)
                        _var_var_48 = frozenset({'tag', 'branch', 'remote'})
                        return _var_var_51 in _var_var_48
                for _var_var_49 in _var_var_47:
                    if _var_var_49 in _var_var_46 or _var_var_49.startswith('--get'):
                        return True
                return False
        logger.debug(f"Unknown command {_var_var_42}, marking as non-readonly")
        return False

    def _split_by_pipe(self, command):
        _var_var_40 = []
        _var_var_52 = []
        _var_var_1 = False
        _var_var_2 = False
        _var_var_3 = 0
        if _var_var_3 < len(command):
            _var_var_4 = command[_var_var_3]
            if _var_var_4 == "'":
                if not _var_var_2:
                    _var_var_1 = not _var_var_1
                    _var_var_52.append(_var_var_4)
            else:
                pass
            if _var_var_4 == '"':
                if not _var_var_1:
                    _var_var_2 = not _var_var_2
                    _var_var_52.append(_var_var_4)
            else:
                pass
            if _var_var_4 == '|':
                if not _var_var_1:
                    if not _var_var_2:
                        if _var_var_3 + 1 < len(command):
                            if command[_var_var_3 + 1] == '|':
                                _var_var_52.append(_var_var_4)
                                _var_var_52.append(command[_var_var_3 + 1])
                                _var_var_3 += 1
                        else:
                            _var_var_40.append(''.join(_var_var_52))
                            _var_var_52 = []
                            _var_var_3 += 1
        _var_var_52.append(_var_var_4)
        _var_var_3 += 1
        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 272 (to 94)  (offset 634)
        if _var_var_52:
            _var_var_40.append(''.join(_var_var_52))
        return _var_var_40

    def _split_by_chain_operators(self, command):
        _var_var_40 = []
        _var_var_52 = []
        _var_var_1 = False
        _var_var_2 = False
        _var_var_3 = 0
        if _var_var_3 < len(command):
            _var_var_4 = command[_var_var_3]
            if _var_var_4 == "'":
                if not _var_var_2:
                    _var_var_1 = not _var_var_1
                    _var_var_52.append(_var_var_4)
            else:
                pass
            if _var_var_4 == '"':
                if not _var_var_1:
                    _var_var_2 = not _var_var_2
                    _var_var_52.append(_var_var_4)
            else:
                pass
            if not _var_var_1:
                if not _var_var_2:
                    if command[_var_var_3:_var_var_3 + 2] in ('&&', '||'):
                        _var_var_40.append(''.join(_var_var_52))
                        _var_var_52 = []
                        _var_var_3 += 2
                    if _var_var_4 == ';':
                        if _var_var_3 + 1 >= len(command) or command[_var_var_3 + 1] != ';':
                            _var_var_40.append(''.join(_var_var_52))
                            _var_var_52 = []
                            _var_var_3 += 1
                    if _is_windows():
                        if _var_var_4 == '&':
                            if _var_var_3 + 1 >= len(command) or command[_var_var_3 + 1] != '&':
                                _var_var_40.append(''.join(_var_var_52))
                                _var_var_52 = []
                                _var_var_3 += 1
                            _var_var_52.append(_var_var_4)
                    else:
                        _var_var_52.append(_var_var_4)
        _var_var_3 += 1
        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 433 (to 94)  (offset 956)
        if _var_var_52:
            _var_var_40.append(''.join(_var_var_52))
        return _var_var_40

_default_detector = None

def get_readonly_detector(custom_config):
    if _default_detector is None:
        _default_detector = BashReadonlyDetector(custom_config)
    return _default_detector


def is_readonly_command(command, custom_config):
    _var_var_53 = get_readonly_detector(custom_config)
    return _var_var_53.is_readonly_command(command)