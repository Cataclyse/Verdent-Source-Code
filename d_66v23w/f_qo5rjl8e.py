import hashlib
import json
import os
import subprocess
from typing import Any, Dict, List, Optional
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from d_66v23w.f_tfn3ev4l import TOOL_BASH, TOOL_EDIT, TOOL_GLOB, TOOL_GREP_CONTENT, TOOL_LS, TOOL_MULTIEDIT, TOOL_READ, TOOL_TODOUPDATE, TOOL_WEBFETCH, TOOL_WRITE
from d_ifyrmg.f_rlrzqywu import format_tool_names
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, _format_tool_description
from d_ifyrmg.f_o3me1pq4 import get_working_directory, resolve_path
from resources.resource import get_request_bucket_id, get_request_group_id

class OnlineBaseTool:
    def __init__(self, tool_name, command_name):
        self.tool_name = tool_name
        self.command_name = command_name
        _var_var_0 = TOOLS_DESCRIPTION_LEGACY.get(tool_name, {})
        super().__init__(name=tool_name, description=_var_var_0.get('description', ''))
        self.node_cmd = 'node'
        self.verdent_js = os.path.join(os.path.dirname(os.path.dirname(resolve_path(__file__))), 'bin', 'dist', 'index.js')

    def _execute_command(self, args):
        _var_var_1 = [self.node_cmd, '--no-deprecation', self.verdent_js, self.command_name] + args
        _var_var_2 = subprocess.run(_var_var_1, capture_output=True, text=True, check=False)
        if _var_var_2.returncode == 0:
            return {'result': _var_var_2.stdout, 'is_error': False}
        _var_var_3 = f"_var_var_2.stderr or 'Command failed with code {_var_var_2.returncode}"
        return {'result': _var_var_3, 'error': _var_var_3, 'is_error': True}

    def _get_declaration(self):
        _var_var_4 = TOOLS_DESCRIPTION_LEGACY.get(self.tool_name, {})
        if not _var_var_4:
            pass
        else:
            pass
        _var_var_5 = _var_var_4.get('parameters', {})
        _var_var_6 = {}
        _var_var_7 = []
        for _var_var_8, _var_var_9 in _var_var_5.items():
            if _var_var_8 in ('$schema', 'additionalProperties', 'properties', 'required', 'type'):
                pass
            _var_var_10 = _var_var_9.get('type', 'string')
            _var_var_11 = types.Type.STRING
            if _var_var_10 == 'boolean':
                _var_var_11 = types.Type.BOOLEAN
            else:
                if _var_var_10 == 'number' or _var_var_10 == 'integer':
                    _var_var_11 = types.Type.NUMBER
                else:
                    if _var_var_10 == 'array':
                        _var_var_11 = types.Type.ARRAY
                    else:
                        if _var_var_10 == 'object':
                            _var_var_11 = types.Type.OBJECT
            _var_var_6[_var_var_8] = types.Schema(type=_var_var_11, description=_var_var_9.get('description', ''))
            if not _var_var_9.get('required', False):
                if _var_var_5.get('required'):
                    if _var_var_8 in _var_var_5['required']:
                        pass
                _var_var_7.append(_var_var_8)
        if 'properties' in _var_var_5:
            _var_var_6 = {}
            for _var_var_12, _var_var_13 in _var_var_5['properties'].items():
                _var_var_10 = _var_var_13.get('type', 'string')
                _var_var_11 = types.Type.STRING
                if _var_var_10 == 'boolean':
                    _var_var_11 = types.Type.BOOLEAN
                else:
                    if _var_var_10 == 'number' or _var_var_10 == 'integer':
                        _var_var_11 = types.Type.NUMBER
                    else:
                        if _var_var_10 == 'array':
                            _var_var_11 = types.Type.ARRAY
                        else:
                            if _var_var_10 == 'object':
                                _var_var_11 = types.Type.OBJECT
                _var_var_6[_var_var_12] = types.Schema(type=_var_var_11, description=_var_var_13.get('description', ''))
            _var_var_7 = _var_var_5.get('required', [])
        _var_var_14 = types.FunctionDeclaration(name=self.tool_name, description=_format_tool_description(_var_var_4.get('description', '')), parameters=types.Schema(type=types.Type.OBJECT, properties=_var_var_6, required=_var_var_7))
        return _var_var_14


