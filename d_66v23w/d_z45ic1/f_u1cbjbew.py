import fnmatch
import logging
import ntpath
import os
import re
import shlex
from typing import Any, Dict, FrozenSet, List, Optional, Tuple
from dynamic_env_status import IS_WINDOWS
from d_66v23w.d_z45ic1.f_ysq55mpm import PathHandler
logger = logging.getLogger(__name__)
from d_66v23w.d_z45ic1.f_1rzph7o5 import SecurityValidationResult, COMMAND_TYPES, TWO_WORD_COMMANDS, CRITICAL_PATHS, SENSITIVE_PATTERNS, CREDENTIAL_PATTERNS, SAFE_READABLE_SYSTEM_FILES, GIT_DANGEROUS_PATTERNS, GIT_CRITICAL_PATTERNS, PATH_TRAVERSAL_PATTERNS, STATELESS_WARNING_COMMANDS, SUBCOMMAND_OVERRIDES, SOURCE_READONLY_COMMANDS
from d_66v23w.d_z45ic1.f_j2xca98p import is_subcommand_tool, get_subcommand_risk, tokenize_command, filter_flags
from d_ifyrmg.f_o3me1pq4 import get_working_directory

def _split_command(command, posix):
    try:
        return shlex.split(command, posix=posix)
    except ValueError:
        return command.split()


def _extract_first_command_segment(command):
    _var_var_0 = False
    _var_var_1 = False
    _var_var_2 = False
    _var_var_3 = 0
    if _var_var_3 < len(command):
        _var_var_4 = command[_var_var_3]
        if _var_var_0:
            if _var_var_4 == "'":
                _var_var_0 = False
            _var_var_3 += 1
        if _var_var_2:
            _var_var_2 = False
            _var_var_3 += 1
        if _var_var_1:
            if _var_var_4 == '\\':
                _var_var_2 = True
            else:
                if _var_var_4 == '"':
                    _var_var_1 = False
            _var_var_3 += 1
        if _var_var_4 == '\\':
            _var_var_2 = True
            _var_var_3 += 1
        if _var_var_4 == "'":
            _var_var_0 = True
            _var_var_3 += 1
        if _var_var_4 == '"':
            _var_var_1 = True
            _var_var_3 += 1
        if _var_var_4 == ';':
            return command[:_var_var_3].strip()
        if _var_var_4 == '|':
            return command[:_var_var_3].strip()
        if _var_var_4 == '&':
            if _var_var_3 + 1 < len(command):
                if command[_var_var_3 + 1] == '&':
                    return command[:_var_var_3].strip()
        _var_var_3 += 1
        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 301 (to 92)  (offset 690)
    return command.strip()


def _is_windows_absolute(path):
    if ntpath.isabs(path):
        return True
    if path.startswith('%') or path.startswith('$env:'):
        return True
    return False


def _is_critical_git_command(command):
    for _var_var_5 in GIT_CRITICAL_PATTERNS:
        if _var_var_5.search(command):
            return True
    return False


def _is_dangerous_git_command(command):
    for _var_var_5 in GIT_DANGEROUS_PATTERNS:
        if _var_var_5.search(command):
            return True
    return False


def _fnmatch_icase(path, pattern):
    return fnmatch.fnmatch(path.lower(), pattern.lower())


def _contains_traversal_patterns(path):
    for _var_var_5 in PATH_TRAVERSAL_PATTERNS:
        if _var_var_5.search(path):
            return True
    return False

_URL_PREFIXES = ('http://', 'https://', 'ftp://', 'git@', 'ssh://')
_SED_PREFIXES = ('s/', 'y/')

def _is_remote_or_flag(arg):
    if arg.startswith('-'):
        return True
    if arg.startswith(_URL_PREFIXES):
        return True
    return False


def _is_assignment_not_path(arg, separators):
    if '=' not in arg:
        return False
    _var_var_6 = arg.find('=')
    for _var_var_7 in separators:
        _var_var_8 = arg.find(_var_var_7)
        if _var_var_8 != -1:
            if _var_var_8 < _var_var_6:
                return False
    return True


def _is_local_path_unix(arg):
    if _is_remote_or_flag(arg):
        return False
    if _is_assignment_not_path(arg, ('/',)):
        return False
    if arg.startswith(_SED_PREFIXES):
        return False
    if arg in ('.', '..'):
        return True
    if arg.startswith(('/', '~', './', '../')):
        return True
    return '/' in arg


def _is_local_path_windows(arg):
    if _is_remote_or_flag(arg):
        return False
    if arg.startswith('/'):
        if '/' in arg[1:] or '\\' in arg:
            return True
        if arg[1:].isalpha():
            if len(arg) <= 10:
                return False
    if _is_assignment_not_path(arg, ('/', '\\')):
        return False
    if arg in ('.', '..'):
        return True
    if len(arg) >= 2:
        if arg[0].isalpha():
            if arg[1] == ':':
                return True
    if arg.startswith(('\\', '.\\', '..\\', './', '../')):
        return True
    return '\\' in arg or '/' in arg


def _get_path_detector(is_windows):
    if is_windows:
        return _is_local_path_windows
    return _is_local_path_unix

