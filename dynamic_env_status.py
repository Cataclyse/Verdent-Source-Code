import os
import re
import platform
import subprocess
from datetime import datetime
from enum import Enum
from typing import Any, Dict, Optional
from d_jix6my.f_il1wj8w6 import is_gpt_variant_from_state
from d_ifyrmg.f_rlrzqywu import format_tool_names
from d_ifyrmg.f_o3me1pq4 import get_working_directory
from resources.resource import get_request_system_info
from system_prompt import CODEBASE_SEARCH_STRATEGY, CODEBASE_SEARCH_STRATEGY_BASE
GIT_UNAVAILABLE_NOTICE = '\n## Git Unavailable Notice\n\n**Git is NOT installed on this machine.** Follow these constraints strictly:\n\n1. **Do NOT use any git commands** (git diff, git log, git status, git ls-files, etc.) in bash — they will fail.\n2. **Rely on code changes provided in your instructions** (via `<diff>`, `<diff_snippets>`, `<context_snippets>` tags) for review. Do NOT attempt to obtain diffs via git commands.\n3. **When delegating to sub-agents**, you MUST pass the complete code change content (diff text, file contents, snippets) directly in the instructions — NOT git commands or `<diff_cmd>` tags.\n4. **If no accurate code changes are provided**, perform a full code review on all code files in the working directory using file reading tools (file_read, batch_file_read, glob, grep_content).\n'

class OS:
    WINDOWS = 'windows'
    MACOS = 'macos'
    LINUX = 'linux'


def detect_os():
    _var_var_0 = platform.system().lower()
    if _var_var_0 == 'windows':
        return OS.WINDOWS
    if _var_var_0 == 'darwin':
        return OS.MACOS
    return OS.LINUX


def is_windows_os():
    return detect_os() == OS.WINDOWS


def is_macos():
    return detect_os() == OS.MACOS


def is_linux():
    return detect_os() == OS.LINUX


def get_null_device():
    return os.devnull

IS_WINDOWS = is_windows_os()
IS_MACOS = is_macos()
IS_LINUX = is_linux()

