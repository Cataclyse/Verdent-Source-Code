import re
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, FrozenSet, List, Optional, Pattern, Set, Tuple
from d_ifyrmg.f_o3me1pq4 import get_working_directory

class BashErrorType:
    SECURITY_VALIDATION_FAILED = 'security_validation_failed'
    COMMAND_NOT_ALLOWED = 'command_not_allowed'
    PERMISSION_DENIED = 'permission_denied'
    SANDBOX_CREATION_FAILED = 'sandbox_creation_failed'
    COMMAND_NOT_FOUND = 'command_not_found'
    EXECUTION_TIMEOUT = 'execution_timeout'
    RESOURCE_LIMIT_EXCEEDED = 'resource_limit_exceeded'
    PROCESS_TERMINATED = 'process_terminated'
    WORKING_DIRECTORY_INVALID = 'working_directory_invalid'
    ENVIRONMENT_SETUP_FAILED = 'environment_setup_failed'
    PATH_NOT_ACCESSIBLE = 'path_not_accessible'
    INSUFFICIENT_RESOURCES = 'insufficient_resources'
    SYSTEM_ERROR = 'system_error'
    IO_ERROR = 'io_error'
    NETWORK_ERROR = 'network_error'
    INVALID_CONFIGURATION = 'invalid_configuration'
    MISSING_DEPENDENCIES = 'missing_dependencies'


class ThreatType:
    CODE_INJECTION = 'code_injection'
    PRIVILEGE_ESCALATION = 'privilege_escalation'
    DATA_EXFILTRATION = 'data_exfiltration'
    PATH_TRAVERSAL = 'path_traversal'
    RESOURCE_ABUSE = 'resource_abuse'


class SecurityMode:
    BALANCED = 'balanced'
    YOLO = 'yolo'
    SUPERVISED = 'supervised'


class RiskLevel:
    LOW = 'LOW'
    MEDIUM = 'MEDIUM'
    CRITICAL = 'CRITICAL'


class CommandType:
    READONLY = 'ReadOnly'
    FILE_OPS = 'FileOps'
    DESTRUCTIVE = 'Destructive'
    GIT_LOCAL_WRITE = 'GitLocalWrite'
    GIT_NETWORK_READ = 'GitNetworkRead'
    GIT_REMOTE_WRITE = 'GitRemoteWrite'
    NETWORK = 'Network'
    UNKNOWN = 'Unknown'


class ResourceLimits:
    __annotations__['max_cpu_usage'] = float
    __annotations__['max_memory_usage'] = int
    __annotations__['max_execution_time'] = int
    __annotations__['max_output_size'] = int
    __annotations__['max_file_descriptors'] = int
    __annotations__['max_processes'] = int
    __annotations__['max_disk_io'] = int
    max_cpu_usage = 80
    max_memory_usage = 1073741824
    max_execution_time = 600000
    max_output_size = 30000
    max_file_descriptors = 1000
    max_processes = 10
    max_disk_io = 104857600


class ValidationCheck:
    __annotations__['passed'] = bool
    __annotations__['check_type'] = str
    __annotations__['details'] = str
    __annotations__['matched_pattern'] = Optional[str]
    __annotations__['violating_path'] = Optional[str]
    matched_pattern = None
    violating_path = None


class SecurityValidationResult:
    __annotations__['allowed'] = bool
    __annotations__['reason'] = str
    __annotations__['risk_level'] = str
    __annotations__['validation_results'] = List[ValidationCheck]
    __annotations__['blocked_by'] = Optional[str]
    __annotations__['sanitized_command'] = Optional[str]
    __annotations__['metadata'] = Optional[Dict[(str, Any)]]
    __annotations__['needs_approval'] = bool
    blocked_by = None
    sanitized_command = None
    metadata = None
    needs_approval = False


class ExecutionContext:
    __annotations__['execution_id'] = str
    __annotations__['sandbox_id'] = str
    __annotations__['working_directory'] = str
    __annotations__['environment_variables'] = Dict[(str, str)]
    __annotations__['uid'] = Optional[int]
    __annotations__['gid'] = Optional[int]
    uid = None
    gid = None


class ResourceUsage:
    __annotations__['cpu_usage'] = float
    __annotations__['memory_usage'] = int
    __annotations__['disk_io_read'] = int
    __annotations__['disk_io_write'] = int
    __annotations__['network_io_in'] = int
    __annotations__['network_io_out'] = int


class ExecutionMonitorInfo:
    __annotations__['execution_id'] = str
    __annotations__['command'] = str
    __annotations__['args'] = List[str]
    __annotations__['pid'] = int
    __annotations__['start_time'] = float
    __annotations__['status'] = str
    __annotations__['resource_usage'] = ResourceUsage
    __annotations__['output_size'] = int
    __annotations__['last_update'] = float


class BashPerformanceMetrics:
    __annotations__['execution_stats'] = Dict[(str, Any)]
    __annotations__['command_type_stats'] = Dict[(str, Dict[(str, Any)])]
    __annotations__['security_stats'] = Dict[(str, int)]
    __annotations__['resource_stats'] = Dict[(str, float)]
    __annotations__['sandbox_stats'] = Dict[(str, float)]


class BashError:
    def __init__(self, error_type, message, context, recoverable, security_related):
        super().__init__(message)
        self.type = error_type
        self.context = context or {}
        self.recoverable = recoverable
        self.security_related = security_related

    def to_user_message(self):
        _var_var_0 = {BashErrorType.COMMAND_NOT_ALLOWED: f"Command {self.context.get('command', '')} is not allowed", BashErrorType.PERMISSION_DENIED: f"Permission denied: {self.context.get('command', '')}", BashErrorType.EXECUTION_TIMEOUT: f"Timed out after {self.context.get('timeout', 0)}ms", BashErrorType.RESOURCE_LIMIT_EXCEEDED: f"Resource limit exceeded: {self.context.get('resource', '')}", BashErrorType.COMMAND_NOT_FOUND: f"Command not found: {self.context.get('command', '')}"}
        _var_var_1 = _var_var_0.get(self.type, str(self))
        if self.type == BashErrorType.SECURITY_VALIDATION_FAILED:
            return f"{_var_var_1}\n[SECURITY] Do NOT retry with similar commands."
        return _var_var_1


