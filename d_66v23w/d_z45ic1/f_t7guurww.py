import fnmatch
import re
from typing import Any, Dict, Optional, Tuple
from d_66v23w.d_z45ic1.f_j8cizfrd import _strip_heredoc_bodies
from d_66v23w.d_z45ic1.f_1rzph7o5 import SecurityValidationResult, ValidationCheck, SIMPLE_SAFE_COMMANDS, SENSITIVE_PATTERNS

def _detect_command_structure(command):
    _var_var_0 = {'base_command': '', 'has_pipe': False, 'has_substitution': False, 'redirect_targets': [], 'needs_ai': False, 'is_complex': False}
    _var_var_1 = command.strip()
    if not _var_var_1:
        return _var_var_0
    _var_var_2 = _strip_heredoc_bodies(command)
    if _has_pipe(_var_var_2):
        _var_var_0['has_pipe'] = True
        _var_var_0['is_complex'] = True
    if _has_remote_ssh_payload(command):
        _var_var_0['is_complex'] = True
        _var_var_0['needs_ai'] = True
    if _has_unquoted_substitution(_var_var_2):
        _var_var_0['has_substitution'] = True
        _var_var_0['is_complex'] = True
        _var_var_0['needs_ai'] = True
    _var_var_0['redirect_targets'] = _extract_redirect_targets(command)
    _var_var_0['base_command'] = _extract_base_command(command)
    if _is_complex_syntax(_var_var_2):
        _var_var_0['is_complex'] = True
        _var_var_0['needs_ai'] = True
    return _var_var_0


def _has_remote_ssh_payload(command):
    return bool(re.search('\\bssh\\b(?:\\s+-\\S+(?:\\s+\\S+)*)?\\s+\\S+\\s+[\'"]', command))


def _has_unquoted_substitution(command):
    _var_var_3 = False
    _var_var_4 = False
    _var_var_5 = 0
    if _var_var_5 < len(command):
        _var_var_6 = command[_var_var_5]
        if _var_var_3:
            if _var_var_6 == "'":
                _var_var_3 = False
            _var_var_5 += 1
        if _var_var_4:
            if _var_var_6 == '\\':
                if _var_var_5 + 1 < len(command):
                    _var_var_7 = command[_var_var_5 + 1]
                    if _var_var_7 in ('$', '`', '"', '\\', '\n'):
                        _var_var_5 += 2
            if _var_var_6 == '"':
                _var_var_4 = False
                _var_var_5 += 1
            if command[_var_var_5:_var_var_5 + 3] == '$((':
                _var_var_8 = 2
                _var_var_5 += 3
                if _var_var_5 < len(command):
                    if _var_var_8 > 0:
                        if command[_var_var_5:_var_var_5 + 2] == '))':
                            _var_var_8 -= 1
                            _var_var_5 += 1
                        else:
                            if command[_var_var_5:_var_var_5 + 2] == '((':
                                _var_var_8 += 1
                                _var_var_5 += 1
                        _var_var_5 += 1
                        if _var_var_5 < len(command):
                            # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 85 (to 364)  (offset 532)
            if command[_var_var_5:_var_var_5 + 2] == '$(' or _var_var_6 == '`':
                return True
            _var_var_5 += 1
        if _var_var_6 == '\\':
            if _var_var_5 + 1 < len(command):
                _var_var_5 += 2
        if _var_var_6 == "'":
            _var_var_3 = True
        if _var_var_6 == '"':
            _var_var_4 = True
        if command[_var_var_5:_var_var_5 + 3] == '$((':
            _var_var_8 = 2
            _var_var_5 += 3
            if _var_var_5 < len(command):
                if _var_var_8 > 0:
                    if command[_var_var_5:_var_var_5 + 2] == '))':
                        _var_var_8 -= 1
                        _var_var_5 += 1
                        return _var_var_8 > 0
                    if command[_var_var_5:_var_var_5 + 2] == '((':
                        _var_var_8 += 1
                        _var_var_5 += 1
                    _var_var_5 += 1
                    if _var_var_5 < len(command):
                        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 85 (to 830)  (offset 998)
        if command[_var_var_5:_var_var_5 + 2] == '$(' or _var_var_6 == '`':
            return True
        _var_var_5 += 1
        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 521 (to 88)  (offset 1126)
    return False