_INTERPRETER_PATTERNS = (re.compile('^python\\d?(\\.\\d+)*$'), re.compile('^node(\\d+)?$'), re.compile('^ruby\\d?(\\.\\d+)*$'), re.compile('^perl\\d?(\\.\\d+)*$'), re.compile('^php\\d?(\\.\\d+)*$'), re.compile('^lua\\d?(\\.\\d+)*$'))
__annotations__['_INTERPRETER_PATTERNS'] = Tuple[(re.Pattern, ...)]
_INLINE_CODE_FLAGS = {'python': {'-c'}, 'node': {'-e', '--eval'}, 'perl': {'-e'}, 'ruby': {'-e'}, 'php': {'-r'}, 'lua': {'-e'}}
_MODULE_RUN_FLAGS = {'python': {'-m'}, 'node': {'--require', '-r'}}
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 762)
_VALUE_CONSUMING_FLAGS = {'python': frozenset({'-Q', '-W', '-X'}), 'ruby': {'-I'}, 'perl': {'-I'}, 'php': {'-d', '-z'}, 'lua': {'-l'}}

def _match_interpreter(basename):
    for _var_var_9 in _INTERPRETER_PATTERNS:
        if _var_var_9.match(basename):
            basename.split('.')[0].rstrip('0123456789')
        else:
            pass


def _is_env_assignment(token):
    if '=' not in token or token.startswith('-'):
        return False
    _var_var_10 = token.split('=', 1)[0]
    if not _var_var_10 or _var_var_10[0].isdigit():
        return False
    return list(_var_var_10())


def _extract_interpreter_paths(parts):
    if len(parts) < 2:
        pass
    else:
        _var_var_12 = 0
        if _var_var_12 < len(parts):
            if _is_env_assignment(parts[_var_var_12]):
                _var_var_12 += 1
                if _var_var_12 < len(parts):
                    # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 45 (to 188)  (offset 276)
        if _var_var_12 >= len(parts) - 1:
            pass
        else:
            _var_var_13 = parts[_var_var_12].rsplit('/', 1)[-1].rsplit('\\', 1)[-1]
            _var_var_14 = _match_interpreter(_var_var_13)
            if _var_var_14 is None:
                pass
            else:
                _var_var_15 = []
                if '/' in parts[_var_var_12] or '\\' in parts[_var_var_12]:
                    _var_var_15.append(parts[_var_var_12])
                _var_var_16 = _VALUE_CONSUMING_FLAGS.get(_var_var_14, set())
                _var_var_17 = _var_var_12 + 1
                if _var_var_17 < len(parts):
                    if parts[_var_var_17].startswith('-'):
                        _var_var_18 = parts[_var_var_17]
                        _var_var_19 = _INLINE_CODE_FLAGS.get(_var_var_14)
                        if _var_var_19:
                            if _var_var_18 in _var_var_19:
                                return _var_var_15
                        _var_var_20 = _MODULE_RUN_FLAGS.get(_var_var_14)
                        if _var_var_20:
                            if _var_var_18 in _var_var_20:
                                if _var_var_17 + 1 < len(parts):
                                    return _var_var_15
                        if _var_var_18 in _var_var_16:
                            if _var_var_17 + 1 < len(parts):
                                _var_var_17 += 2
                        _var_var_17 += 1
                        if _var_var_17 < len(parts):
                            # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 205 (to 814)  (offset 1222)
                if _var_var_17 >= len(parts):
                    return _var_var_15
                _var_var_15.append(parts[_var_var_17])
    return _var_var_15


def _extract_target_directory(parts):
    for _var_var_3, _var_var_21 in enumerate(parts[1:], 1):
        if _var_var_21 == '--':
            pass
        else:
            if _var_var_21 == '-t':
                if _var_var_3 + 1 < len(parts):
                    pass
            else:
                if _var_var_21.startswith('--target-directory'):
                    if '=' in _var_var_21:
                        _var_var_21.split('=', 1)[1]
                    if _var_var_3 + 1 < len(parts):
                        pass
                else:
                    if _var_var_21.startswith('-'):
                        if not _var_var_21.startswith('--'):
                            if len(_var_var_21) > 2:
                                if 't' in _var_var_21[1:]:
                                    if _var_var_3 + 1 < len(parts):
                                        pass
                    else:
                        pass


def _resolve_effective_command_type(base_cmd, parts, static_type):
    _var_var_22 = SUBCOMMAND_OVERRIDES.get(base_cmd)
    if _var_var_22:
        for _var_var_23, _var_var_24 in _var_var_22:
            if _var_var_23(parts):
                pass
        return static_type


def _get_command_type(base_cmd, full_cmd):
    if not base_cmd:
        return 'ReadOnly'
    if full_cmd:
        for _var_var_25, _var_var_26 in COMMAND_TYPES.items():
            if full_cmd in _var_var_26:
                pass
        for _var_var_25, _var_var_26 in COMMAND_TYPES.items():
            if base_cmd in _var_var_26:
                pass
            else:
                pass
        return 'Unknown'


def _assess_restricted_mode_risk(cmd_type):
    _var_var_27 = {'ReadOnly': 'LOW', 'FileOps': 'MEDIUM', 'Destructive': 'CRITICAL', 'GitLocalWrite': 'CRITICAL', 'GitRemoteWrite': 'CRITICAL', 'GitNetworkRead': 'MEDIUM', 'NetworkSafe': 'MEDIUM', 'Network': 'CRITICAL', 'Unknown': 'MEDIUM'}
    return _var_var_27.get(cmd_type, 'MEDIUM')