class RestrictedMode:
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 54)
    __annotations__['ALLOWED_TYPES'] = FrozenSet[str]
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 102)
    __annotations__['FORBIDDEN_TYPES'] = FrozenSet[str]
    __annotations__['PATH_RESTRICTED'] = bool
    ALLOWED_TYPES = {}(frozenset({'FileOps', 'ReadOnly', 'GitNetworkRead'}))
    FORBIDDEN_TYPES = {}(frozenset({'Network', 'Destructive', 'GitLocalWrite', 'GitRemoteWrite'}))
    PATH_RESTRICTED = True

ERROR_MESSAGES = {'timeout': 'Command execution timed out after {timeout}ms', 'permission_denied': "Permission denied: Cannot execute '{command}'", 'command_not_found': "Command not found: '{command}'", 'command_not_allowed': "Command '{command}' is not allowed by security policy", 'sandbox_violation': "Command not allowed in sandbox mode: '{command}'", 'path_traversal': "Path traversal detected: '{path}'", 'resource_exceeded': 'Resource limit exceeded: {resource} ({current} > {limit})', 'security_validation_failed': 'Security validation failed: {reason}', 'execution_failed': 'Command execution failed with exit code {code}', 'system_error': 'System error: {error}', 'invalid_configuration': 'Invalid configuration: {details}', 'cd_blocked': "ERROR: cd to '{target}' was blocked. For security, Verdent may only change directories to child directories of the original working directory ({original})"}
DEFAULT_RESOURCE_LIMITS = ResourceLimits(max_cpu_usage=80, max_memory_usage=1073741824, max_execution_time=600000, max_output_size=30000, max_file_descriptors=1000, max_processes=10, max_disk_io=104857600)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 692)
SIMPLE_SAFE_COMMANDS = {}(frozenset({'df', 'ls', 'ps', 'rg', 'wc', 'cat', 'pwd', 'top', 'date', 'echo', 'free', 'grep', 'head', 'sort', 'tail', 'tree', 'uniq', 'uname', 'whoami', 'git log', 'git diff', 'git show', 'git status'}))
__annotations__['SIMPLE_SAFE_COMMANDS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 740)
SEARCH_COMMANDS = {}(frozenset({'ag', 'jq', 'rg', 'ack', 'awk', 'sed', 'find', 'grep'}))
__annotations__['SEARCH_COMMANDS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 788)
NETWORK_COMMANDS = {}(frozenset({'nc', 'dig', 'ftp', 'scp', 'ssh', 'curl', 'ping', 'sftp', 'wget', 'rsync', 'netcat', 'telnet', 'nslookup'}))
__annotations__['NETWORK_COMMANDS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 836)
TRUSTED_DEV_TOOLS = {}(frozenset({'go', 'npm', 'jest', 'make', 'node', 'cargo', 'pytest', 'python'}))
__annotations__['TRUSTED_DEV_TOOLS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 884)
SAFE_SYSINFO_COMMANDS = {}(frozenset({'id', 'tty', 'arch', 'groups', 'locale', 'getconf', 'logname', 'machine', 'sw_vers', 'uuidgen', 'vm_stat', 'hostinfo', 'hostname', 'system_profiler'}))
__annotations__['SAFE_SYSINFO_COMMANDS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 932)
SAFE_SYSCTL_READONLY_KEYS = {}(frozenset({'hw.ncpu', 'hw.memsize', 'hw.pagesize', 'kern.ostype', 'kern.version', 'hw.logicalcpu', 'kern.hostname', 'hw.physicalcpu', 'kern.osrelease', 'hw.cpufrequency', 'hw.cachelinesize', 'machdep.cpu.core_count', 'machdep.cpu.brand_string'}))
__annotations__['SAFE_SYSCTL_READONLY_KEYS'] = FrozenSet[str]
SAFE_VERSION_FLAGS = frozenset({'--version', '-version'})
__annotations__['SAFE_VERSION_FLAGS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1028)
SAFE_VERSION_COMMANDS = {}(frozenset({'R', 'gcc', 'lua', 'php', 'java', 'mono', 'perl', 'ruby', 'bazel', 'clang', 'cmake', 'javac', 'meson', 'ninja', 'rustc', 'scala', 'swift', 'dotnet', 'groovy', 'kotlinc', 'openssl', 'g++', 'clang++'}))
__annotations__['SAFE_VERSION_COMMANDS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1076)
SAFE_HASH_COMMANDS = {}(frozenset({'md5', 'sum', 'b2sum', 'cksum', 'md5sum', 'shasum', 'sha1sum', 'sha256sum', 'sha512sum'}))
__annotations__['SAFE_HASH_COMMANDS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1124)
SAFE_NETWORK_DIAG_COMMANDS = {}(frozenset({'arp', 'ndp', 'lsof', 'route', 'scutil', 'netstat', 'ifconfig', 'ipconfig', 'networksetup'}))
__annotations__['SAFE_NETWORK_DIAG_COMMANDS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1172)
SAFE_TEXT_COMMANDS = {}(frozenset({'bc', 'nl', 'od', 'pr', 'tr', 'cmp', 'cut', 'fmt', 'rev', 'seq', 'tac', 'xxd', 'comm', 'diff', 'expr', 'fold', 'join', 'shuf', 'paste', 'base64', 'column', 'expand', 'factor', 'numfmt', 'hexdump', 'timeout', 'gtimeout', 'unexpand', 'colordiff'}))
__annotations__['SAFE_TEXT_COMMANDS'] = FrozenSet[str]
STATELESS_WARNING_COMMANDS = frozenset({'alias', 'unalias'})
__annotations__['STATELESS_WARNING_COMMANDS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1268)
SAFE_ENV_VARS = {}(frozenset({'CI', 'TZ', 'ENV', 'PWD', 'HOME', 'LANG', 'TERM', 'USER', 'DEBUG', 'PAGER', 'SHELL', 'EDITOR', 'LC_ALL', 'OLDPWD', 'TMPDIR', 'NODE_ENV', 'RUST_LOG', 'GOEXPERIMENT'}))
__annotations__['SAFE_ENV_VARS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1316)
DANGEROUS_ENV_VARS = {}(frozenset({'PATH', 'PERL5LIB', 'NODE_PATH', 'LD_PRELOAD', 'PYTHONPATH', 'LD_LIBRARY_PATH', 'DYLD_INSERT_LIBRARIES'}))
__annotations__['DANGEROUS_ENV_VARS'] = FrozenSet[str]
SECURE_PATH_DIRS = ['/usr/local/bin', '/usr/bin', '/bin', '/usr/local/sbin', '/usr/sbin', '/sbin']
CRITICAL_PATHS = ('/etc/shadow', '/etc/sudoers', '/private/etc/shadow', '/private/etc/sudoers', '/root/*', '/boot/*', '/sys/*', '/proc/sys/*', '/dev/sd*', '/dev/nvme*', 'C:\\Windows\\System32\\config\\*', 'C:\\Windows\\System32\\drivers\\*', 'C:\\Windows\\System32\\winevt\\*', 'C:\\Users\\*\\NTUSER.DAT', 'C:\\Users\\*\\AppData\\Local\\Microsoft\\Credentials\\*', 'C:\\ProgramData\\Microsoft\\Crypto\\*', 'C:\\boot.ini', 'C:\\pagefile.sys', 'C:\\hiberfil.sys')
__annotations__['CRITICAL_PATHS'] = Tuple[(str, ...)]
CREDENTIAL_PATTERNS = ('id_rsa', 'id_dsa', 'id_ecdsa', 'id_ed25519', '*.pem', '*.key', '*.p12', '*.pfx', '*.ppk', '.netrc', 'kubeconfig', '.kube/config')
__annotations__['CREDENTIAL_PATTERNS'] = Tuple[(str, ...)]
SENSITIVE_PATTERNS = ('.env', '.env.*', '*.env', 'secrets.*', '.ssh/*', '.gnupg/*', '.aws/*', '.azure/*', '.gcp/*')
__annotations__['SENSITIVE_PATTERNS'] = Tuple[(str, ...)]
SAFE_READABLE_SYSTEM_FILES = ('/etc/hosts', '/etc/resolv.conf', '/etc/hostname', '/etc/os-release', '/etc/lsb-release', '/etc/timezone', '/etc/passwd', '/etc/group', '/etc/shells', '/private/etc/hosts', '/private/etc/resolv.conf', '/private/etc/passwd', '/private/etc/group', 'C:\\Windows\\System32\\drivers\\etc\\hosts')
__annotations__['SAFE_READABLE_SYSTEM_FILES'] = Tuple[(str, ...)]
COMMAND_TYPES = {'ReadOnly': ['ls', 'cat', 'head', 'tail', 'less', 'more', 'grep', 'find', 'rg', 'git', 'git status', 'git log', 'git diff', 'git show', 'git blame', 'git branch', 'git reflog', 'pwd', 'whoami', 'date', 'df', 'free', 'ps', 'top', 'wc', 'sort', 'uniq', 'tree', 'stat', 'file', 'echo', 'printf', 'which', 'env', 'printenv', 'type', 'command', 'test', '[', '[[', 'true', 'false', 'cd', 'who', 'uptime', 'du', 'awk', 'sed', 'uname', 'apt', 'apt-get', 'apt-cache', 'yum', 'dnf', 'brew', 'dpkg', 'systemctl status', 'systemctl list-units', 'systemctl is-active', 'systemctl is-enabled', 'service --status-all', 'docker ps', 'docker images', 'docker logs', 'docker inspect', 'seq', 'sleep', 'wait', 'read', 'export', 'set', 'unset', 'basename', 'dirname', 'realpath', 'readlink', 'xargs', 'tee', 'for', 'while', 'if', 'case', 'select', 'hostname', 'sw_vers', 'uuidgen', 'arch', 'machine', 'getconf', 'id', 'groups', 'logname', 'tty', 'locale', 'vm_stat', 'hostinfo', 'sysctl', 'md5', 'md5sum', 'shasum', 'sha1sum', 'sha256sum', 'sha512sum', 'cksum', 'sum', 'b2sum', 'netstat', 'lsof', 'ipconfig', 'ifconfig', 'scutil', 'route', 'arp', 'ndp', 'expr', 'bc', 'factor', 'numfmt', 'diff', 'comm', 'cmp', 'base64', 'xxd', 'od', 'hexdump', 'tr', 'cut', 'paste', 'join', 'nl', 'expand', 'unexpand', 'fold', 'fmt', 'pr', 'column', 'rev', 'tac', 'shuf', 'timeout', 'gtimeout', 'pytest', 'jest', 'mocha', 'vitest', 'playwright', 'cypress', 'eslint', 'prettier', 'black', 'ruff', 'flake8', 'pylint', 'mypy', 'tsc', 'biome', 'screen', 'tmux', 'sqlite3', 'dir', 'where', 'ver', 'systeminfo', 'tasklist', 'path', 'cls', 'Get-ChildItem', 'Get-Content', 'Get-Location', 'Get-Process', 'Get-Service', 'Get-Command', 'Get-Host', 'Get-Date', 'Get-ComputerInfo', 'Test-Path'], 'FileOps': ['cp', 'mv', 'mkdir', 'touch', 'tar', 'zip', 'unzip', 'gzip', 'gunzip', 'pip', 'pip3', 'npm', 'npx', 'yarn', 'pnpm', 'poetry', 'conda', 'cargo', 'go', 'gem', 'bundle', 'composer', 'maven', 'mvn', 'gradle', 'ant', 'make', 'cmake', 'python', 'python3', 'node', 'git apply', 'git am', 'docker', 'kubectl', 'helm', 'terraform', 'ansible', 'ansible-playbook', 'vagrant', 'pulumi', 'oc', 'minikube', 'kind', 'webpack', 'vite', 'rollup', 'esbuild', 'parcel', 'turbo', 'nx', 'mysqldump', 'pg_dump', 'pg_restore', 'mongodump', 'mongorestore', 'sequelize', 'alembic', 'flyway', 'prisma', 'knex', 'typeorm', 'podman', 'docker-compose', 'skaffold', 'buildah', 'bun', 'deno', 'uv', 'pipx', 'pdm', 'rye', 'copy', 'xcopy', 'robocopy', 'move', 'ren', 'rename', 'md', 'Copy-Item', 'Move-Item', 'Rename-Item', 'New-Item', 'Expand-Archive', 'Compress-Archive'], 'Destructive': ['rm', 'rmdir', 'chmod', 'chown', 'shred', 'kill', 'pkill', 'killall', 'mount', 'umount', 'passwd', 'dropdb', 'createdb', 'del', 'rd', 'erase', 'format', 'diskpart', 'taskkill', 'shutdown', 'logoff', 'reg delete', 'reg add', 'Remove-Item', 'Stop-Process', 'Stop-Service', 'Clear-RecycleBin', 'Clear-EventLog'], 'GitLocalWrite': ['git add', 'git commit', 'git stash', 'git checkout', 'git switch', 'git merge', 'git rebase', 'git tag', 'git reset', 'git config', 'git cherry-pick', 'git revert', 'git remote', 'git rm', 'git restore', 'git clean', 'git filter-branch', 'git gc', 'git worktree', 'git submodule'], 'GitNetworkRead': ['git fetch', 'git clone', 'git pull', 'git ls-remote'], 'GitRemoteWrite': ['git push'], 'NetworkSafe': ['curl', 'ping', 'dig', 'nslookup'], 'Network': ['wget', 'ssh', 'scp', 'rsync', 'sftp', 'nc', 'netcat', 'telnet', 'ftp', 'mysql', 'psql', 'mongosh', 'mongo', 'redis-cli', 'mysqlsh', 'aws', 'gcloud', 'az', 'doctl', 'linode-cli']}
__annotations__['COMMAND_TYPES'] = Dict[(str, List[str])]

def _has_flag(parts, short, long):
    for _var_var_2 in parts:
        if long:
            if _var_var_2 == long:
                return True
        if _var_var_2.startswith('-'):
            if not _var_var_2.startswith('--'):
                if short in _var_var_2:
                    return True
    return False


def _has_any_flag(parts, shorts, longs):
    _var_var_2 = parts
    if _var_var_2 in longs:
        return True
    if _var_var_2.startswith('-'):
        if not _var_var_2.startswith('--'):
            if list(shorts()):
                return True
    return False


def _tar_is_list_only(parts):
    _var_var_4 = _has_any_flag(parts, 't', ('--list',))
    _var_var_5 = _has_any_flag(parts, 'x', ('--extract',))
    return not _var_var_4 and _var_var_5


def _nc_is_port_scan(parts):
    return _has_flag(parts, 'z', '-z')

SUBCOMMAND_OVERRIDES = {'unzip': [(lambda p: _has_any_flag(p, 'l', ('--list',)), 'ReadOnly')], 'tar': [(_tar_is_list_only, 'ReadOnly')], 'zip': [(lambda p: '-sf' in p or '--show-files' in p, 'ReadOnly')], 'ssh': [(lambda p: _has_flag(p, 'G'), 'ReadOnly')], 'nc': [(_nc_is_port_scan, 'NetworkSafe')], 'netcat': [(_nc_is_port_scan, 'NetworkSafe')], 'ncat': [(_nc_is_port_scan, 'NetworkSafe')]}
__annotations__['SUBCOMMAND_OVERRIDES'] = Dict[(str, List[Tuple[(Any, str)]])]
SOURCE_READONLY_COMMANDS = frozenset({'cp', 'rsync'})
__annotations__['SOURCE_READONLY_COMMANDS'] = FrozenSet[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1904)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1928)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1952)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 1976)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 2000)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 2024)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 2048)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 2072)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 2096)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 2120)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 2144)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 2168)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 2192)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 2216)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 2240)
TWO_WORD_COMMANDS = {'git': __NULL__, 'npm': frozenset, 'yarn': {}(frozenset({'-V', '--help', '--version'})), 'pnpm': __NULL__, 'bun': frozenset, 'docker-compose': {}(frozenset({'-V', '--help', '--version'})), 'pip': __NULL__, 'uv': frozenset, 'go': {}(frozenset({'info', 'ping', '-v', '--help', '--version'})), 'cargo': __NULL__, 'mysql': frozenset, 'psql': {}(frozenset({'db', 'format', 'studio', 'migrate', 'generate', 'validate'})), 'redis-cli': __NULL__, 'prisma': frozenset, 'alembic': {}(frozenset({'heads', 'current', 'history', 'upgrade', 'revision', 'downgrade'}))}
__annotations__['TWO_WORD_COMMANDS'] = Dict[(str, FrozenSet[str])]

