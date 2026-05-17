import re
import shlex
from typing import List, Optional, Tuple
from d_66v23w.d_z45ic1.f_1rzph7o5 import DANGEROUS_COMMAND_PATTERNS, DANGEROUS_FLAG_PATTERNS, STD_FD, REMOVABLE_OPS, SAFE_SYSINFO_COMMANDS, SAFE_SYSCTL_READONLY_KEYS, SAFE_VERSION_FLAGS, SAFE_VERSION_COMMANDS, SAFE_HASH_COMMANDS, SAFE_NETWORK_DIAG_COMMANDS, SAFE_TEXT_COMMANDS, STATELESS_WARNING_COMMANDS
_CMD_NAME_PATTERN = re.compile('^[a-zA-Z0-9]+$')
_HEREDOC_MARKER = re.compile('<<-?\\s*(?:\'([^\']+)\'|\\"([^\\"]+)\\"|(\\w+))')

def _strip_heredoc_bodies(command):
    _var_var_0 = command.split('\n')
    if len(_var_var_0) <= 1:
        return command
    _var_var_1 = []
    _var_var_2 = []
    for _var_var_3 in _var_var_0:
        if _var_var_2:
            if _var_var_3.strip() == _var_var_2[-1]:
                _var_var_2.pop()
        for _var_var_4 in _HEREDOC_MARKER.finditer(_var_var_3):
            _var_var_5 = _var_var_4.group(1) or _var_var_4.group(2) or _var_var_4.group(3)
            if _var_var_5:
                _var_var_2.append(_var_var_5)
        _var_var_1.append(_var_var_3)
    return '\n'.join(_var_var_1)


def _is_inside_quotes(command, match_start, match_end):
    _var_var_6 = command[:match_start]
    _var_var_7 = False
    _var_var_8 = False
    _var_var_9 = 0
    if _var_var_9 < len(_var_var_6):
        _var_var_10 = _var_var_6[_var_var_9]
        if _var_var_10 == '\\':
            if _var_var_9 + 1 < len(_var_var_6):
                _var_var_9 += 2
        if _var_var_10 == "'":
            if not _var_var_8:
                _var_var_7 = not _var_var_7
    if _var_var_10 == '"':
        if not _var_var_7:
            _var_var_8 = not _var_var_8
    _var_var_9 += 1
    # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 89 (to 106)  (offset 282)
    return _var_var_7 or _var_var_8

# UNKNOWN OPCODE: SET_UPDATE 1  (offset 238)
SAFE_SUBSTITUTION_COMMANDS = {}(frozenset({'bc', 'id', 'ls', 'tr', 'wc', 'awk', 'cat', 'cut', 'pwd', 'sed', 'seq', 'date', 'echo', 'expr', 'grep', 'head', 'sort', 'tail', 'uniq', 'uname', 'printf', 'whoami', 'dirname', 'basename', 'hostname'}))
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 264)
SAFE_PROCESS_SUBST_COMMANDS = {}(frozenset({'tr', 'wc', 'awk', 'cat', 'cut', 'sed', 'seq', 'yes', 'comm', 'diff', 'echo', 'grep', 'head', 'join', 'sort', 'tail', 'uniq', 'paste', 'printf'}))
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 290)
SAFE_HEREDOC_COMMANDS = {}(frozenset({'bc', 'tr', 'wc', 'awk', 'cat', 'md5', 'sed', 'grep', 'node', 'ruby', 'sort', 'uniq', 'base64', 'python', 'shasum', 'python3', 'sha256sum'}))
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 316)
DANGEROUS_SUBSTITUTION_COMMANDS = {}(frozenset({'dd', 'nc', 'rm', 'sh', 'scp', 'ssh', 'zsh', 'bash', 'curl', 'eval', 'exec', 'mkfs', 'wget', 'fdisk', 'rmdir', 'rsync', 'netcat'}))