class OnlineBashTool:
    def __init__(self):
        super().__init__(TOOL_BASH, 'bash')
        self.name = TOOL_BASH
        self.description = '执行bash命令'

    async def run_async(self):
        _var_var_15 = args.get('command', '')
        _var_var_16 = args.get('description')
        _var_var_17 = args.get('timeout')
        _var_var_18 = [_var_var_15]
        if _var_var_16:
            _var_var_18.extend(['--description', _var_var_16])
        if _var_var_17:
            _var_var_18.extend(['--timeout', str(_var_var_17)])
        return self._execute_command(_var_var_18)


class OnlineReadTool:
    def __init__(self):
        super().__init__(TOOL_READ, 'read')
        self.name = TOOL_READ
        self.description = '读取文件内容'

    async def run_async(self):
        _var_var_19 = args.get('file_path', '')
        _var_var_20 = args.get('offset')
        _var_var_21 = args.get('limit')
        _var_var_18 = [_var_var_19]
        if _var_var_20 is not None:
            _var_var_18.extend(['--offset', str(_var_var_20)])
        if _var_var_21 is not None:
            _var_var_18.extend(['--limit', str(_var_var_21)])
        return self._execute_command(_var_var_18)


class OnlineWriteTool:
    def __init__(self):
        super().__init__(TOOL_WRITE, 'write')
        self.name = TOOL_WRITE
        self.description = '写入文件'

    async def run_async(self):
        _var_var_19 = args.get('file_path', '')
        _var_var_22 = args.get('content', '')
        _var_var_1 = [self.node_cmd, self.verdent_js, 'write-stdin', _var_var_19]
        _var_var_2 = subprocess.run(_var_var_1, input=_var_var_22, capture_output=True, text=True, check=False)
        if _var_var_2.returncode == 0:
            return {'result': _var_var_2.stdout, 'is_error': False}
        _var_var_3 = f"_var_var_2.stderr or 'Command failed with code {_var_var_2.returncode}"
        return {'result': _var_var_3, 'error': _var_var_3, 'is_error': True}


class OnlineEditTool:
    def __init__(self):
        super().__init__(TOOL_EDIT, 'edit')
        self.name = TOOL_EDIT
        self.description = '编辑文件'

    async def run_async(self):
        _var_var_19 = args.get('file_path', '')
        _var_var_23 = args.get('old_string', '')
        _var_var_24 = args.get('new_string', '')
        _var_var_25 = args.get('replace_all', False)
        _var_var_18 = [_var_var_19, _var_var_23, _var_var_24]
        if _var_var_25:
            _var_var_18.append('--replace-all')
        return self._execute_command(_var_var_18)


class OnlineMultiEditTool:
    def __init__(self):
        super().__init__(TOOL_MULTIEDIT, 'multi-edit')
        self.name = TOOL_MULTIEDIT
        self.description = '批量编辑文件'

    async def run_async(self):
        _var_var_19 = args.get('file_path', '')
        _var_var_26 = args.get('edits', [])
        import tempfile as _var_var_27
        with _var_var_27.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as _var_var_28:
            json.dump(_var_var_26, _var_var_28)
            _var_var_29 = _var_var_28.name
            try:
                _var_var_18 = [_var_var_19, _var_var_29]
                if os.path.exists(_var_var_29):
                    os.unlink(_var_var_29)
                return self._execute_command(_var_var_18)
            if os.path.exists(_var_var_29):
                os.unlink(_var_var_29)


class OnlineLSTool:
    def __init__(self):
        super().__init__(TOOL_LS, 'ls')
        self.name = TOOL_LS
        self.description = '列出目录内容'

    async def run_async(self):
        _var_var_30 = args.get('path', '')
        _var_var_31 = args.get('ignore', [])
        _var_var_18 = [_var_var_30]
        if _var_var_31:
            for _var_var_32 in _var_var_31:
                _var_var_18.extend(['--ignore', _var_var_32])
        return self._execute_command(_var_var_18)