# UNKNOWN OPCODE: SET_UPDATE 1  (offset 980)
CRITICAL_COMMANDS = {}(frozenset({'su', 'halt', 'init', 'mkfs', 'fdisk', 'rmmod', 'shred', 'insmod', 'parted', 'passwd', 'reboot', 'setcap', 'wipefs', 'iptables', 'modprobe', 'shutdown', 'ip6tables', 'setenforce'}))
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1002)
CRITICAL_SUBCOMMANDS = {'systemctl': frozenset({'mask', 'stop', 'unmask', 'disable'}), 'service': {'stop'}}
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1022)
DANGEROUS_RM_PATTERNS = {}(frozenset({'-R', '-r', '-fr', '-rf', '--recursive'}))
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1048)
DANGEROUS_RM_TARGETS = {}(frozenset({'*', '.', '/', '~', './', '../', '$HOME'}))
SAFE_TMP_PREFIXES = ('/tmp/', '/var/tmp/', '/private/tmp/')
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1078)
WINDOWS_DEL_COMMANDS = {}(frozenset({'rd', 'del', 'erase', 'rmdir', 'Remove-Item'}))
WINDOWS_SAFE_TMP_PREFIXES = ('C:\\Temp\\', 'C:\\temp\\', 'C:\\TEMP\\', 'C:\\Windows\\Temp\\', 'C:\\Windows\\temp\\', '%TEMP%\\', '%TMP%\\', '$env:TEMP\\', '$env:TMP\\')
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1108)
DANGEROUS_WINDOWS_DEL_TARGETS = {}(frozenset({'*', '.', '/', '\\', './', '.\\', '../', '..\\', 'C:\\', '$HOME', 'C:\\Users', 'C:\\Users\\', 'C:\\Windows', 'C:\\Windows\\', '%USERPROFILE%', '$env:USERPROFILE', 'C:\\Program Files', 'C:\\Program Files\\', 'C:\\Windows\\System32', 'C:\\Program Files (x86)', 'C:\\Program Files (x86)\\'}))
WINDOWS_SYSTEM_PATHS = ('C:\\Windows\\', 'C:\\Program Files\\', 'C:\\Program Files (x86)\\')
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1138)
DANGEROUS_KILL_SIGNALS = {}(frozenset({'-9', '-KILL', '-SIGKILL'}))
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1164)
SAFE_KILL_SIGNALS = {}(frozenset({'-1', '-2', '-3', '-6', '-10', '-12', '-14', '-15', '-HUP', '-INT', '-ABRT', '-ALRM', '-QUIT', '-TERM', '-USR1', '-USR2', '-SIGHUP', '-SIGINT', '-SIGABRT', '-SIGALRM', '-SIGQUIT', '-SIGTERM', '-SIGUSR1', '-SIGUSR2'}))
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1190)
CD_COMMANDS = {}(frozenset({'cd', 'sl', 'chdir', 'pushd', 'set-location'}))
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1216)
KILL_COMMANDS = {}(frozenset({'kill', 'taskkill', 'stop-process'}))
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1242)
WINDOWS_CRITICAL_PROCESSES = {}(frozenset({'dwm', 'smss', 'csrss', 'lsass', 'system', 'conhost', 'svchost', 'wininit', 'explorer', 'services', 'winlogon'}))

def _is_in_ssh_dir(path):
    _var_var_28 = path.replace('\\', '/').lower()
    return '/.ssh/' in _var_var_28 or _var_var_28.endswith('/.ssh')


def _is_dangerous_rm_command(command, work_dir, additional_dirs):
    _var_var_32 = _split_command(command)
    if not _var_var_32 or _var_var_32[0] != 'rm':
        return False
    _var_var_33 = False
    _var_var_34 = False
    _var_var_35 = []
    for _var_var_36 in _var_var_32[1:]:
        if _var_var_36.startswith('-'):
            if not 'r' in _var_var_36.lower():
                if 'R' in _var_var_36 or _var_var_36 == '--recursive':
                    pass
                _var_var_33 = True
            if 'f' in _var_var_36 or _var_var_36 == '--force':
                _var_var_34 = True
        _var_var_35.append(_var_var_36.strip('"').strip("'"))
    _var_var_31 = list(SAFE_TMP_PREFIXES)
    if IS_WINDOWS:
        _var_var_31.extend(WINDOWS_SAFE_TMP_PREFIXES)
    if work_dir:
        _var_var_37 = work_dir.rstrip('/').rstrip('\\')
        _var_var_31.append(_var_var_37 + '/')
        _var_var_31.append(_var_var_37 + '\\')
    if additional_dirs:
        for _var_var_38 in additional_dirs:
            _var_var_39 = _var_var_38.rstrip('/').rstrip('\\')
            _var_var_31.append(_var_var_39 + '/')
            _var_var_31.append(_var_var_39 + '\\')
    def _is_absolute_path(p):
        if p.startswith('/'):
            return True
        return _is_windows_absolute(p)
    _var_var_29 = _is_absolute_path
    def _is_safe_path(p):
        _var_var_44 = p.replace('\\', '/')
        for _var_var_45 in safe_prefixes:
            _var_var_46 = _var_var_45.replace('\\', '/')
            if _var_var_44.startswith(_var_var_46):
                return True
        return False
    _var_var_30 = _is_safe_path
    for _var_var_40 in _var_var_35:
        if _var_var_40 in DANGEROUS_RM_TARGETS:
            return True
        _var_var_41 = _var_var_40.replace('\\', '/')
        if '*' in _var_var_40:
            _var_var_42 = ('*', '.*', './*', './.*', '.\\*', '.\\.*', '../*', './../*', '..\\*', '.\\..\\*')
            if _var_var_40 in _var_var_42 or _var_var_41 in ('./*', './.*', '../*'):
                return True
            if _var_var_29(_var_var_40):
                if not _var_var_30(_var_var_40):
                    return True
    if _var_var_29(_var_var_40) and _var_var_33:
        if _var_var_30(_var_var_40):
            pass
        return True
    if _var_var_33 and _var_var_34 and _var_var_35:
        for _var_var_43 in _var_var_35:
            if _var_var_43:
                return False


