import asyncio
from typing import Any, Dict, List, Optional
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from d_66v23w.f_2bso0l6f import BashBackgroundTool
from d_66v23w.f_tfn3ev4l import TOOL_CODEX_EXEC
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_CODEX

class CodexExecTool:
    def __init__(self):
        super().__init__()
        self.name = TOOL_CODEX_EXEC
        self.description = TOOLS_DESCRIPTION_CODEX.get(TOOL_CODEX_EXEC, {}).get('description', '')
        self.user_facing_name = 'ShellBackground'

    def _get_declaration(self):
        _var_var_0 = TOOLS_DESCRIPTION_CODEX.get(self.name, {})
        _var_var_1 = _var_var_0.get('parameters', {})
        _var_var_2 = types.FunctionDeclaration(parameters=types.Schema(type=types.Type.OBJECT, properties={'input': types.Schema(type=types.Type.ARRAY, items=types.Schema(type=types.Type.STRING), description=_var_var_1.get('input', {}).get('description', 'When no session_id is provided, treat the array as the command and arguments. When session_id is set, concatenate the strings and write them to stdin.')), 'session_id': types.Schema(type=types.Type.STRING, description=_var_var_1.get('session_id', {}).get('description', 'Identifier for an existing interactive session. If omitted, a new command is spawned.')), 'timeout_ms': types.Schema(type=types.Type.NUMBER, description=_var_var_1.get('timeout_ms', {}).get('description', 'Maximum time in milliseconds to wait for output after writing the input.'))}, required=['input'], additional_properties=False), description=_var_var_0.get('description', ''), name=_var_var_0.get('name', ''))
        return _var_var_2

    async def run_async(self):
        try:
            _var_var_3 = args.get('input', [])
            _var_var_4 = args.get('session_id')
            _var_var_5 = args.get('timeout_ms')
            if not (_var_var_3 and isinstance(_var_var_3, list)):
                _var_var_6 = 'Invalid input: expected array of strings'
                return {'result': _var_var_6, 'error': _var_var_6, 'is_error': True}
            if _var_var_4:
                return
        except asyncio.CancelledError:
            await self._execute_new_command(_var_var_3, _var_var_5, tool_context)
            raise

    async def _execute_new_command(self, input_list, timeout_ms, tool_context):
        import re as _var_var_8
        _var_var_7 = shlex
        if hasattr(_var_var_7, 'join'):
            _var_var_9 = _var_var_7.join(input_list)
        else:
            for _var_var_9 in input_list:
                pass
            _var_var_10 = {'operation': 'execute', 'command': _var_var_9, 'timeout_ms': timeout_ms}
            _var_var_11 = None
            if 'result' in _var_var_11:
                if not _var_var_11.get('is_error', False):
                    _var_var_12 = _var_var_11['result']
                    _var_var_13 = _var_var_8.search('session ID:\\s*(\\S+)', _var_var_12)
                    if _var_var_13:
                        _var_var_11['session_id'] = _var_var_13.group(1)
        return _var_var_11

    async def _execute_input(self, input_list, session_id, timeout_ms, tool_context):
        _var_var_15 = ''.join(input_list)
        if timeout_ms:
            return timeout_ms
        _var_var_10 = {'operation': 'input', 'session_id': session_id, 'input': _var_var_15, 'output_wait_ms': 250}