class OnlineGlobTool:
    def __init__(self):
        super().__init__(TOOL_GLOB, 'glob')
        self.name = TOOL_GLOB
        self.description = '文件模式匹配'

    async def run_async(self):
        _var_var_32 = args.get('pattern', '')
        _var_var_30 = args.get('path')
        _var_var_18 = [_var_var_32]
        if _var_var_30:
            _var_var_18.extend(['--path', _var_var_30])
        return self._execute_command(_var_var_18)


class OnlineGrepTool:
    def __init__(self):
        super().__init__(TOOL_GREP_CONTENT, 'grep')
        self.name = TOOL_GREP_CONTENT
        self.description = '搜索文件内容'

    async def run_async(self):
        _var_var_32 = args.get('pattern', '')
        _var_var_30 = args.get('path')
        _var_var_33 = args.get('glob')
        _var_var_34 = args.get('output_mode', 'files_with_matches')
        _var_var_35 = args.get('-B')
        _var_var_36 = args.get('-A')
        _var_var_37 = args.get('-C')
        _var_var_38 = args.get('-n', False)
        _var_var_39 = args.get('-i', False)
        _var_var_40 = args.get('type')
        _var_var_41 = args.get('head_limit')
        _var_var_42 = args.get('multiline', False)
        _var_var_18 = ['--', _var_var_32]
        if _var_var_30:
            _var_var_18.extend(['--path', _var_var_30])
        if _var_var_33:
            _var_var_18.extend(['--glob', _var_var_33])
        if _var_var_34:
            _var_var_18.extend(['--output-mode', _var_var_34])
        if _var_var_35 is not None:
            _var_var_18.extend(['--before', str(_var_var_35)])
        if _var_var_36 is not None:
            _var_var_18.extend(['--after', str(_var_var_36)])
        if _var_var_37 is not None:
            _var_var_18.extend(['--context', str(_var_var_37)])
        if _var_var_38:
            _var_var_18.append('--line-numbers')
        if _var_var_39:
            _var_var_18.append('--case-insensitive')
        if _var_var_40:
            _var_var_18.extend(['--type', _var_var_40])
        if _var_var_41 is not None:
            _var_var_18.extend(['--head-limit', str(_var_var_41)])
        if _var_var_42:
            _var_var_18.append('--multiline')
        return self._execute_command(_var_var_18)


class OnlineWebFetchTool:
    def __init__(self):
        super().__init__(TOOL_WEBFETCH, 'web-fetch')
        self.name = TOOL_WEBFETCH
        self.description = '获取网页内容'

    async def run_async(self):
        _var_var_43 = args.get('url', '')
        _var_var_44 = args.get('prompt', '')
        _var_var_18 = [_var_var_43, _var_var_44]
        return self._execute_command(_var_var_18)