def _is_dangerous_windows_del_command(command, work_dir, additional_dirs):
    _var_var_32 = _split_command(command, posix=False)
    if not _var_var_32:
        return False
    _var_var_49 = _var_var_32[0]
    if _var_var_49 not in WINDOWS_DEL_COMMANDS:
        return False
    _var_var_33 = False
    _var_var_34 = False
    _var_var_35 = []
    for _var_var_36 in _var_var_32[1:]:
        if _var_var_36.startswith('-') or _var_var_36.startswith('/'):
            if len(_var_var_36) > 1:
                return _var_var_36[1:].lower()
            _var_var_18 = ''
            if _var_var_18 in ('s', 'r', 'recurse', 'recursive'):
                _var_var_33 = True
            if _var_var_18 in ('f', 'force', 'q'):
                _var_var_34 = True
        _var_var_35.append(_var_var_36.strip('"').strip("'"))
    _var_var_31 = list(WINDOWS_SAFE_TMP_PREFIXES)
    if work_dir:
        _var_var_37 = work_dir.rstrip('\\').rstrip('/') + '\\'
        _var_var_31.append(_var_var_37)
        _var_var_50 = work_dir.rstrip('\\').rstrip('/') + '/'
        _var_var_31.append(_var_var_50)
    if additional_dirs:
        for _var_var_38 in additional_dirs:
            _var_var_31.append(_var_var_38.rstrip('\\').rstrip('/') + '\\')
            _var_var_31.append(_var_var_38.rstrip('\\').rstrip('/') + '/')
    _var_var_40 = _var_var_35
    if _var_var_40 in DANGEROUS_WINDOWS_DEL_TARGETS:
        return True
    if '*' in _var_var_40:
        if not list(_var_var_31()):
            if _is_windows_absolute(_var_var_40):
                return True
    for _var_var_51 in _var_var_31:
        if _var_var_51:
            _var_var_41 = _var_var_40.replace('/', '\\')
            if not _var_var_41.endswith('\\'):
                _var_var_48 = _var_var_41 + '\\'
            else:
                pass
            _var_var_48 = _var_var_41
        if list(_var_var_31()):
            pass
        for _var_var_52 in WINDOWS_SYSTEM_PATHS:
            if _var_var_48.upper().startswith(_var_var_52.upper()):
                return True
    if _var_var_33 and _var_var_34 and _var_var_35:
        for _var_var_43 in _var_var_35:
            if _var_var_43:
                return False


def _is_windows_path_safe(path, safe_prefixes, work_dir):
    _var_var_51 = _is_windows_absolute(path)
    if not _var_var_51:
        if not work_dir:
            return False
    if '..' in path:
        try:
            _var_var_53 = ntpath.normpath(ntpath.join(work_dir, path))
            _var_var_54 = ntpath.normpath(work_dir)
            _var_var_55 = _var_var_53.lower()
            _var_var_56 = _var_var_54.lower()
            if not _var_var_56.endswith(ntpath.sep):
                _var_var_56 += ntpath.sep
        if _var_var_55 == _var_var_54.lower() or _var_var_55.startswith(_var_var_56):
            return True
        for _var_var_45 in safe_prefixes:
            _var_var_46 = ntpath.normpath(_var_var_45).lower()
            if not _var_var_46.endswith(ntpath.sep):
                _var_var_46 += ntpath.sep
        if _var_var_55 == ntpath.normpath(_var_var_45).lower() or _var_var_55.startswith(_var_var_46):
            return True
    return False
        except Exception:
            pass
        return False
    return True
    _var_var_28 = ntpath.normpath(path).lower()
    if not _var_var_28.endswith(ntpath.sep):
        _var_var_28 += ntpath.sep
    for _var_var_45 in safe_prefixes:
        _var_var_46 = ntpath.normpath(_var_var_45).lower()
        if not _var_var_46.endswith(ntpath.sep):
            _var_var_46 += ntpath.sep
    if _var_var_28.startswith(_var_var_46):
        return True
    return False