def _is_arithmetic_only(command):
    _var_var_9 = command
    if '$((' in _var_var_9:
        _var_var_10 = _var_var_9.find('$((')
        _var_var_8 = 2
        _var_var_5 = _var_var_10 + 3
        if _var_var_5 < len(_var_var_9):
            if _var_var_8 > 0:
                if _var_var_9[_var_var_5:_var_var_5 + 2] == '))':
                    _var_var_8 -= 1
                    _var_var_5 += 1
                else:
                    if _var_var_9[_var_var_5:_var_var_5 + 2] == '((':
                        _var_var_8 += 1
                        _var_var_5 += 1
                _var_var_5 += 1
                if _var_var_5 < len(_var_var_9):
                    # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 85 (to 154)  (offset 322)
        if _var_var_8 == 0:
            _var_var_9 = _var_var_9[:_var_var_10] + _var_var_9[_var_var_5:]
        return _var_var_8 > 0
    return '$(' not in _var_var_9 and '`' not in _var_var_9


def _has_pipe(command):
    _var_var_3 = False
    _var_var_4 = False
    _var_var_5 = 0
    if _var_var_5 < len(command):
        _var_var_6 = command[_var_var_5]
        if _var_var_6 == "'":
            if not _var_var_4:
                _var_var_3 = not _var_var_3
    if _var_var_6 == '"':
        if not _var_var_3:
            _var_var_4 = not _var_var_4
    if _var_var_6 == '|':
        if not _var_var_3:
            if not _var_var_4:
                if _var_var_5 + 1 < len(command):
                    if command[_var_var_5 + 1] == '|':
                        _var_var_5 += 1
                return True
    _var_var_5 += 1
    # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 124 (to 86)  (offset 332)
    return False


def _strip_quoted_content(command):
    _var_var_11 = []
    _var_var_5 = 0
    if _var_var_5 < len(command):
        _var_var_6 = command[_var_var_5]
        if _var_var_6 == '\\':
            if _var_var_5 + 1 < len(command):
                _var_var_11.append(_var_var_6)
                _var_var_11.append(command[_var_var_5 + 1])
                _var_var_5 += 2
        if _var_var_6 == '"':
            _var_var_11.append(_var_var_6)
            _var_var_5 += 1
            if _var_var_5 < len(command):
                if command[_var_var_5] == '\\':
                    if _var_var_5 + 1 < len(command):
                        _var_var_11.append('_')
                        _var_var_5 += 2
                else:
                    if command[_var_var_5] == '"':
                        _var_var_11.append('"')
                        _var_var_5 += 1
                    _var_var_11.append('_')
                    _var_var_5 += 1
                # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 166 (to 372)  (offset 702)
            else:
                pass
        if _var_var_6 == "'":
            _var_var_11.append(_var_var_6)
            _var_var_5 += 1
            if _var_var_5 < len(command):
                if command[_var_var_5] != "'":
                    _var_var_11.append('_')
                    _var_var_5 += 1
                    if _var_var_5 < len(command):
                        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 57 (to 834)  (offset 946)
            if _var_var_5 < len(command):
                _var_var_11.append("'")
                _var_var_5 += 1
        _var_var_11.append(_var_var_6)
        _var_var_5 += 1
        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 525 (to 84)  (offset 1130)
    return ''.join(_var_var_11)