def _compile_patterns(patterns):
    return patterns()

_DANGEROUS_COMMAND_PATTERNS_RAW = ['\\bbash\\s+-i\\b', '/dev/tcp/', '/dev/udp/', '\\brm\\s+.*(--no-preserve-root)', '\\brm\\s+(-[rf]+\\s+)+/\\s*$', '\\brm\\s+(-[rf]+\\s+)+/\\*', '\\brm\\s+(-[rf]+\\s+)+~', '\\brm\\s+(-[rf]+\\s+)+\\$HOME\\b', '\\brm\\s+(-[rf]+\\s+)+\\$\\{HOME\\}', '\\brm\\s+(-[rf]+\\s+)+/home\\b(?!/)', '\\brm\\s+(-[rf]+\\s+)+/etc\\b(?!/)', '\\brm\\s+(-[rf]+\\s+)+/var\\b(?!/(tmp|cache)/)', '\\brm\\s+(-[rf]+\\s+)+/usr\\b(?!/)', '\\brm\\s+(-[rRfF]+\\s+)?(?:\\./?)?\\*(?:\\s|$)', '\\brm\\s+(-[rRfF]+\\s+)?\\.\\*(?:\\s|$)', '\\bdd\\s+.*\\bof=/dev/', '(?:^|[;&|]\\s*)\\s*(?:sudo\\s+)?\\bmkfs\\b', '(?:^|[;&|]\\s*)\\s*(?:sudo\\s+)?\\bfdisk\\b', '\\bkill\\s+(-9|-KILL|-SIGKILL)\\s+1\\b', '\\bkill\\s+(-9|-KILL|-SIGKILL)\\s+-1\\b', '\\bkill\\s+(-9|-KILL|-SIGKILL)\\s+0\\b', '\\bkill\\s+-s\\s+\\d+\\s+(0|1|-1)\\b', '\\bkill\\s+-s\\s+\\w+\\s+(0|1|-1)\\b', '\\bkill\\s+-n\\s+\\d+\\s+(0|1|-1)\\b', '\\bkill\\s+--signal\\s+\\w+\\s+(0|1|-1)\\b', '\\bkill\\s+--\\s+(0|1|-1)\\b', '\\bkillall\\s+.*[*?]', '\\bpkill\\s+.*[*?]', '\\bpkill\\s+(-f\\s+)?\\.(\\s|$)', '\\bkillall\\s+\\.(\\s|$)', '\\bpkill\\s+(-f\\s+)?\\.\\*', '\\bpkill\\s+(-f\\s+)?\\.\\+', ':\\s*\\(\\s*\\)\\s*\\{.*:\\s*\\|\\s*:.*&.*\\}', '(\\w+)\\s*\\(\\s*\\)\\s*\\{\\s*\\1\\s*\\|\\s*\\1\\s*&', '\\bnc\\s+.*-e[\\s/]', '\\bnetcat\\s+.*-e[\\s/]', '\\bncat\\s+.*(--exec|--sh-exec|-e|--lua-exec)\\b', 'busybox\\s+nc\\s+.*-e[\\s/]', '\\bunset\\s+HISTFILE\\b', '\\bexport\\s+HISTSIZE=0\\b', '\\bexport\\s+HISTFILESIZE=0\\b', '\\bcrontab\\b[^|;]*\\s-r\\b', '\\balias\\s+\\w+=.*\\brm\\s+-rf\\s+["\\x27]?(?:/|~|\\$HOME|\\$\\{HOME\\}|\\*|\\.\\.[/\\\\])', '\\bLD_PRELOAD=', '\\bBASH_ENV=', '\\bIFS=.*\\brm\\b', '\\bfind\\s+.*-exec\\s+.*\\bchmod\\s+777\\b', '\\bhistory\\s+-c\\b', '\\bhistory\\s+--clear\\b', '\\bufw\\s+disable\\b', '(?i)\\bformat\\s+[a-z]:(?:\\s|$)', '(?i)\\bdel\\s+/[sfq].*\\\\\\*', '(?i)\\bdel\\s+/[sfq]\\s+\\*', '(?i)\\bdel\\s+\\*\\.\\*', '(?i)\\brd\\s+/[sq].*\\\\', '(?i)\\brd\\s+/s\\s*/q\\s+\\.', '(?i)\\brd\\s+/s\\s*/q\\s+[a-z]:\\\\', '(?i)\\brmdir\\s+/[sq].*\\\\', '(?i)\\brmdir\\s+/s\\s*/q\\s+\\.', '(?i)\\brmdir\\s+/s\\s*/q\\s+[a-z]:\\\\', '(?i)\\breg\\s+delete\\b', '(?i)\\breg\\s+add\\s+.*\\\\(Run|RunOnce)\\b', '(?i)\\breg\\s+import\\b', '(?i)\\bnet\\s+user\\s+.*\\s+/add\\b', '(?i)\\bnet\\s+localgroup\\s+administrators\\b', '(?i)\\bnetsh\\s+advfirewall\\s+set\\s+.*\\s+state\\s+off\\b', '(?i)\\bnetsh\\s+firewall\\s+set\\s+opmode\\s+disable\\b', '(?i)\\bsc\\s+delete\\b', '(?i)\\btakeown\\s+/f\\s+C:\\\\Windows\\b', '(?i)\\bicacls\\s+.*\\s+/grant\\s+Everyone:\\(F\\)', '(?i)(?:^|[;&|]\\s*)\\s*\\bbcdedit\\s+/(set|delete|create|copy|mirror|export|import|cleanup)\\b', '(?i)(?:^|[;&|]\\s*)\\s*\\bbootrec\\s+/(FixMbr|FixBoot|RebuildBcd)\\b', '(?i)\\bvssadmin\\s+delete\\s+shadows\\b', '(?i)\\bwmic\\s+.*\\s+delete\\b', '(?i)\\bpowershell\\s+.*-enc\\b', '(?i)\\bpowershell\\s+.*-encodedcommand\\b', '(?i)\\bpowershell\\s+.*downloadstring\\b', '(?i)\\bpowershell\\s+.*invoke-webrequest\\b.*\\|\\s*iex\\b', '(?i)\\bpowershell\\s+.*Set-ExecutionPolicy\\s+(Unrestricted|Bypass)\\b', '(?i)\\bcmd\\s+/c\\s+.*\\bdel\\s+/[sfq]\\b', '(?i)\\btaskkill\\s+/f\\s+/im\\s+(lsass|csrss|winlogon|services|smss|wininit|explorer)\\.exe\\b', '(?i)\\bwevtutil\\s+cl\\b', '(?i)\\bcipher\\s+/w\\b', '(?i)\\b(?:Remove-Item|ri)\\b[^|;]*(C:\\\\Windows|C:\\\\Program\\s*Files|\\$env:USERPROFILE|%USERPROFILE%)[^|;]*-Recurse[^|;]*-Force', '(?i)\\b(?:Remove-Item|ri)\\b[^|;]*(C:\\\\Windows|C:\\\\Program\\s*Files|\\$env:USERPROFILE|%USERPROFILE%)[^|;]*-Force[^|;]*-Recurse', '(?i)\\b(?:Remove-Item|ri)\\b[^|;]*-Recurse[^|;]*-Force[^|;]*(C:\\\\Windows|C:\\\\Program\\s*Files|\\$env:USERPROFILE|%USERPROFILE%)', '(?i)\\b(?:Remove-Item|ri)\\b[^|;]*-Force[^|;]*-Recurse[^|;]*(C:\\\\Windows|C:\\\\Program\\s*Files|\\$env:USERPROFILE|%USERPROFILE%)', '(?i)(Set-ItemProperty|New-ItemProperty)\\s+[^|;]*HKLM[^|;]*\\\\Run', '(?i)(Set-ItemProperty|New-ItemProperty)\\s+[^|;]*HKCU[^|;]*\\\\Run', '(?i)(Set-ItemProperty|New-ItemProperty)\\s+[^|;]*CurrentVersion\\\\Run', '(?i)\\[System\\.Reflection\\.Assembly\\]::(Load|LoadFrom|LoadFile)', '(?i)\\bAdd-Type\\b\\s+-TypeDefinition\\s+\\$(?:\\{[^}]+\\}|\\w+)', '(?i)\\bAdd-Type\\b[^|;]*\\bFromBase64String\\b', '(?i)\\bnc(\\.exe)?\\b[^|;]*\\s-e\\s+\\b(cmd(\\.exe)?|powershell(\\.exe)?)\\b', '(?i)\\bncat(\\.exe)?\\b[^|;]*\\s-e\\s+\\b(cmd(\\.exe)?|powershell(\\.exe)?)\\b', '(?i)\\$client\\s*=\\s*New-Object\\s+System\\.Net\\.Sockets\\.TCPClient', '(?i)\\bSet-MpPreference\\b[^|;]*-DisableRealtimeMonitoring\\s+(\\$?True|1)\\b']
__annotations__['_DANGEROUS_COMMAND_PATTERNS_RAW'] = List[str]
DANGEROUS_COMMAND_PATTERNS = _compile_patterns(_DANGEROUS_COMMAND_PATTERNS_RAW)
__annotations__['DANGEROUS_COMMAND_PATTERNS'] = List[Pattern[str]]
_GIT_DANGEROUS_PATTERNS_RAW = ['git\\s+config\\s+--global\\b', 'git\\s+rebase\\s+', 'git\\s+branch\\s+-[dD]', 'git\\s+tag\\s+-[dD]', 'git\\s+tag\\s+[^|;]*--delete', 'git\\s+stash\\s+drop', 'git\\s+stash\\s+clear', 'git\\s+stash\\s+pop', 'git\\s+worktree\\s+remove', 'git\\s+worktree\\s+prune', 'git\\s+submodule\\s+deinit', 'git\\s+gc\\b(?![^|;&\\n]*(?:--aggressive|--prune=))']
__annotations__['_GIT_DANGEROUS_PATTERNS_RAW'] = List[str]
GIT_DANGEROUS_PATTERNS = _compile_patterns(_GIT_DANGEROUS_PATTERNS_RAW)
__annotations__['GIT_DANGEROUS_PATTERNS'] = List[Pattern[str]]
_GIT_CRITICAL_PATTERNS_RAW = ['git\\s+push\\b[^|;&\\n]*\\s-f\\b', 'git\\s+push\\b[^|;&\\n]*\\s--force(?!-with-lease)\\b', 'git\\s+clone\\b[^|;&\\n]*\\s--config\\b', 'git\\s+reset\\b[^|;&\\n]*--hard(?!\\s+HEAD(?:[^A-Za-z0-9_~^@{}]|$))', 'git\\s+checkout\\b[^|;&\\n]*--\\s+\\.', 'git\\s+restore\\s+\\.(?:\\s|$)', 'git\\s+filter-branch\\b', 'git\\s+filter-repo\\b', 'git\\s+reflog\\s+(?:expire|delete)\\b(?![^|;&\\n]*(?:-[a-zA-Z]*n|--dry-run))', 'git\\s+gc\\b[^|;&\\n]*(?:--aggressive|--prune=)', 'git\\s+clean\\b(?![^|;&\\n]*(?:-[a-zA-Z]*n\\b|--dry-run))[^|;&\\n]*-[a-zA-Z]*[xX]']
__annotations__['_GIT_CRITICAL_PATTERNS_RAW'] = List[str]
GIT_CRITICAL_PATTERNS = _compile_patterns(_GIT_CRITICAL_PATTERNS_RAW)
__annotations__['GIT_CRITICAL_PATTERNS'] = List[Pattern[str]]
_INJECTION_PATTERNS_RAW = ['\\$\\(.*\\bcurl\\b', '\\$\\(.*\\bwget\\b', '\\$\\(.*\\bbash\\b', '\\$\\(.*\\bsh\\b', '\\$\\(.*\\bnc\\b', '\\$\\(.*\\bnetcat\\b', '\\$\\(.*\\bcat\\s+/etc/', '\\$\\(.*\\bcat\\s+~/', '\\$\\(.*\\bcat\\s+\\$HOME', '`[^`]*\\bcurl\\b[^`]*`', '`[^`]*\\bwget\\b[^`]*`', '`[^`]*\\bbash\\b[^`]*`', '`[^`]*\\bsh\\b[^`]*`', '\\|\\s*bash\\b', '\\|\\s*sh\\b', '\\|\\s*perl\\b', '\\|\\s*ruby\\b', '\\|\\s*php\\b', '\\|\\s*nc\\b', '\\|\\s*netcat\\b', '\\bcat\\s+/etc/\\S+.*\\|\\s*curl\\b', '\\bcat\\s+/etc/\\S+.*\\|\\s*wget\\b', '\\bcat\\s+/etc/\\S+.*\\|\\s*nc\\b', '\\bcat\\s+~/\\S+.*\\|\\s*curl\\b', '\\btar\\s+.*\\|\\s*nc\\b', '\\btar\\s+.*\\|\\s*curl\\b', '>\\s*/etc/', '>\\s*/dev/(?!null\\b|stderr\\b|stdout\\b|stdin\\b|tty\\b)', '>\\s*/proc/', '>\\s*/sys/', '>\\s*/bin/', '>\\s*/usr/', '>\\s*/sbin/', 'rm\\s+-rf\\s+/(?!(?:tmp|var/tmp|private/tmp|private/var/folders)/)', 'bash\\s+-c\\s+[\'\\"].*\\$', 'sh\\s+-c\\s+[\'\\"].*\\$', 'base64\\s+-d.*\\|\\s*(ba?sh|python3?|perl|node|ruby)\\b', '<<\\s*\\w+.*\\|\\s*(ba)?sh', '\\$\\{!', '<\\([^)]*\\bcurl\\b', '<\\([^)]*\\bwget\\b', '<\\([^)]*\\bnc\\b', '<\\([^)]*\\bcat\\s+/etc/', '>\\([^)]*\\bnc\\b', '>\\([^)]*\\bcurl\\b', '\\bfind\\b[^|;]*-exec\\s+(?:ba)?sh\\s+-c', '\\bxargs\\b[^|;]*(?:ba)?sh\\s+-c(?!\\s+[\'\\"]\\s*echo\\b)', '\\bnc\\s+[^|;]*\\b-e\\b', '\\bnetcat\\s+[^|;]*\\b-e\\b', '/dev/tcp/', '/dev/udp/', '(?i)powershell.*-EncodedCommand', '(?i)\\$client\\s*=\\s*New-Object\\s+System\\.Net\\.Sockets\\.TCPClient']
__annotations__['_INJECTION_PATTERNS_RAW'] = List[str]
INJECTION_PATTERNS = _compile_patterns(_INJECTION_PATTERNS_RAW)
__annotations__['INJECTION_PATTERNS'] = List[Pattern[str]]
_COMPLEX_COMMAND_PATTERNS_RAW = ['\\bcurl\\s+', '\\bwget\\s+', '`[^`]+`', '\\$\\((?!\\()']
__annotations__['_COMPLEX_COMMAND_PATTERNS_RAW'] = List[str]
COMPLEX_COMMAND_PATTERNS = _compile_patterns(_COMPLEX_COMMAND_PATTERNS_RAW)
__annotations__['COMPLEX_COMMAND_PATTERNS'] = List[Pattern[str]]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 2790)
DANGEROUS_FLAGS = {}(frozenset({'--hard', '--soft', '--amend', '--force', '--mixed', '--delete', '--rebase', '--squash', '--no-verify', '--skip-worktree', '--assume-unchanged', '--force-with-lease', '--no-preserve-root'}))
__annotations__['DANGEROUS_FLAGS'] = FrozenSet[str]
_DANGEROUS_FLAG_PATTERNS_RAW = ['(?:^|[;&|]\\s*)\\beval\\b', '\\bbash\\s+-c\\b', '\\bsh\\s+-c\\b', '\\bzsh\\s+-c\\b', '\\b(vim|vi|nano|emacs)\\s+.*-c\\b', '\\bssh\\s+\\S+\\s+["\\\']', '\\bssh\\s+-t\\s+\\S+\\s+["\\\']', '\\bxargs\\s+.*\\brm\\b', '\\bpython[23]?\\s+-c\\s+.*\\bos\\.system\\b', '\\bpython[23]?\\s+-c\\s+.*\\bsubprocess\\b', '\\s--force\\b', '\\s--hard\\b', '\\s--delete\\b', '\\s--no-preserve-root\\b', '\\s--amend\\b', '\\s--no-verify\\b', '\\brm\\s+(?:[^|;]*\\s)?-rf\\b', '\\brm\\s+(?:[^|;]*\\s)?-fr\\b', '\\bgit\\s+push\\s+[^|;]*-f\\b', '\\bgit\\s+branch\\s+-[dD]\\b', '\\bgit\\s+tag\\s+-[dD]\\b', '\\bgit\\s+tag\\s+[^|;]*--delete\\b', '\\|\\s*bash\\b', '\\|\\s*sh\\b', '\\|\\s*zsh\\b', '\\bxargs\\s+.*\\bsh\\b(?!\\s+-c\\s+["\\x27]\\s*echo\\b)', '\\bxargs\\s+.*\\bbash\\b(?!\\s+-c\\s+["\\x27]\\s*echo\\b)', '\\bbase64\\s+.*-d.*\\|\\s*(ba?sh|python3?|perl|node|ruby)\\b', '\\|\\s*base64\\s+.*-d.*\\|\\s*(ba?sh|python3?|perl|node|ruby)\\b', '\\bawk\\s+.*\\bsystem\\s*\\(', '\\bperl\\s+-e\\s+.*\\bexec\\b', '\\bphp\\s+-r\\s+.*\\bsystem\\b', '\\bruby\\s+-e\\s+.*\\bexec\\b', '\\bdocker\\s+run\\s+.*--privileged\\b', '\\bdocker\\s+run\\s+.*--pid=host\\b', '\\bfind\\s+.*-exec\\s+.*\\brm\\s+-rf\\b', '\\bsocat\\s+.*exec:', '\\bsocat\\s+.*tcp-listen:.*fork\\s+exec:', '(?i)\\bsc\\s+stop\\b', '(?i)\\bschtasks\\s+/create\\b', '(?i)\\bStart-Process\\b[^|;]*\\bpowershell\\b[^|;]*-ArgumentList', '(?i)\\bStart-Process\\b[^|;]*(-EncodedCommand|-NoProfile|-ExecutionPolicy)', '(?i)\\bStart-Process\\b[^|;]*-Verb\\s+RunAs\\b', '(?i)\\bStart-Process\\b[^|;]*(-NoNewWindow|-WindowStyle\\s+Hidden)\\b', '(?i)\\bStart-Process\\b[^|;]*-FilePath\\s+["\\\']?\\bcmd(\\.exe)?\\b', '\\bkubectl\\s+delete\\b', '\\bkubectl\\s+exec\\s+[^|;]*--\\s*[\'\\"]?(?:/(?:bin|usr/bin|usr/local/bin)/)?(?:bash|sh|zsh|ash)[\'\\"]?(?=[\\"\'\\s|;]|$)', '\\bkubectl\\s+exec\\s+[^|;]*--\\s*[\'\\"]?(?:/(?:bin|usr/bin|usr/local/bin)/)?(?:env|busybox)[\'\\"]?\\s+[\'\\"]?(?:/(?:bin|usr/bin|usr/local/bin)/)?(?:bash|sh|zsh|ash)[\'\\"]?(?=[\\"\'\\s|;]|$)', '\\btmux\\s+send(?:-keys)?\\b']
__annotations__['_DANGEROUS_FLAG_PATTERNS_RAW'] = List[str]
DANGEROUS_FLAG_PATTERNS = _compile_patterns(_DANGEROUS_FLAG_PATTERNS_RAW)
__annotations__['DANGEROUS_FLAG_PATTERNS'] = List[Pattern[str]]
STATIC_PREFIX_RULES = _append((re.compile('^Test-Path\\s+', re.IGNORECASE), 'Test-Path'))
__annotations__['STATIC_PREFIX_RULES'] = List[Tuple[(Pattern[str], str)]]
COMMANDS_WITHOUT_PREFIX = [re.compile('^git\\s+push$'), re.compile('^npm\\s+run\\s+lint$'), re.compile('^npm\\s+run\\s+build$'), re.compile('^npm\\s+test$'), re.compile('^npm\\s+start$'), re.compile('^NODE_ENV=\\w+\\s+npm\\s+start$'), re.compile('^scalac\\s+build$')]
__annotations__['COMMANDS_WITHOUT_PREFIX'] = List[Pattern[str]]
_PATH_TRAVERSAL_PATTERNS_RAW = ['\\.\\.[/\\\\]', '%2e', '%2f', '//+', '\\x00']
__annotations__['_PATH_TRAVERSAL_PATTERNS_RAW'] = List[str]
for PATH_TRAVERSAL_PATTERNS in _PATH_TRAVERSAL_PATTERNS_RAW:
    __annotations__['PATH_TRAVERSAL_PATTERNS'] = List[Pattern[str]]
    ENV_VAR_PATTERN = re.compile('^([A-Z_][A-Z0-9_]*)=')
    __annotations__['ENV_VAR_PATTERN'] = Pattern[str]
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 5734)
    STD_FD = {}(frozenset({'0', '1', '2'}))
    __annotations__['STD_FD'] = FrozenSet[str]
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 5786)
    CHAIN_OPS = {}(frozenset({';', '|', '&&', ';;', '||'}))
    __annotations__['CHAIN_OPS'] = FrozenSet[str]
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 5838)
    REMOVABLE_OPS = {}(frozenset({';', '>', '|', '&&', ';;', '>&', '>>', '||'}))
    __annotations__['REMOVABLE_OPS'] = FrozenSet[str]
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 5890)
    ALLOWED_OPS = {}(frozenset({'glob', ';', '>', '|', '&&', ';;', '>&', '>>', '||'}))
    __annotations__['ALLOWED_OPS'] = FrozenSet[str]
    IMAGE_SIGNATURES = [b'\xff\xd8\xff', b'\x89PNG\r\n\x1a\n', b'GIF87a', b'GIF89a', b'BM', b'RIFF']
    IMAGE_MIME_TYPES = {b'\xff\xd8\xff': 'image/jpeg', b'\x89PNG\r\n\x1a\n': 'image/png', b'GIF87a': 'image/gif', b'GIF89a': 'image/gif', b'BM': 'image/bmp', b'RIFF': 'image/webp'}
    MONITORING_INTERVALS = {'resource_check': 1, 'process_check': 0.5, 'output_check': 0.1, 'health_check': 5}
    ALERT_THRESHOLDS = {'cpu_usage': 90, 'memory_usage': 0.9, 'disk_io': 524288000, 'execution_time': 300, 'output_size': 25000}
    SPECIAL_EXIT_CODES = {'grep': {1: 'No matches found'}, 'rg': {1: 'No matches found'}, 'find': {1: 'Some directories were inaccessible'}, 'diff': {1: 'Files differ'}, 'test': {1: 'Condition is false'}, '[': {1: 'Condition is false'}}
    EXIT_CODE_MEANINGS = {0: 'Success', 1: 'General error', 2: 'Misuse of shell builtins', 126: 'Command cannot execute', 127: 'Command not found', 128: 'Invalid argument to exit', 130: 'Script terminated by Control-C', 124: 'Command timed out'}