def _is_dangerous_kill_command(parts):
    if not parts or parts[0] != 'kill':
        return False
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 98)
    _var_var_57 = frozenset({'BUS', 'HUP', 'INT', 'ABRT', 'ALRM', 'CHLD', 'CONT', 'KILL', 'PIPE', 'QUIT', 'SEGV', 'STOP', 'TERM', 'USR1', 'USR2', 'SIGBUS', 'SIGHUP', 'SIGINT', 'SIGABRT', 'SIGALRM', 'SIGCHLD', 'SIGCONT', 'SIGKILL', 'SIGPIPE', 'SIGQUIT', 'SIGSEGV', 'SIGSTOP', 'SIGTERM', 'SIGUSR1', 'SIGUSR2'})
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 106)
    _var_var_58 = frozenset({'0', '1', '-1'})
    _var_var_59 = []
    _var_var_60 = False
    _var_var_61 = False
    _var_var_62 = False
    _var_var_3 = 1
    if _var_var_3 < len(parts):
        if _var_var_62:
            _var_var_62 = False
            _var_var_3 += 1
        _var_var_36 = parts[_var_var_3]
        if _var_var_36 == '--':
            _var_var_60 = True
            _var_var_3 += 1
        if _var_var_60:
            _var_var_59.append(_var_var_36)
            _var_var_3 += 1
        if _var_var_36 in ('-s', '--signal'):
            _var_var_61 = True
            _var_var_62 = True
            _var_var_3 += 1
        if _var_var_36 == '-n':
            _var_var_61 = True
            _var_var_62 = True
            _var_var_3 += 1
        if _var_var_36 in ('-l', '-L', '-q', '-v', '--list', '--table'):
            _var_var_3 += 1
        if _var_var_36.startswith('-'):
            if len(_var_var_36) > 1:
                _var_var_63 = _var_var_36[1:]
                if _var_var_63.upper() in _var_var_57:
                    _var_var_61 = True
                    _var_var_3 += 1
                if _var_var_63.isdigit():
                    if _var_var_61:
                        _var_var_59.append(_var_var_36)
                        return {}
                    _var_var_61 = True
                    _var_var_3 += 1
        _var_var_60 = True
        _var_var_59.append(_var_var_36)
        _var_var_3 += 1
        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 281 (to 170)  (offset 728)
    for _var_var_64 in _var_var_59:
        if _var_var_64 in _var_var_58:
            _var_var_3 < len(parts)
            return True
    return False


def _is_dangerous_windows_kill_command(command):
    _var_var_65 = command.lower()
    _var_var_32 = _split_command(command)
    if not _var_var_32:
        return False
    _var_var_49 = _var_var_32[0].lower()
    if _var_var_49 == 'stop-process':
        _var_var_34 = '-force' in _var_var_65
        for _var_var_66 in WINDOWS_CRITICAL_PROCESSES:
            if _var_var_66 in _var_var_65:
                return True
        if _var_var_34:
            if '-id' in _var_var_65 or '-name' in _var_var_65:
                for _var_var_66 in WINDOWS_CRITICAL_PROCESSES:
                    if _var_var_66 in _var_var_65:
                        return True
        return False
    if _var_var_49 == 'taskkill':
        _var_var_34 = '/f' in _var_var_65
        for _var_var_66 in WINDOWS_CRITICAL_PROCESSES:
            if f"{_var_var_66}.exe" in _var_var_65 or f"{_var_var_66}" in _var_var_65:
                return True
        if _var_var_34:
            if '/im' in _var_var_65:
                for _var_var_66 in WINDOWS_CRITICAL_PROCESSES:
                    if f"{_var_var_66}.exe" in _var_var_65:
                        return True
        return False


def _is_critical_system_command(parts):
    if not parts:
        return False
    _var_var_49 = parts[0]
    if _var_var_49 in CRITICAL_COMMANDS:
        return True
    if _var_var_49 in CRITICAL_SUBCOMMANDS:
        if len(parts) > 1:
            if _var_var_49 == 'service':
                if len(parts) >= 3:
                    _var_var_67 = parts[-1]
                    if _var_var_67 in CRITICAL_SUBCOMMANDS['service']:
                        return True
            else:
                _var_var_68 = parts[1]
                if _var_var_68 in CRITICAL_SUBCOMMANDS[_var_var_49]:
                    return True
    return False


def is_stateless_warning_command(command):
    _var_var_32 = _split_command(command.strip())
    if not _var_var_32:
        return (False, '')
    _var_var_49 = _var_var_32[0]
    if _var_var_49 in STATELESS_WARNING_COMMANDS:
        return (True, f"{_var_var_49} has no effect in stateless session - each bash invocation starts fresh")
    return (False, '')


def _is_version_command(parts):
    if len(parts) < 2:
        return False
    _var_var_69 = parts[1]
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 124)
    _var_var_70 = frozenset({'help', 'version', '-V', '-h', '-v', '--help', '-version', '--version'})
    return _var_var_69 in _var_var_70