def _extract_redirect_targets(command):
    _var_var_1 = _strip_quoted_content(command)
    _var_var_12 = '(?:>>?|2>>?|&>>?|<)\\s*([^\\s;&|]+)'
    _var_var_13 = []
    for _var_var_14 in re.finditer(_var_var_12, _var_var_1):
        _var_var_15 = _var_var_14.group(1)
        if _var_var_15:
            if not _var_var_15.startswith('-'):
                _var_var_16 = _var_var_14.end(1)
                _var_var_10 = _var_var_14.start(1)
                _var_var_13.append(command[_var_var_10:_var_var_16])
    return _var_var_13


def _extract_base_command(command):
    _var_var_17 = ['&&', '||', ';', '|']
    _var_var_18 = command
    for _var_var_19 in _var_var_17:
        if _var_var_19 in command:
            _var_var_18 = command.split(_var_var_19)[0].strip()
        else:
            pass
    _var_var_18 = _var_var_18.lstrip('({')
    _var_var_20 = _var_var_18.split()
    if _var_var_20:
        if '=' in _var_var_20[0]:
            if not _var_var_20[0].startswith('-'):
                _var_var_20.pop(0)
                if _var_var_20:
                    if '=' in _var_var_20[0]:
                        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_FALSE 60 (to 320)  (offset 438)
    if _var_var_20:
        return _var_var_20[0]
    return ''


def _is_complex_syntax(command):
    _var_var_21 = [';\\s*\\S', '&&', '\\|\\|', '\\$\\{', '\\[\\[', '\\]\\]', '\\bcase\\s+', '\\bif\\s+', '\\bfor\\s+', '\\bwhile\\s+', '\\buntil\\s+', '\\bfunction\\s+', '\\(\\s*\\)']
    for _var_var_12 in _var_var_21:
        if re.search(_var_var_12, command):
            return True
    return False


def analyze_ast(command):
    _var_var_0 = _detect_command_structure(command)
    if not _var_var_0['is_complex']:
        if not _var_var_0['has_substitution']:
            if not _var_var_0['has_pipe']:
                _var_var_22 = command.split()
                if _var_var_22:
                    if '=' in _var_var_22[0]:
                        if not _var_var_22[0].startswith('-'):
                            _var_var_22.pop(0)
                            if _var_var_22:
                                if '=' in _var_var_22[0]:
                                    # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_FALSE 60 (to 240)  (offset 358)
            if not _var_var_22:
                return (None, _var_var_0)
        _var_var_23 = _var_var_22[0]
        if len(_var_var_22) > 1:
            return f"{_var_var_22[0]} {_var_var_22[1]}"
        _var_var_24 = _var_var_23
        if _var_var_23 in SIMPLE_SAFE_COMMANDS or _var_var_24 in SIMPLE_SAFE_COMMANDS:
            if not list((';', '&', '|', '`', '$(', '${')()):
                if _var_var_24 in SIMPLE_SAFE_COMMANDS:
                    return _var_var_22[2:]
                for _var_var_25 in (';', '&', '|', '`', '$(', '${'):
                    _var_var_26 = False
                    for _var_var_27 in _var_var_25:
                        if not '/' in _var_var_27:
                            if '..' in _var_var_27 or _var_var_27.startswith('~'):
                                pass
                            _var_var_26 = True
                            _var_var_22[0].startswith('-')
                        else:
                            for _var_var_28 in SENSITIVE_PATTERNS:
                                if fnmatch.fnmatch(_var_var_27, _var_var_28):
                                    _var_var_26 = True
                                    _var_var_22[0].startswith('-')
                                else:
                                    pass
                            if _var_var_26:
                                _var_var_22[0].startswith('-')
                            else:
                                pass
                        if not _var_var_26:
                            return (SecurityValidationResult(allowed=True, reason='Simple safe command', risk_level='LOW', validation_results=[ValidationCheck(True, 'fast_path', 'simple_safe')]), _var_var_0)
    if not _var_var_0['is_complex']:
        if _var_var_0['has_pipe'] or _var_var_0['has_substitution']:
            pass
        _var_var_0['needs_ai'] = True
    return (None, _var_var_0)