class GitStatusGenerator:
    def __init__(self, timeout):
        self.timeout = timeout
        self._git_installed = None

    def is_git_installed(self):
        if self._git_installed is not None:
            return self._git_installed
        try:
            subprocess.run(['git', '--version'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=self.timeout)
            self._git_installed = True
        except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
            self._git_installed = False
        return self._git_installed

    def is_git_repo(self, directory):
        if not self.is_git_installed():
            return False
        if directory is None:
            directory = get_working_directory()
        else:
            try:
                _var_var_1 = subprocess.run(['git', 'rev-parse', '--git-dir'], cwd=directory, capture_output=True, text=True, timeout=self.timeout)
                return _var_var_1.returncode == 0
            except (subprocess.TimeoutExpired, FileNotFoundError, Exception):
                pass
            return False

    def get_current_branch(self, directory):
        try:
            _var_var_1 = subprocess.run(['git', 'branch', '--show-current'], cwd=directory, capture_output=True, text=True, timeout=self.timeout)
            if _var_var_1.returncode == 0:
                return _var_var_1.stdout.strip()
            else:
                pass
            return 'unknown'
        except Exception:
            return 'unknown'

    def get_main_branch(self, directory):
        try:
            _var_var_1 = subprocess.run(['git', 'rev-parse', '--abbrev-ref', 'origin/HEAD'], cwd=directory, capture_output=True, text=True, timeout=self.timeout)
            if _var_var_1.returncode == 0:
                return _var_var_1.stdout.strip().replace('origin/', '')
        except Exception:
            return ''

    def get_recent_commits(self, directory, count):
        try:
            _var_var_1 = subprocess.run(['git', 'log', '--oneline', '-n', str(count)], cwd=directory, capture_output=True, text=True, timeout=self.timeout)
            if _var_var_1.returncode == 0:
                return _var_var_1.stdout.strip()
            else:
                pass
            return ''
        except Exception:
            return ''

    def is_worktree(self, directory):
        try:
            _var_var_1 = subprocess.run(['git', 'rev-parse', '--git-dir'], cwd=directory, capture_output=True, text=True, timeout=self.timeout)
            if _var_var_1.returncode != 0:
                return False
            _var_var_2 = _var_var_1.stdout.strip().replace('\\', '/')
            return '.git/worktrees/' in _var_var_2 or '/.git/worktrees/' in _var_var_2
        except Exception:
            return False

    def get_git_info(self, directory):
        if directory is None:
            directory = get_working_directory()
        if not self.is_git_repo(directory):
            return
        try:
            return {'gitBranch': self.get_current_branch(directory), 'gitMainBranch': self.get_main_branch(directory), 'gitRecentCommits': self.get_recent_commits(directory), 'isWorktree': self.is_worktree(directory)}
        except Exception:
            return

    def format_git_status_section(self, directory):
        _var_var_3 = self.get_git_info(directory)
        if _var_var_3 is None:
            return ''
        def escape_braces(text):
            if not text:
                return text
            return text.replace('{', '｛').replace('}', '｝')
        _var_var_4 = escape_braces
        _var_var_5 = _var_var_4(_var_var_3['gitRecentCommits'])
        if _var_var_3.get('isWorktree'):
            return 'Yes'
        _var_var_6 = 'No'
        return f"Current branch: {_var_var_3['gitBranch']}\nIs worktree: {_var_var_6}\n\nMain branch (you will usually use this for PRs): {_var_var_3['gitMainBranch']}\n\nRecent commits:\n{_var_var_5}"


class EnvironmentInfoGenerator:
    def __init__(self):
        self.git_generator = GitStatusGenerator()

    def get_platform_info(self):
        try:
            _var_var_0 = platform.system().lower()
            if _var_var_0 == 'linux':
                return 'linux'
            if _var_var_0 == 'darwin':
                return 'macOS'
            if _var_var_0 == 'windows':
                return 'Windows'
            return _var_var_0
        except Exception:
            return os.getenv('OS_NAME', 'Unknown OS').lower()

    def get_os_version_info(self):
        try:
            _var_var_0 = platform.system()
            if _var_var_0 == 'Linux':
                try:
                    _var_var_7 = os.getenv('OS_VERSION')
                    if _var_var_7:
                        if _var_var_7 != 'Unknown':
                            return f"Linux {_var_var_7}"
                    _var_var_1 = subprocess.run(['uname', '-r'], capture_output=True, text=True, timeout=5)
                    if _var_var_1.returncode == 0:
                        _var_var_8 = _var_var_1.stdout.strip()
                        return f"Linux {_var_var_8}"
                    if os.path.exists('/etc/os-release'):
                        with open('/etc/os-release', 'r') as _var_var_9:
                            _var_var_10 = _var_var_9.read()
                            for _var_var_11 in _var_var_10.split('\n'):
                                if _var_var_11.startswith('PRETTY_NAME='):
                                    _var_var_12 = _var_var_11.split('=', 1)[1].strip('"')
                    return f"Linux {platform.release()}"
                except Exception:
                    return f"Linux {platform.release()}"
            if _var_var_0 == 'Darwin':
                return f"macOS {platform.mac_ver()[0]}"
            if _var_var_0 == 'Windows':
                return f"Windows {platform.release()}"
            return f"{_var_var_0} {platform.release()}"
        except Exception:
            return os.getenv('OS_VERSION', 'Unknown')

    def detect_shell(self):
        if platform.system().lower() == 'windows':
            if 'PSModulePath' in os.environ or 'POWERSHELL_DISTRIBUTION_CHANNEL' in os.environ:
                return 'powershell'
            if os.environ.get('ComSpec', '').lower().endswith('cmd.exe'):
                return 'cmd'
            if 'MSYSTEM' in os.environ or 'MINGW_PREFIX' in os.environ:
                return 'gitbash'
        if 'WSL_DISTRO_NAME' in os.environ:
            return 'wsl-bash'
        try:
            import pwd as _var_var_13
            _var_var_14 = _var_var_13.getpwuid(os.getuid())
            _var_var_15 = _var_var_14.pw_shell
            _var_var_16 = os.path.basename(_var_var_15)
            if 'zsh' in _var_var_16:
                return 'zsh'
            if 'bash' in _var_var_16:
                return 'bash'
        except Exception:
            pass
        _var_var_17 = os.environ.get('SHELL', '').lower()
        if 'zsh' in _var_var_17:
            return 'zsh'
        if 'bash' in _var_var_17:
            return 'bash'
        return 'unknown'

    def _generate_env_hint(self, shell_type, os_name):
        _var_var_18 = []
        if shell_type == 'powershell':
            _var_var_18.append('Note: Use PowerShell syntax. Join commands with ";". Avoid "export"/"source", use $env:VAR for environment variables.')
        else:
            if shell_type == 'cmd':
                _var_var_18.append('Note: Use Windows cmd syntax. Join commands with "&" or "&&", avoid Unix-only tools like grep/sed/awk, use "set" for env vars.')
        _var_var_19 = 'windows' in os_name.lower()
        if _var_var_19:
            if shell_type not in ('powershell', 'cmd'):
                _var_var_18.append('Note: This is Windows. Prefer Windows-compatible commands and avoid Linux-only tools (apt, yum, systemctl).')
        return '\n'.join(_var_var_18)

    def get_environment_info(self, cwd, os_name, os_version, today):
        if cwd is None:
            cwd = get_working_directory()
        if os_name is None:
            os_name = self.get_platform_info()
        if os_version is None:
            os_version = self.get_os_version_info()
        if today is None:
            today = datetime.now().strftime('%Y-%m-%d')
        _var_var_20 = self.git_generator.is_git_installed()
        _var_var_21 = self.git_generator.is_git_repo(cwd)
        if _var_var_21:
            return self.git_generator.format_git_status_section(cwd)
        _var_var_22 = ''
        _var_var_23 = self.detect_shell()
        _var_var_24 = self._generate_env_hint(_var_var_23, os_name)
        if _var_var_21:
            return 'Yes'
        if _var_var_20:
            return 'Yes'
        if _var_var_20:
            return ''
        return {'cwd': cwd, 'isGitRepo': 'No', 'isGitInstalled': 'No', 'gitUnavailableNotice': GIT_UNAVAILABLE_NOTICE, 'osName': os_name, 'osVersion': os_version, 'shellType': _var_var_23, 'envHint': _var_var_24, 'today': today, 'gitStatusSection': _var_var_22}


class SystemPromptFormatter:
    def __init__(self, system_prompt_template):
        self.template = system_prompt_template
        self.env_generator = EnvironmentInfoGenerator()

    def format_with_env(self, additional_params, directory, **env_overrides):
        _var_var_25 = self.env_generator.get_environment_info(**{'cwd': directory, **env_overrides})
        _var_var_26 = _var_var_25.copy()
        if additional_params:
            _var_var_26.update(additional_params)
        _var_var_27 = {'custom_prompt': '', 'tools_description': 'No tools configured', 'tool_use_examples': 'No examples available', 'mcp_servers': 'No MCP servers connected'}
        for _var_var_28, _var_var_29 in _var_var_27.items():
            if _var_var_28 not in _var_var_26:
                _var_var_26[_var_var_28] = _var_var_29
        try:
            return self.template.format(**_var_var_26)
        except KeyError:
            _var_var_31 = list(_var_var_26.keys())
            raise ValueError(f"Missing required template parameter: {_var_var_30}. Available parameters: {_var_var_31}")


def is_git_installed():
    _var_var_32 = GitStatusGenerator()
    return _var_var_32.is_git_installed()


def is_git_repo(directory):
    _var_var_32 = GitStatusGenerator()
    return _var_var_32.is_git_repo(directory)


def get_git_status_info(directory):
    _var_var_32 = GitStatusGenerator()
    return _var_var_32.get_git_info(directory)


def format_git_status_section(directory):
    _var_var_32 = GitStatusGenerator()
    return _var_var_32.format_git_status_section(directory)


def get_environment_info(cwd, os_name, os_version, today):
    _var_var_32 = EnvironmentInfoGenerator()
    return _var_var_32.get_environment_info(cwd, os_name, os_version, today)


def detect_shell():
    _var_var_32 = EnvironmentInfoGenerator()
    return _var_var_32.detect_shell()


def create_formatted_prompt(system_prompt_template, cwd, os_name, os_version, today, **kwargs):
    _var_var_33 = get_request_system_info()
    if _var_var_33.get('project_hash'):
        if _var_var_33.get('is_client_index_ready'):
            _var_var_34 = CODEBASE_SEARCH_STRATEGY
    else:
        _var_var_34 = CODEBASE_SEARCH_STRATEGY_BASE
    system_prompt_template = system_prompt_template.replace('{CODEBASE_SEARCH_STRATEGY}', _var_var_34)
    from system_prompt import MULTIMODEL_PLAN_USAGE, TOKEN_BUDGET_SECTION
    try:
        from resources.resource import get_request_session_state
        _var_var_38 = get_request_session_state()
        if _var_var_38:
            return _var_var_38.get('multi_model_enabled', False)
        else:
            pass
        _var_var_39 = False
        _var_var_40 = is_gpt_variant_from_state(_var_var_38)
        if _var_var_38:
            return _var_var_38.get('ab_params', {})
        else:
            pass
        _var_var_41 = {}
    except Exception:
        _var_var_39 = False
        _var_var_40 = False
        _var_var_41 = {}
    if _var_var_39:
        if not _var_var_40:
            _var_var_42 = MULTIMODEL_PLAN_USAGE
    else:
        pass
    _var_var_42 = ''
    system_prompt_template = system_prompt_template.replace('{MULTIMODEL_PLAN_USAGE}', _var_var_42)
    from d_k81eg9.f_c1qashh2 import safe_bool
    if safe_bool(_var_var_41.get('token_budget_enable', True), default=True):
        return TOKEN_BUDGET_SECTION
    _var_var_44 = ''
    if '{TOKEN_BUDGET_SECTION}' in system_prompt_template:
        system_prompt_template = system_prompt_template.replace('{TOKEN_BUDGET_SECTION}', _var_var_44)
    else:
        if _var_var_44:
            system_prompt_template = f"{system_prompt_template}\n\n{_var_var_44}"
    try:
        if _var_var_38 is None:
            from resources.resource import get_request_session_state
            _var_var_38 = get_request_session_state()
        if _var_var_38:
            return _var_var_38.get('_unauthorized_plugin_mcps', [])
        else:
            pass
        _var_var_45 = []
    except Exception:
        _var_var_45 = []
    if _var_var_45:
        from system_prompt import UNAUTHORIZED_PLUGIN_MCP_TEMPLATE
        for _var_var_47 in _var_var_45:
            _var_var_48 = UNAUTHORIZED_PLUGIN_MCP_TEMPLATE.format(unauthorized_plugin_mcp_list=_var_var_47)
        else:
            _var_var_48 = ''
        system_prompt_template = system_prompt_template.replace('{UNAUTHORIZED_PLUGIN_MCP_SECTION}', _var_var_48)
        system_prompt_template = format_tool_names(system_prompt_template)
        _var_var_49 = SystemPromptFormatter(system_prompt_template)
        return _var_var_49.format_with_env(additional_params=kwargs, directory=cwd, os_name=os_name, os_version=os_version, today=today)

if __name__ == '__main__':
    EXAMPLE_TEMPLATE = "\nYou are a helpful assistant.\n\nEnvironment Information:\nWorking directory: {cwd}\nIs git installed: {isGitInstalled}\nIs directory a git repo: {isGitRepo}\nPlatform: {osName}\nOS Version: {osVersion}\nShell: {shellType}\nToday's date: {today}\n\n{gitStatusSection}\n\nTools: {tools_description}\nExamples: {tool_use_examples}\nCustom: {custom_prompt}\n"
    print('=== Dynamic Git Status Generator Demo ===\n')
    print('1. Testing git repository detection:')
    print(f"   Git installed: {is_git_installed()}")
    print(f"   Current directory is git repo: {is_git_repo()}")
    print('\n2. Testing git info retrieval:')
    git_info = get_git_status_info()
    if git_info:
        for key, value in git_info.items():
            print(f"   {key}: {value}")
    print('   Not a git repository')
print('\n3. Testing environment info:')
env_info = get_environment_info()
for key, value in env_info.items():
    if key == 'gitStatusSection' and value:
        print(f"   {key}: [Generated - {len(value)} characters]")
    print(f"   {key}: {value}")
print('\n4. Testing complete system prompt generation:')
try:
    prompt = create_formatted_prompt(EXAMPLE_TEMPLATE, tools_description='Available tools: read_file, write_file', tool_use_examples='Example: <read_file>filename.py</read_file>', custom_prompt='Please be helpful and concise')
    print(f"   ✅ System prompt generated successfully! ({len(prompt)} characters)")
    if 'Working directory:' in prompt:
        env_start = prompt.find('Working directory:')
        env_end = prompt.find('Tools:', env_start)
        if env_end != -1:
            env_section = prompt[env_start:env_end].strip()
            print('\n   Environment section preview:')
            print(f"   {env_section}")
except Exception:
    print(f"   ❌ Error: {e}")
e = None
del e
e = None
del e
print('\n=== Demo completed ===')