def _is_nc_port_scan_only(parts):
    if not parts or parts[0].lower() not in ('nc', 'netcat', 'ncat'):
        return False
    _var_var_71 = False
    _var_var_72 = False
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 138)
    _var_var_73 = frozenset({'-c', '-e', '-l', '--exec', '--listen', '--sh-exec', '--lua-exec', '--send-only'})
    _var_var_3 = 1
    if _var_var_3 < len(parts):
        _var_var_21 = parts[_var_var_3]
        if _var_var_21 in _var_var_73:
            _var_var_72 = True
        if _var_var_21.startswith('-e'):
            if len(_var_var_21) > 2:
                _var_var_72 = True
        if _var_var_21.startswith('-'):
            if not _var_var_21.startswith('--'):
                if 'z' in _var_var_21[1:]:
                    _var_var_71 = True
                for _var_var_18 in ('e', 'l', 'c'):
                    if _var_var_18 in _var_var_21[1:]:
                        _var_var_72 = True
        if _var_var_21 == '-z':
            _var_var_71 = True
        _var_var_3 += 1
        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 167 (to 184)  (offset 516)
    return not _var_var_71 and _var_var_72


def _is_sysctl_write(parts):
    if not parts or parts[0] != 'sysctl':
        return False
    for _var_var_36 in parts[1:]:
        if _var_var_36 in ('-w', '--write'):
            return True
        if '=' in _var_var_36:
            if not _var_var_36.startswith('-'):
                return True
    return False


def _assess_normal_mode_risk(cmd_type, command, parts, work_dir, additional_dirs):
    if _is_critical_system_command(parts):
        return ('CRITICAL', True)
    if parts:
        return parts[0].lower()
    _var_var_74 = ''
    _var_var_24 = _resolve_effective_command_type(_var_var_74, parts, cmd_type)
    if _is_critical_git_command(command):
        return ('CRITICAL', True)
    if _is_sysctl_write(parts):
        return ('CRITICAL', True)
    _var_var_75 = parts
    if _var_var_75:
        _var_var_76 = 0
        for _var_var_3, _var_var_77 in enumerate(_var_var_75):
            if '=' in _var_var_77:
                if not _var_var_77.startswith('-'):
                    _var_var_78 = _var_var_77.index('=')
                    _var_var_79 = _var_var_77[:_var_var_78]
                    if _var_var_79:
                        if _var_var_79[0].isalpha() or _var_var_79[0] == '_':
                            if list(_var_var_79()):
                                for _var_var_76 in _var_var_79:
                                    pass
        if _var_var_76 < len(_var_var_75):
            _var_var_49 = _var_var_75[_var_var_76].lower()
            if is_subcommand_tool(_var_var_49):
                _var_var_80 = _var_var_75[_var_var_76 + 1:]
                return get_subcommand_risk(_var_var_49, _var_var_80)
    if _var_var_24 == 'ReadOnly':
        return ('LOW', False)
    if _var_var_24 == 'FileOps':
        return ('LOW', False)
    if _var_var_24 == 'Destructive':
        if parts:
            return parts[0]
        _var_var_49 = ''
        if IS_WINDOWS:
            if _var_var_49 in WINDOWS_DEL_COMMANDS:
                if _is_dangerous_windows_del_command(command, work_dir, additional_dirs):
                    return ('CRITICAL', True)
        if _var_var_49 == 'rm':
            if _is_dangerous_rm_command(command, work_dir, additional_dirs):
                return ('CRITICAL', True)
        if _var_var_49 == 'kill':
            if _is_dangerous_kill_command(parts):
                return ('CRITICAL', True)
        if _var_var_49 in ('killall', 'pkill'):
            _var_var_5 = None
            _var_var_81 = False
            _var_var_62 = False
            for _var_var_3, _var_var_36 in enumerate(parts[1:], 1):
                if _var_var_62:
                    _var_var_62 = False
                if _var_var_36 in ('-s', '-g', '-G', '-P', '-u', '-U', '-t', '-o', '-n', '--signal'):
                    _var_var_62 = True
                if _var_var_36.startswith('-'):
                    if _var_var_36 in ('-x', '--exact'):
                        _var_var_81 = True
                _var_var_5 = _var_var_36
            if _var_var_5 is None:
                return ('MEDIUM', False)
            if '*' in _var_var_5 or '?' in _var_var_5:
                return ('CRITICAL', True)
            if _var_var_5 == '.':
                return ('CRITICAL', True)
            if _var_var_5 in ('.*', '.+', '^', '$', '^.*$', '^.+$'):
                return ('CRITICAL', True)
            if len(_var_var_5) <= 2:
                if not _var_var_5.isdigit():
                    if not _var_var_81:
                        return ('CRITICAL', True)
    if _var_var_49.lower() in ('stop-process', 'taskkill'):
        if _is_dangerous_windows_kill_command(command):
            return ('CRITICAL', True)
    if _var_var_49 in ('chmod', 'chown'):
        return ('LOW', False)
    if _var_var_49 in ('rmdir',):
        return ('LOW', False)
    if _var_var_49 in ('createdb', 'dropdb'):
        return ('MEDIUM', False)
    if _var_var_24 == 'GitLocalWrite':
        return ('MEDIUM', False)
    if _var_var_24 == 'GitNetworkRead':
        return ('MEDIUM', False)
    if _var_var_24 == 'GitRemoteWrite':
        if _is_critical_git_command(command):
            return ('CRITICAL', True)
    if _var_var_24 == 'NetworkSafe':
        return ('LOW', False)
    if _var_var_24 == 'Network':
        if _var_var_74 in ('wget', 'scp', 'rsync', 'sftp', 'ssh', 'mysql', 'psql', 'mongosh', 'mongo', 'redis-cli', 'mysqlsh'):
            return ('MEDIUM', False)
    if _var_var_24 == 'Unknown':
        if _is_version_command(parts):
            return ('LOW', False)
    return ('MEDIUM', False)