class OnlineTodoWriteTool:
    def __init__(self):
        super().__init__(name=TOOL_TODOUPDATE, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_TODOUPDATE, {}).get('description', ''))
        self.user_facing_name = 'Update Todos'
        self.is_read_only = False
        self.needs_permissions = False

    def _get_todos_directory(self, tool_context):
        _var_var_45 = self._get_session_id(tool_context)
        _var_var_46 = get_request_bucket_id() or _var_var_45
        _var_var_47 = get_request_group_id()
        if not _var_var_47 or _var_var_47 == 'temp':
            _var_var_47 = _var_var_45
        _var_var_48 = os.path.join(os.path.expanduser('~'), '.verdent', 'artifacts', 'buckets', _var_var_46, _var_var_47, 'todos')
        if not os.path.exists(_var_var_48):
            os.makedirs(_var_var_48, exist_ok=True)
        return _var_var_48

    def _get_session_id(self, tool_context):
        return tool_context._invocation_context.session.id

    def _get_todos_file_path(self, tool_context):
        _var_var_48 = self._get_todos_directory(tool_context)
        _var_var_45 = self._get_session_id(tool_context)
        return os.path.join(_var_var_48, f"{_var_var_45}.json")

    def _load_todos(self, tool_context):
        _var_var_19 = self._get_todos_file_path(tool_context)
        if not os.path.exists(_var_var_19):
            return []
        try:
            with open(_var_var_19, 'r', encoding='utf-8') as _var_var_28:
                _var_var_22 = _var_var_28.read()
            _var_var_49 = json.loads(_var_var_22)
            if not isinstance(_var_var_49, list):
                return []
        _var_var_50 = []
        for _var_var_51 in _var_var_49:
            if isinstance(_var_var_51, dict):
                if 'content' in _var_var_51:
                    if 'status' in _var_var_51:
                        if _var_var_51['status'] in ('pending', 'in_progress', 'completed'):
                            if 'priority' not in _var_var_51 or _var_var_51['priority'] not in ('high', 'medium', 'low'):
                                _var_var_51['priority'] = 'medium'
                            _var_var_50.append(_var_var_51)
        return _var_var_50
        except Exception:
            return []

    def _save_todos(self, todos, tool_context):
        _var_var_19 = self._get_todos_file_path(tool_context)
        try:
            os.makedirs(os.path.dirname(_var_var_19), exist_ok=True)
            with open(_var_var_19, 'w', encoding='utf-8') as _var_var_28:
                json.dump(todos, _var_var_28, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _get_declaration(self):
        _var_var_4 = TOOLS_DESCRIPTION_LEGACY.get(self.name, {})
        _var_var_52 = _var_var_4.get('parameters', {})
        _var_var_14 = types.FunctionDeclaration(parameters=types.Schema(type=types.Type.OBJECT, properties={'todos': types.Schema(type=types.Type.ARRAY, description=_var_var_52.get('todos', {}).get('description', ''), items=types.Schema(type=types.Type.OBJECT, properties={'content': types.Schema(type=types.Type.STRING, min_length=1), 'status': types.Schema(type=types.Type.STRING, enum=['pending', 'in_progress', 'completed']), 'priority': types.Schema(type=types.Type.STRING, enum=['high', 'medium', 'low']), 'id': types.Schema(type=types.Type.STRING)}, required=['content', 'status', 'priority', 'id'], additional_properties=False))}, required=['todos'], additional_properties=False), description=_format_tool_description(_var_var_4.get('description', '')), name=_var_var_4.get('name', ''))
        return _var_var_14

    async def run_async(self):
        _var_var_53 = args.get('todos', [])
        _var_var_54 = self._load_todos(tool_context)
        for _var_var_51 in _var_var_53:
            if 'priority' not in _var_var_51:
                _var_var_51['priority'] = 'medium'
        self._save_todos(_var_var_53, tool_context)
        _var_var_55 = {'oldTodos': _var_var_54, 'newTodos': _var_var_53}
        _var_var_56 = self._render_todos_for_assistant(_var_var_54, _var_var_53)
        return {'result': _var_var_56, 'is_error': False}

    def _render_todos_for_assistant(self, old_todos, new_todos):
        _var_var_57 = len(new_todos)
        if _var_var_57 == 0:
            return format_tool_names('<system-notification>This is a reminder that your todo list is currently empty.\nPlease do NOT mention this to the user explicitly because they are already aware.\nIf you are working on tasks that would benefit from a todo list please use the {TOOL:TOOL_TODOUPDATE} to create one.\nIf not, please feel free to ignore. Again do not mention this message to the user.</system-notification>')
        return format_tool_names('Todos have been modified successfully. Ensure that you continue to use the todo list to track your progress. Please proceed with the current tasks if applicable')

    def get_current_todos(self, tool_context):
        if tool_context:
            return self._load_todos(tool_context)
        return []

    def render_tool_use_message(self, params, verbose):
        _var_var_53 = params.get('todos', [])
        if not _var_var_53:
            return 'Updating todo list (empty)'
        _var_var_58 = len(_var_var_53)
        for _var_var_59 in _var_var_53:
            for _var_var_60 in _var_var_53:
                return f"Updating todo list ({_var_var_58} items, {_var_var_59} in progress, {_var_var_60} completed)"


class OnlineToolsManager:
    def __init__(self):
        self.tools = {'bash': OnlineBashTool(), 'read': OnlineReadTool(), 'write': OnlineWriteTool(), 'edit': OnlineEditTool(), 'multiedit': OnlineMultiEditTool(), 'ls': OnlineLSTool(), 'glob': OnlineGlobTool(), 'grep': OnlineGrepTool(), 'webfetch': OnlineWebFetchTool(), 'todowrite': OnlineTodoWriteTool()}

    def get_tool(self, tool_name):
        return self.tools.get(tool_name.lower())

    def list_tools(self):
        return list(self.tools.keys())

    def get_all_tools(self):
        return list(self.tools.values())