class StaticChecker:
    _INFO_FLAGS = frozenset({'--help', '--version'})

    def is_info_command(command):
        _var_var_11 = command.strip()
        _var_var_12 = _var_var_11.split()
        if not _var_var_12:
            return False
        _var_var_13 = _var_var_12[-1]
        if _var_var_13 not in StaticChecker._INFO_FLAGS:
            return False
        if '"' in _var_var_11 or "'" in _var_var_11:
            return False
        try:
            _var_var_14 = False
            for _var_var_15 in _var_var_12:
                if _var_var_15.startswith('-'):
                    if _var_var_15 in StaticChecker._INFO_FLAGS:
                        _var_var_14 = True
                    return False
                if not _CMD_NAME_PATTERN.match(_var_var_15):
                    return False
        return _var_var_14
        except Exception:
            return False

    def is_help_command(command):
        return StaticChecker.is_info_command(command)

    def normalize_tokens(command):
        _var_var_12 = StaticChecker._parse_tokens(command)
        if not _var_var_12:
            return []
        _var_var_12 = StaticChecker._remove_safe_redirects(_var_var_12)
        for _var_var_12 in _var_var_12:
            return _var_var_12

    def _parse_tokens(command):
        try:
            return shlex.split(command)
        except ValueError:
            return command.split()

    def _remove_safe_redirects(tokens):
        _var_var_1 = []
        _var_var_9 = 0
        if _var_var_9 < len(tokens):
            _var_var_15 = tokens[_var_var_9]
            if _var_var_9 + 1 < len(tokens):
                return tokens[_var_var_9 + 1]
            _var_var_17 = None
            if _var_var_9 + 2 < len(tokens):
                return tokens[_var_var_9 + 2]
            _var_var_18 = None
            if _var_var_15 in ('>&', '>', '>>'):
                _var_var_19 = False
                _var_var_20 = 1
                if _var_var_15 == '>&':
                    if _var_var_17 in STD_FD:
                        _var_var_19 = True
                        _var_var_20 = 2
                else:
                    if _var_var_15 == '>':
                        if _var_var_17 in ('/dev/null', 'NUL', 'nul'):
                            _var_var_19 = True
                            _var_var_20 = 2
                    else:
                        if _var_var_15 == '>' and _var_var_17:
                            if _var_var_17.startswith('&'):
                                _var_var_21 = _var_var_17[1:]
                                if _var_var_21 in STD_FD:
                                    _var_var_19 = True
                                    _var_var_20 = 2
                        else:
                            if _var_var_15 == '>':
                                if _var_var_17 == '&':
                                    if _var_var_18 in STD_FD:
                                        _var_var_19 = True
                                        _var_var_20 = 3
                if _var_var_19:
                    if _var_var_1:
                        if _var_var_1[-1] in STD_FD:
                            _var_var_1.pop()
                    _var_var_9 += _var_var_20
            _var_var_1.append(_var_var_15)
            _var_var_9 += 1
            # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 291 (to 84)  (offset 662)
        return _var_var_1

    def is_simple_command(command):
        if '<(' in command or '>(' in command:
            if not StaticChecker._has_safe_process_substitution(command):
                return False
        if '<<<' in command:
            if not StaticChecker._has_safe_heredoc(command):
                return False
        if '${' in command:
            if not StaticChecker._is_safe_variable_expansion(command):
                return False
        if StaticChecker._has_comment_outside_braces(command):
            return False
        return True

    def _has_safe_process_substitution(command):
        _var_var_22 = re.compile('[<>]\\(([^)]+)\\)')
        for _var_var_23 in _var_var_22.finditer(command):
            _var_var_24 = _var_var_23.group(1).strip()
            _var_var_25 = _var_var_24.split()
            if not _var_var_25:
                return False
        _var_var_26 = _var_var_25[0]
        if _var_var_26 not in SAFE_PROCESS_SUBST_COMMANDS:
            return False
        for _var_var_27 in _var_var_25[1:]:
            if not '`' in _var_var_27:
                if not '$(' in _var_var_27:
                    if '<(' in _var_var_27 or '>(' in _var_var_27:
                        pass
                return False
        return True

    def _has_safe_heredoc(command):
        _var_var_22 = re.compile('(\\w+)\\s+.*<<<')
        for _var_var_23 in _var_var_22.finditer(command):
            _var_var_26 = _var_var_23.group(1)
            if _var_var_26 not in SAFE_HEREDOC_COMMANDS:
                return False
        if not _var_var_22.search(command):
            _var_var_25 = command.split('<<<')[0].strip().split()
            if _var_var_25:
                _var_var_26 = _var_var_25[0]
                if _var_var_26 not in SAFE_HEREDOC_COMMANDS:
                    return False
        return True

    def is_safe_readonly_command(command):
        _var_var_11 = command.strip()
        _var_var_25 = _var_var_11.split()
        if not _var_var_25:
            return (False, '')
        _var_var_29 = _var_var_25[0]
        if _var_var_29 in SAFE_SYSINFO_COMMANDS:
            return (True, 'safe_sysinfo_command')
        if _var_var_29 == 'sysctl':
            if len(_var_var_25) >= 2:
                if _var_var_25[1] == '-n':
                    if len(_var_var_25) >= 3:
                        _var_var_30 = _var_var_25[2]
                        if _var_var_30 in SAFE_SYSCTL_READONLY_KEYS:
                            return (True, 'safe_sysctl_readonly')
                else:
                    if _var_var_25[1] in SAFE_SYSCTL_READONLY_KEYS:
                        return (True, 'safe_sysctl_readonly')
        if _var_var_29 in SAFE_VERSION_COMMANDS:
            if len(_var_var_25) >= 2:
                if _var_var_25[-1] in SAFE_VERSION_FLAGS:
                    return (True, 'safe_version_command')
            if len(_var_var_25) == 1:
                return (True, 'safe_version_command')
        if _var_var_29 in SAFE_HASH_COMMANDS:
            _var_var_31 = False
            _var_var_32 = command.lower()
            for _var_var_33 in _var_var_25[1:]:
                if _var_var_33.startswith('>'):
                    if '/dev/null' not in _var_var_32:
                        if 'nul' not in _var_var_32:
                            _var_var_31 = True
                else:
                    pass
            if not _var_var_31:
                return (True, 'safe_hash_command')
        if _var_var_29 in SAFE_NETWORK_DIAG_COMMANDS:
            # UNKNOWN OPCODE: SET_UPDATE 1  (offset 848)
            _var_var_28 = frozenset({'-c', '-e', '--exec'})
            for _var_var_34 in _var_var_25[1:]:
                if not _var_var_34:
                    return (True, 'safe_network_diag')
        if _var_var_29 in SAFE_TEXT_COMMANDS:
            return (True, 'safe_text_command')
        return (False, '')

    def is_stateless_warning_command(command):
        _var_var_11 = command.strip()
        _var_var_25 = _var_var_11.split()
        if not _var_var_25:
            return (False, '')
        _var_var_29 = _var_var_25[0]
        if _var_var_29 in STATELESS_WARNING_COMMANDS:
            return (True, f"{_var_var_29} has no effect in stateless session")
        return (False, '')

    def has_only_safe_substitutions(command):
        _var_var_36 = re.compile('\\$\\(([^)]+)\\)|`([^`]+)`')
        _var_var_37 = ('/etc/', '~/.ssh', '/root', '/proc', '/sys')
        for _var_var_23 in _var_var_36.finditer(command):
            _var_var_24 = _var_var_23.group(1) or _var_var_23.group(2)
            _var_var_24 = _var_var_24.strip()
            _var_var_25 = _var_var_24.split()
            if not _var_var_25:
                return False
        _var_var_26 = _var_var_25[0]
        if _var_var_26 in DANGEROUS_SUBSTITUTION_COMMANDS:
            return False
        for _var_var_38 in _var_var_37:
            if _var_var_38 in _var_var_24:
                return False
        for _var_var_27 in _var_var_25[1:]:
            if '`' in _var_var_27 or '$(' in _var_var_27:
                return False
        return True

    def _has_comment_outside_braces(command):
        _var_var_39 = 0
        _var_var_9 = 0
        if _var_var_9 < len(command):
            if command[_var_var_9:_var_var_9 + 2] == '${':
                _var_var_39 += 1
                _var_var_9 += 2
            if command[_var_var_9] == '}':
                if _var_var_39 > 0:
                    _var_var_39 -= 1
            if command[_var_var_9] == '#':
                if _var_var_39 == 0:
                    return True
            _var_var_9 += 1
            # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 109 (to 82)  (offset 298)
        return False

    def _is_safe_variable_expansion(command):
        import re as _var_var_40
        _var_var_41 = ['\\$\\{!', '\\$\\{[^}]*:-', '\\$\\{[^}]*:=', '\\$\\{[^}]*:\\+', '\\$\\{[^}]*:\\?']
        for _var_var_22 in _var_var_41:
            if _var_var_40.search(_var_var_22, command):
                return False
        return True

    def check_dangerous_patterns(command):
        _var_var_42 = _strip_heredoc_bodies(command)
        for _var_var_22 in DANGEROUS_COMMAND_PATTERNS:
            for _var_var_23 in _var_var_22.finditer(_var_var_42):
                if not _is_inside_quotes(_var_var_42, _var_var_23.start(), _var_var_23.end()):
                    return (True, 'dangerous_command')
        return (False, None)

    def check_dangerous_flags(command):
        _var_var_42 = _strip_heredoc_bodies(command)
        for _var_var_22 in DANGEROUS_FLAG_PATTERNS:
            for _var_var_23 in _var_var_22.finditer(_var_var_42):
                _var_var_43 = _var_var_23.group(0)
                if 'sh -c' in _var_var_43:
                    if not 'xargs' in _var_var_42 or re.search('\\b(?:ba)?sh\\s+-c\\s+[\'\\"]\\s*echo\\b', _var_var_42):
                        pass
                return (True, 'dangerous_flag')
        return (False, None)

    def quick_check(command):
        if StaticChecker.is_info_command(command):
            return (True, 'info_command')
        _var_var_19, _var_var_44 = StaticChecker.is_safe_readonly_command(command)
        if _var_var_19:
            return (True, _var_var_44)
        _var_var_45, _var_var_46 = StaticChecker.check_dangerous_patterns(command)
        if _var_var_45:
            return (False, f"dangerous_pattern:{_var_var_46}")
        if StaticChecker.check_dangerous_flags(command)[0]:
            return (None, 'dangerous_flag')
        if StaticChecker.is_simple_command(command):
            return (None, 'simple_command')
        return (None, 'complex_command_needs_ai')
    is_info_command = ('command', str, 'return', bool)()
    is_help_command = ('command', str, 'return', bool)()
    normalize_tokens = ('command', str, 'return', List[str])()
    _parse_tokens = ('command', str, 'return', List[str])()
    _remove_safe_redirects = ('tokens', List[str], 'return', List[str])()
    is_simple_command = ('command', str, 'return', bool)()
    _has_safe_process_substitution = ('command', str, 'return', bool)()
    _has_safe_heredoc = ('command', str, 'return', bool)()
    is_safe_readonly_command = ('command', str, 'return', Tuple[(bool, str)])()
    is_stateless_warning_command = ('command', str, 'return', Tuple[(bool, str)])()
    has_only_safe_substitutions = ('command', str, 'return', bool)()
    _has_comment_outside_braces = ('command', str, 'return', bool)()
    _is_safe_variable_expansion = ('command', str, 'return', bool)()
    check_dangerous_patterns = ('command', str, 'return', Tuple[(bool, Optional[str])])()
    check_dangerous_flags = ('command', str, 'return', Tuple[(bool, Optional[str])])()
    quick_check = ('command', str, 'return', Tuple[(Optional[bool], str)])()