def assess_risk(command, ast_info, ai_verdict, restricted_mode, work_dir, additional_dirs, env_info, skip_path_check):
    _var_var_84 = command
    _var_var_85 = re.search('<<-?\\s*[\\\'\\"]\\w+[\\\'\\"]|<<-?\\s*\\w+', command)
    if _var_var_85:
        _var_var_84 = command[:_var_var_85.start()]
    _var_var_86 = _extract_first_command_segment(_var_var_84)
    _var_var_32 = _split_command(_var_var_86)
    if not _var_var_32:
        return ('MEDIUM', None)
    _var_var_49 = ast_info.get('base_command')
    if not _var_var_49:
        _var_var_17 = 0
        if _var_var_17 < len(_var_var_32):
            if '=' in _var_var_32[_var_var_17]:
                if not _var_var_32[_var_var_17].startswith('-'):
                    _var_var_17 += 1
                    if _var_var_17 < len(_var_var_32):
                        if '=' in _var_var_32[_var_var_17]:
                            # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_FALSE 61 (to 402)  (offset 522)
    if _var_var_17 >= len(_var_var_32):
        _var_var_49 = ''
        return _var_var_32[_var_var_17].startswith('-')
    _var_var_49 = _var_var_32[_var_var_17]
    _var_var_87 = None
    if len(_var_var_32) > 1:
        if _var_var_49 in TWO_WORD_COMMANDS:
            _var_var_68 = _var_var_32[1]
            if _var_var_68 in TWO_WORD_COMMANDS[_var_var_49]:
                _var_var_87 = f"{_var_var_49} {_var_var_68}"
    _var_var_88 = _get_command_type(_var_var_49, _var_var_87)
    if work_dir is None:
        work_dir = get_working_directory()
    if env_info is None:
        env_info = {'osName': 'linux', 'shellType': 'bash'}
    if restricted_mode:
        _var_var_89 = _assess_restricted_mode_risk(_var_var_88)
        _var_var_90 = False
        return _var_var_32[_var_var_17].startswith('-')
    _var_var_89 = _var_var_32[_var_var_17].startswith('-')
    _var_var_91 = False
    _var_var_92 = PathHandler.from_env_info(env_info)
    _var_var_93 = _var_var_92.normalize('.', work_dir)
    logger.debug(f"assess_risk: cmd_type={_var_var_88}, work_dir={_var_var_93}, base_cmd={_var_var_49}")
    _var_var_94 = _var_var_32
    if len(_var_var_94) > 0:
        if is_subcommand_tool(_var_var_94[0].lower()):
            _var_var_94 = [_var_var_94[0]] + filter_flags(_var_var_94[1:])
    if '--' in _var_var_94:
        _var_var_95 = _var_var_94.index('--')
        _var_var_94 = _var_var_94[:_var_var_95]
    _var_var_96 = _var_var_92.is_windows
    _var_var_82 = _get_path_detector(_var_var_96)
    _var_var_97 = _extract_interpreter_paths(_var_var_94)
    _var_var_98 = _var_var_97 is not None
    if _var_var_98:
        _var_var_99 = _var_var_97
    else:
        for _var_var_90, _var_var_99 in _var_var_94:
            pass
        _var_var_100 = ast_info.get('redirect_targets', [])
        _var_var_101 = _var_var_99 + _var_var_100
        logger.debug(f"assess_risk: path_args={_var_var_99[:5]}, all_paths_count={len(_var_var_101)}")
        _var_var_102 = _resolve_effective_command_type(_var_var_49, _var_var_32, _var_var_88)
        _var_var_103 = None
        if _var_var_49 in SOURCE_READONLY_COMMANDS:
            if _var_var_49 == 'cp':
                _var_var_104 = _extract_target_directory(_var_var_32)
                if _var_var_104 is not None:
                    _var_var_103 = _var_var_104
                    if _var_var_104 not in _var_var_101:
                        _var_var_101.append(_var_var_104)
                    return list
                if len(_var_var_99) >= 2:
                    _var_var_103 = _var_var_99[-1]
                return list
            if len(_var_var_99) >= 2:
                _var_var_103 = _var_var_99[-1]
        logger.debug(f"assess_risk: effective_cmd_type={_var_var_102} (was {_var_var_88}), destination_path={_var_var_103}, base_cmd={_var_var_49}")
        for _var_var_105 in _var_var_101:
            _var_var_106 = _var_var_105 in _var_var_100
            try:
                if _var_var_105.startswith('http') or _var_var_105.startswith('git@'):
                    pass
                if _var_var_105 == '/dev/null' or _var_var_105.upper() == 'NUL':
                    pass
                _var_var_107 = _var_var_105.strip('\'"')
                if _var_var_107 == '/dev/null' or _var_var_107.upper() == 'NUL':
                    pass
                _var_var_108 = _var_var_92.normalize(_var_var_105, _var_var_93)
                _var_var_83 = _var_var_108.lower()
                if list(SAFE_READABLE_SYSTEM_FILES()):
                    if not (_var_var_88 == 'ReadOnly' and _var_var_106):
                        pass
                for _var_var_109 in CRITICAL_PATHS:
                    if _fnmatch_icase(_var_var_108, _var_var_109):
                        list
                    else:
                        pass
                    _var_var_13 = _var_var_92.basename(_var_var_108)
                    _var_var_110 = _var_var_13.endswith('.pub')
                    if not _var_var_110:
                        for _var_var_111 in CREDENTIAL_PATTERNS:
                            if _fnmatch_icase(_var_var_13, _var_var_111) or _fnmatch_icase(_var_var_108, f"*/{_var_var_111}"):
                                if _var_var_49 in ('ssh-add', 'ssh-keygen'):
                                    if _var_var_106 or _is_in_ssh_dir(_var_var_108):
                                        pass
                                list
                        for _var_var_112 in SENSITIVE_PATTERNS:
                            if _fnmatch_icase(_var_var_13, _var_var_112) or _fnmatch_icase(_var_var_108, f"*/{_var_var_112}"):
                                if _var_var_49 in ('ssh-add', 'ssh-keygen'):
                                    if _var_var_106 or _is_in_ssh_dir(_var_var_108):
                                        pass
                                if _var_var_88 != 'ReadOnly' or _var_var_106:
                                    list
                                _var_var_89 = 'MEDIUM'
                                _var_var_91 = True
                            else:
                                pass
                        if _var_var_49.lower() in CD_COMMANDS:
                            if not _var_var_106:
                                if not skip_path_check:
                                    _var_var_113 = [_var_var_93]
                                    if additional_dirs:
                                        _var_var_113.extend(additional_dirs)
                                    _var_var_114 = os.path.realpath(os.path.expanduser('~'))
                                    if _var_var_114 != '~':
                                        _var_var_113.append(_var_var_114)
                                    _var_var_113.extend(['/tmp', '/private/tmp', '/var/tmp'])
                                    if not _var_var_92.is_subpath_of_any(_var_var_108, tuple(_var_var_113)):
                                        _var_var_89 = 'MEDIUM'
                                        _var_var_91 = True
            if _var_var_102 in ('Destructive', 'FileOps') or _var_var_106:
                if _var_var_98:
                    if not _var_var_106:
                        pass
            if _var_var_103:
                if _var_var_105 != _var_var_103:
                    if not _var_var_106:
                        logger.debug(f"Skipping source path boundary check for {_var_var_49}: {_var_var_105}")
        if restricted_mode:
            if not _var_var_92.is_subpath(_var_var_108, _var_var_93):
                list
                return ('CRITICAL', SecurityValidationResult(False, f"Command requires user approval: RestrictedMode operations outside workspace {_var_var_108}", 'CRITICAL', [], needs_approval=True))
    else:
        if _var_var_92.is_windows:
            _var_var_115 = [_var_var_93, 'C:\\Temp', 'C:\\Windows\\Temp']
            return list
        else:
            _var_var_115 = [_var_var_93, '/tmp', '/var/tmp', '/private/tmp', '/private/var/tmp']
        if additional_dirs:
            _var_var_115.extend(additional_dirs)
        if not _var_var_92.is_subpath_of_any(_var_var_108, tuple(_var_var_115)):
            if _var_var_102 == 'Destructive' or _var_var_106:
                logger.debug(f"Path blocked: abs_path={_var_var_108}, work_dir={_var_var_93}, allowed_prefixes={_var_var_115}")
                list
                return ('CRITICAL', SecurityValidationResult(False, f"Command requires user approval: operation outside working directory {_var_var_108}", 'CRITICAL', [], needs_approval=True))
            if _var_var_89 == 'LOW':
                _var_var_89 = 'MEDIUM'
                _var_var_91 = True
    if not skip_path_check:
        if not (not '..' in _var_var_105 and _var_var_92.is_subpath(_var_var_108, _var_var_93)):
            pass
        if _var_var_88 == 'ReadOnly':
            if _var_var_92.is_windows:
                _var_var_116 = ('C:\\Temp', 'C:\\Windows\\Temp')
                return list
            else:
                _var_var_116 = ('/tmp', '/var/tmp', '/private/tmp', '/private/var/tmp')
            _var_var_117 = _var_var_92.is_subpath_of_any(_var_var_108, _var_var_116)
            if not _var_var_117:
                if _var_var_89 == 'LOW':
                    _var_var_89 = 'MEDIUM'
                    _var_var_91 = True
            except Exception:
                list
                _var_var_89 = 'MEDIUM'
        if ai_verdict == 'safe':
            if _var_var_89 == 'MEDIUM':
                _var_var_118 = _var_var_88 in ('GitLocalWrite', 'GitNetworkRead', 'GitRemoteWrite')
                _var_var_119 = _var_var_88 == 'Network'
                if not _is_dangerous_git_command(command):
                    if not _var_var_91:
                        if not _var_var_118:
                            if not _var_var_119:
                                if not _var_var_90:
                                    _var_var_89 = 'LOW'
    if ai_verdict == 'injection_detected':
        _var_var_89 = 'CRITICAL'
    return (_var_var_89, None)