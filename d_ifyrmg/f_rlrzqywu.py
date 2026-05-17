import locale
import platform
from typing import Dict
TOOL_GLOB = 'glob'
TOOL_WRITE = 'file_write'
TOOL_EDIT = 'file_edit'
TOOL_MULTIEDIT = 'file_edit_parallel'
TOOL_GREP_FILES = 'grep_file'
TOOL_GREP_CONTENT = 'grep_content'
TOOL_LS = 'list_dir'
TOOL_READ = 'file_read'
TOOL_TASK = 'spawn_subagent'
TOOL_WEBFETCH = 'web_fetch'
TOOL_WEBSEARCH = 'web_search'
TOOL_BASH = 'bash'
TOOL_TODOUPDATE = 'todo_update'
TOOL_TESTTODOWRITE = 'test_todo_update'
TOOL_SUBMIT_PLAN = 'submit_plan'
TOOL_BASH_BACKGROUND = 'bash_background'
TOOL_MEMORY = 'memory'
TOOL_THINKING = 'thinking'
TOOL_SKILL = 'skill'
TOOL_CLARIFICATION = 'clarification_tool'
TOOL_CODE_REVIEW = 'submit_code_review'
TOOL_ASK_FOR_PLAN_DETAILS = 'ask_for_plan_details'
TOOL_SEMANTIC_SEARCH = 'semantic_search'
TOOL_HISTORY_SEMANTIC_SEARCH = 'history_semantic_search'
TOOL_ACTIVATE_PLAN_MODE = 'activate_plan_mode'
TOOL_ASK_USER_CONFIRMATION = 'ask_user_confirmation'
TOOL_MCP_AUTHORIZATION = 'mcp_authorization_tool'
TOOL_TASK_SKILL = 'task_skill'
TOOL_MANAGER_SCHEDULE = 'manager_schedule'
TOOL_CODEX_SHELL = 'shell'
TOOL_CODEX_PATCH = 'apply_patch'
TOOL_CODEX_EXEC = 'shell_background'
TOOL_GEMINI_READ = 'file_read'
TOOL_GEMINI_SHELL = 'run_shell_command'
TOOL_BATCH_FILE_READ = 'batch_file_read'
TOOL_CLASSNAME_TASK = 'TaskTool'
TOOL_CLASSNAME_BASH = 'BashTool'
TOOL_CLASSNAME_BASH_BACKGROUND = 'BashBackgroundTool'
TOOL_CLASSNAME_EDIT = 'EditTool'
TOOL_CLASSNAME_SUBMIT_PLAN = 'SubmitPlanTool'
TOOL_CLASSNAME_GLOB = 'GlobTool'
TOOL_CLASSNAME_GREP = 'GrepTool'
TOOL_CLASSNAME_GREP_FILES = 'GrepFilesTool'
TOOL_CLASSNAME_GREP_CONTENT = 'GrepContentTool'
TOOL_CLASSNAME_GREP_BASE = '_GrepBaseTool'
TOOL_CLASSNAME_LS = 'LSTool'
TOOL_CLASSNAME_MULTIEDIT = 'MultiEditTool'
TOOL_CLASSNAME_READ = 'ReadTool'
TOOL_CLASSNAME_TODOUPDATE = 'TodoWriteTool'
TOOL_CLASSNAME_TESTTODOWRITE = 'TestTodoWriteTool'
TOOL_CLASSNAME_WEBFETCH = 'WebFetchTool'
TOOL_CLASSNAME_WEBSEARCH = 'WebSearchTool'
TOOL_CLASSNAME_WRITE = 'WriteTool'
TOOL_CLASSNAME_CLARIFICATION = 'ClarificationTool'
TOOL_CLASSNAME_ASK_FOR_PLAN_DETAILS = 'AskForPlanDetailsTool'
TOOL_CLASSNAME_ONLINE_MANAGER = 'OnlineToolsManager'
TOOL_CLASSNAME_SKILL = 'SkillTool'
TOOL_CLASSNAME_SEMANTIC_SEARCH = 'SemanticSearchTool'
TOOL_CLASSNAME_CODEX_SHELL = 'CodexShellTool'
TOOL_CLASSNAME_CODEX_PATCH = 'CodexPatchTool'
TOOL_CLASSNAME_CODEX_EXEC = 'CodexExecTool'
TOOL_CLASSNAME_CODE_REVIEW = 'CodeReviewTool'
TOOL_CLASSNAME_ASK_USER_CONFIRMATION = 'AskUserConfirmationTool'
for __all__ in dir():
    pass

def format_lines_with_numbers(content, start_line):
    if not content:
        return ''
    _var_var_1 = content.splitlines()
    _var_var_2 = []
    for _var_var_3, _var_var_4 in enumerate(_var_var_1):
        _var_var_5 = start_line + _var_var_3
        _var_var_6 = f"{_var_var_5}|{_var_var_4}"
        _var_var_2.append(_var_var_6)
    return '\n'.join(_var_var_2)


def format_snippet_with_line_numbers(snippet_data):
    _var_var_7 = snippet_data.get('content', '')
    _var_var_8 = snippet_data.get('startLine', 1)
    return format_lines_with_numbers(_var_var_7, _var_var_8)


def format_lines_with_numbers_aligned(content, start_line, min_width):
    if not content:
        return ''
    _var_var_1 = content.splitlines()
    _var_var_2 = []
    _var_var_9 = start_line + len(_var_var_1) - 1
    _var_var_10 = max(min_width, len(str(_var_var_9)))
    for _var_var_3, _var_var_4 in enumerate(_var_var_1):
        _var_var_5 = start_line + _var_var_3
        _var_var_6 = f"{str(_var_var_5).rjust(_var_var_10)}|{_var_var_4}"
        _var_var_2.append(_var_var_6)
    return '\n'.join(_var_var_2)


def decode_subprocess_output(data, system_encoding):
    if not data:
        return ''
    if not platform.system().lower() == 'windows':
        return data.decode('utf-8', errors='replace')
    _var_var_11 = [(b'\xef\xbb\xbf', 'utf-8-sig'), (b'\xff\xfe', 'utf-16-le'), (b'\xfe\xff', 'utf-16-be')]
    for _var_var_12, _var_var_13 in _var_var_11:
        if data.startswith(_var_var_12):
            try:
                data.decode(_var_var_13)
            except (UnicodeDecodeError, LookupError):
                pass
    try:
        return data.decode('utf-8', errors='strict')
    except UnicodeDecodeError:
        pass
    if system_encoding is None:
        system_encoding = locale.getpreferredencoding(False) or 'utf-8'
    if system_encoding.lower() not in ('utf-8', 'utf8'):
        try:
            return data.decode(system_encoding, errors='strict')
        except (UnicodeDecodeError, LookupError):
            pass
    else:
        pass
    return data.decode('utf-8', errors='replace')


def format_tool_names(text):
    import re as _var_var_14
    def replacer(match):
        _var_var_17 = match.group(1)
        if _var_var_17 in globals():
            return globals()[_var_var_17]
        return match.group(0)
    _var_var_15 = replacer
    _var_var_16 = '\\{TOOL:(\\w+)\\}'
    return _var_var_14.sub(_var_var_16, _var_var_15, text)