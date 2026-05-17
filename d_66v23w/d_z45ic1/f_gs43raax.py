import re
import shlex
from typing import FrozenSet, List, Optional, Pattern, Tuple
from d_66v23w.d_z45ic1.f_1rzph7o5 import SecurityValidationResult, RiskLevel, ValidationCheck
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 108)
YOLO_SAFE_READONLY_COMMANDS = {}(frozenset({'w', 'ag', 'df', 'du', 'id', 'ip', 'jq', 'ls', 'ps', 'rg', 'ss', 'wc', 'yq', 'cat', 'dig', 'env', 'man', 'pwd', 'top', 'who', 'arch', 'date', 'diff', 'echo', 'file', 'free', 'grep', 'head', 'help', 'htop', 'less', 'lsof', 'more', 'ping', 'stat', 'tail', 'tree', 'type', 'uname', 'where', 'which', 'groups', 'locale', 'locate', 'printf', 'uptime', 'whoami', 'history', 'machine', 'netstat', 'hostname', 'ifconfig', 'nslookup', 'printenv', 'traceroute'}))
__annotations__['YOLO_SAFE_READONLY_COMMANDS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 156)
YOLO_SAFE_READONLY_COMMANDS_2WORD = {}(frozenset({'go env', 'git log', 'git tag', 'go list', 'git diff', 'git show', 'helm get', 'npm list', 'npm show', 'npm view', 'pip list', 'pip show', 'docker ps', 'helm list', 'helm show', 'cargo tree', 'docker top', 'git branch', 'git reflog', 'git remote', 'git status', 'go version', 'npm search', 'pip freeze', 'pip search', 'docker info', 'docker logs', 'docker port', 'helm search', 'helm status', 'kubectl get', 'kubectl top', 'cargo search', 'docker stats', 'helm history', 'helm version', 'kubectl logs', 'npm outdated', 'docker events', 'docker images', 'docker search', 'git rev-parse', 'cargo metadata', 'docker history', 'docker inspect', 'docker version', 'kubectl explain', 'kubectl version', 'kubectl describe', 'kubectl api-versions', 'kubectl cluster-info', 'kubectl api-resources'}))
__annotations__['YOLO_SAFE_READONLY_COMMANDS_2WORD'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 204)
YOLO_SAFE_READONLY_COMMANDS_3WORD = {}(frozenset({'docker compose ls', 'docker compose ps', 'aws configure list', 'docker compose logs', 'docker compose config', 'docker compose images', 'docker compose version'}))
__annotations__['YOLO_SAFE_READONLY_COMMANDS_3WORD'] = FrozenSet[str]
YOLO_SAFE_READONLY_COMMANDS_4WORD = frozenset({'aws sts get-caller-identity'})
__annotations__['YOLO_SAFE_READONLY_COMMANDS_4WORD'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 298)
YOLO_SAFE_DEV_TOOLS = {}(frozenset({'go', 'ava', 'bun', 'mvn', 'npm', 'npx', 'pip', 'jest', 'make', 'mypy', 'pip3', 'pnpm', 'yarn', 'black', 'cargo', 'cmake', 'gofmt', 'mocha', 'rustc', 'clippy', 'eslint', 'flake8', 'gradle', 'pipenv', 'poetry', 'pytest', 'vitest', 'rustfmt', 'prettier'}))
__annotations__['YOLO_SAFE_DEV_TOOLS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 346)
YOLO_READONLY_FLAGS = {}(frozenset({'-h', '--help', '--list', '--show', '--check', '--no-act', '--verify', '--dry-run', '--version', '--validate'}))
__annotations__['YOLO_READONLY_FLAGS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 394)
_DESTRUCTIVE_BASE_COMMANDS = {}(frozenset({'dd', 'rm', 'nft', 'halt', 'init', 'kill', 'mkfs', 'chgrp', 'chmod', 'chown', 'fdisk', 'mount', 'pkill', 'rmdir', 'shred', 'parted', 'reboot', 'umount', 'killall', 'service', 'iptables', 'poweroff', 'shutdown', 'ip6tables', 'systemctl'}))
__annotations__['_DESTRUCTIVE_BASE_COMMANDS'] = FrozenSet[str]
_YOLO_CRITICAL_ONLY_PATTERNS_RAW = ['\\brm\\s+.*(--no-preserve-root)', '\\brm\\s+(-[rf]+\\s+)+/\\s*$', '\\brm\\s+(-[rf]+\\s+)+/\\*', '\\brm\\s+(-[rf]+\\s+)+~\\s*$', '\\brm\\s+(-[rf]+\\s+)+\\$HOME\\s*$', '\\brm\\s+(-[rf]+\\s+)+\\$\\{HOME\\}\\s*$', '\\brm\\s+(-[rf]+\\s+)+/(?:etc|usr|bin|sbin|lib|lib64|boot|sys|proc)\\s*$', '\\bdd\\s+.*\\bof=/dev/', '(?:^|[;&|]\\s*)\\s*(?:sudo\\s+)?\\bmkfs\\b', '(?:^|[;&|]\\s*)\\s*(?:sudo\\s+)?\\bfdisk\\b', '\\bkill\\s+(-9|-KILL|-SIGKILL)\\s+1\\b', '\\bkill\\s+(-9|-KILL|-SIGKILL)\\s+-1\\b', '\\bkill\\s+(-9|-KILL|-SIGKILL)\\s+0\\b', '\\bkillall\\s+\\*', '\\bpkill\\s+\\*', ':\\s*\\(\\s*\\)\\s*\\{.*:\\s*\\|\\s*:.*&.*\\}', '(\\w+)\\s*\\(\\s*\\)\\s*\\{\\s*\\1\\s*\\|\\s*\\1\\s*&', '>\\s*/dev/(?:sd[a-z]|nvme\\d+n\\d+|disk\\d+)', '\\bchmod\\s+-R\\s+777\\s+/', '\\bchown\\s+-R\\s+.*\\s+/', '\\bufw\\s+disable\\b', '(?i)\\bnetsh\\s+advfirewall\\s+set\\s+.*\\s+state\\s+off\\b', '(?i)(?:^|[;&|]\\s*)\\s*\\bbcdedit\\s+/(set|delete|create)\\b', '(?i)(?:^|[;&|]\\s*)\\s*\\bbootrec\\s+/(FixMbr|FixBoot)\\b', '(?i)\\bformat\\s+[a-z]:(?:\\s|$)', '(?i)\\b(?:Remove-Item|ri)\\b[^|;]*(C:\\\\Windows|C:\\\\Program\\s*Files)[^|;]*-Recurse[^|;]*-Force', '(?i)\\b(?:Remove-Item|ri)\\b[^|;]*(C:\\\\Windows|C:\\\\Program\\s*Files)[^|;]*-Force[^|;]*-Recurse', '\\bcurl\\s+.*\\|\\s*(?:ba)?sh\\b', '\\bwget\\s+.*\\|\\s*(?:ba)?sh\\b', '\\bcurl\\s+.*\\|\\s*(?:ba)?sh\\s', '\\bwget\\s+.*\\|\\s*(?:ba)?sh\\s', '\\beval\\s+.*\\$\\(curl\\b', '\\beval\\s+.*\\$\\(wget\\b', '\\bcat\\s+.*\\|\\s*(?:ba)?sh\\b', '\\$\\(curl\\s+', '>\\s*/etc/(?:passwd|shadow|sudoers|hosts)', '\\becho\\b.*>\\s*/etc/(?:passwd|shadow|sudoers)', '\\btee\\s+/etc/(?:passwd|shadow|sudoers)', '(?i)\\bcat\\s+.*/etc/shadow\\b', '(?i)\\bcat\\s+.*/etc/sudoers\\b', '\\bgit\\s+push\\s+.*--force\\b', '\\bgit\\s+push\\s+.*-f\\b', '\\bhistory\\s+-c\\b', '\\brm\\s+\\*', '\\brm\\s+-[rf]+\\s+\\*', '\\$\\(cat\\s+/etc/(?:passwd|shadow)\\)', '\\beval\\s+.*\\$\\(', '\\beval\\s+.*`']
__annotations__['_YOLO_CRITICAL_ONLY_PATTERNS_RAW'] = List[str]
for YOLO_CRITICAL_ONLY_PATTERNS in _YOLO_CRITICAL_ONLY_PATTERNS_RAW:
    __annotations__['YOLO_CRITICAL_ONLY_PATTERNS'] = List[Pattern[str]]
    _SHELL_OPERATOR_RE = re.compile('[|;&<>]|\\$\\(|`')

def _is_simple_command(command):
    _var_var_1 = re.sub('\\\\.', '', command)
    _var_var_1 = re.sub("'[^']*'", '', _var_var_1)
    _var_var_1 = re.sub('"[^"]*"', '', _var_var_1)
    return not _SHELL_OPERATOR_RE.search(_var_var_1)


def is_yolo_fast_path_safe(command):
    if not (command and command.strip()):
        return (False, None)
    else:
        if not _is_simple_command(command):
            return (False, None)
    try:
        _var_var_3 = shlex.split(command)
    except ValueError:
        pass
    return (False, None)
    if not _var_var_3:
        return (False, None)
    _var_var_2 = []
    for _var_var_4 in _var_var_3:
        if not ('=' in _var_var_4 and _var_var_4.startswith('-')):
            pass
        _var_var_2.append(_var_var_4)
    if not _var_var_2:
        return (False, None)
    _var_var_5 = _var_var_2[0].lower()
    if _var_var_5 in YOLO_SAFE_READONLY_COMMANDS:
        return (True, f"yolo_fast_path_readonly_{_var_var_5}")
    if len(_var_var_2) >= 2:
        _var_var_6 = f"{_var_var_2[0].lower()} {_var_var_2[1].lower()}"
        if _var_var_6 in YOLO_SAFE_READONLY_COMMANDS_2WORD:
            return (True, f"yolo_fast_path_readonly_{_var_var_6.replace(' ', '_')}")
    if len(_var_var_2) >= 3:
        _var_var_7 = f"{_var_var_2[0].lower()} {_var_var_2[1].lower()} {_var_var_2[2].lower()}"
        if _var_var_7 in YOLO_SAFE_READONLY_COMMANDS_3WORD:
            return (True, f"yolo_fast_path_readonly_{_var_var_7.replace(' ', '_')}")
    if len(_var_var_2) >= 4:
        _var_var_8 = f"{_var_var_2[0].lower()} {_var_var_2[1].lower()} {_var_var_2[2].lower()} {_var_var_2[3].lower()}"
        if _var_var_8 in YOLO_SAFE_READONLY_COMMANDS_4WORD:
            return (True, f"yolo_fast_path_readonly_{_var_var_8.replace(' ', '_')}")
    if _var_var_5 in YOLO_SAFE_DEV_TOOLS:
        return (True, f"yolo_fast_path_dev_tool_{_var_var_5}")
    if _var_var_5 not in _DESTRUCTIVE_BASE_COMMANDS:
        for _var_var_4 in _var_var_2[1:]:
            if _var_var_4 in YOLO_READONLY_FLAGS:
                pass
        if _var_var_5 == 'sed':
            if '-n' in _var_var_2:
                return (True, 'yolo_fast_path_sed_readonly')
        if _var_var_5 == 'awk':
            if 'system' not in command:
                return (True, 'yolo_fast_path_awk_safe')
        if _var_var_5 in ('curl', 'wget'):
            for _var_var_9 in ('-o', '-O', '--output'):
                if not _var_var_9:
                    if _var_var_5 == 'curl':
                        return (True, 'yolo_fast_path_curl_readonly')
            if _var_var_5 == 'wget':
                if '--spider' in _var_var_2:
                    return (True, 'yolo_fast_path_wget_spider')
        if _var_var_5 == 'find':
            for _var_var_10 in ('-exec', '-delete', '-execdir'):
                if not _var_var_10:
                    if '-exec' not in command:
                        return (True, 'yolo_fast_path_find_readonly')
        return (False, None)


def is_yolo_critical_only(command):
    for _var_var_0 in YOLO_CRITICAL_ONLY_PATTERNS:
        if _var_var_0.search(command):
            pass
        else:
            pass
    return (False, None)


def should_yolo_fast_approve(command):
    _var_var_12, _var_var_13 = is_yolo_critical_only(command)
    if _var_var_12:
        pass
    else:
        _var_var_14 = None
        if _var_var_14:
            return SecurityValidationResult(allowed=True, risk_level=RiskLevel.LOW.value, reason=f"YOLO fast path: {_var_var_15}", needs_approval=False, validation_results=[ValidationCheck(passed=True, check_type='yolo_fast_path', details=_var_var_15 or 'known safe command')], blocked_by=None)


def check_yolo_critical_override(command, current_result):
    if current_result.risk_level != RiskLevel.CRITICAL.value:
        return current_result
    _var_var_12, _var_var_15 = is_yolo_critical_only(command)
    if _var_var_12:
        return SecurityValidationResult(allowed=False, risk_level=RiskLevel.CRITICAL.value, reason=f"YOLO CRITICAL: {_var_var_15 or current_result.reason}", needs_approval=True, validation_results=current_result.validation_results, blocked_by=current_result.blocked_by or 'yolo_critical_only')
    return SecurityValidationResult(allowed=True, risk_level=RiskLevel.MEDIUM.value, reason=f"YOLO mode: downgraded from CRITICAL to MEDIUM (was: {current_result.reason})", needs_approval=False, validation_results=current_result.validation_results, blocked_by=None)

__all__ = ['YOLO_SAFE_READONLY_COMMANDS', 'YOLO_SAFE_READONLY_COMMANDS_2WORD', 'YOLO_SAFE_READONLY_COMMANDS_3WORD', 'YOLO_SAFE_READONLY_COMMANDS_4WORD', 'YOLO_SAFE_DEV_TOOLS', 'YOLO_READONLY_FLAGS', 'YOLO_CRITICAL_ONLY_PATTERNS', 'is_yolo_fast_path_safe', 'is_yolo_critical_only', 'should_yolo_fast_approve', 'check_yolo_critical_override']