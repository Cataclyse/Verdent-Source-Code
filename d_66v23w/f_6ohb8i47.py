import asyncio
import os
from typing import Any, List, Optional
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from d_66v23w.f_kjvac2ym import BashTool
from d_66v23w.f_tfn3ev4l import TOOL_CODEX_SHELL
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_CODEX
from d_ifyrmg.f_o3me1pq4 import get_working_directory, resolve_path

class CodexShellTool:
    def __init__(self):
        super().__init__()
        self.name = TOOL_CODEX_SHELL
        self.description = TOOLS_DESCRIPTION_CODEX.get(TOOL_CODEX_SHELL, {}).get('description', '')
        self.user_facing_name = 'Shell'

    def _get_declaration(self):
        _var_var_0 = TOOLS_DESCRIPTION_CODEX.get(self.name, {})
        _var_var_1 = _var_var_0.get('parameters', {})
        _var_var_2 = types.FunctionDeclaration(parameters=types.Schema(type=types.Type.OBJECT, properties={'command': types.Schema(type=types.Type.ARRAY, items=types.Schema(type=types.Type.STRING), description=_var_var_1.get('command', {}).get('description', 'The command to execute')), 'workdir': types.Schema(type=types.Type.STRING, description=_var_var_1.get('workdir', {}).get('description', 'The working directory to execute the command in')), 'timeout_ms': types.Schema(type=types.Type.NUMBER, description=_var_var_1.get('timeout_ms', {}).get('description', 'The timeout for the command in milliseconds')), 'with_escalated_permissions': types.Schema(type=types.Type.BOOLEAN, description=_var_var_1.get('with_escalated_permissions', {}).get('description', 'Whether to request escalated permissions')), 'justification': types.Schema(type=types.Type.STRING, description=_var_var_1.get('justification', {}).get('description', 'Justification for escalated permissions'))}, required=['command'], additional_properties=False), description=_var_var_0.get('description', ''), name=_var_var_0.get('name', ''))
        return _var_var_2

    async def run_async(self):
        _var_var_3 = args.get('command', [])
        _var_var_4 = args.get('workdir')
        _var_var_5 = args.get('timeout_ms')
        _var_var_6 = args.get('with_escalated_permissions', False)
        _var_var_7 = args.get('justification', '')
        if not (_var_var_3 and isinstance(_var_var_3, list)):
            _var_var_8 = 'Invalid command: expected array of strings'
            return {'result': _var_var_8, 'error': _var_var_8, 'is_error': True}
        else:
            if _var_var_6:
                if not _var_var_7:
                    _var_var_8 = 'Justification required when with_escalated_permissions is true'
                    return {'result': _var_var_8, 'error': _var_var_8, 'is_error': True}
        _var_var_9 = self._build_command_string(_var_var_3)
        _var_var_10 = None
        if _var_var_4:
            if not os.path.isabs(_var_var_4):
                _var_var_4 = resolve_path(_var_var_4)
        if not os.path.exists(_var_var_4):
            _var_var_8 = f"Working directory does not exist: {_var_var_4}"
            return {'result': _var_var_8, 'error': _var_var_8, 'is_error': True}
        if not os.path.isdir(_var_var_4):
            _var_var_8 = f"Working directory is not a directory: {_var_var_4}"
            return {'result': _var_var_8, 'error': _var_var_8, 'is_error': True}
        _var_var_10 = get_working_directory()
        try:
            os.chdir(_var_var_4)
        except Exception:
            _var_var_8 = f"Failed to change directory to {_var_var_4}: {str(_var_var_11)}"
            return {'result': _var_var_8, 'error': _var_var_8, 'is_error': True}
        _var_var_12 = {'command': _var_var_9, 'timeout_ms': _var_var_5}
        try:
            _var_var_13 = None
            if _var_var_10 is not None:
                try:
                    os.chdir(_var_var_10)
                    return _var_var_13
                except Exception:
                    await super().run_async(args=_var_var_12, tool_context=tool_context)
            else:
                pass
        except asyncio.CancelledError:
            raise
        if _var_var_10 is not None:
            try:
                os.chdir(_var_var_10)
            except Exception:
                pass

    def _build_command_string(self, command_list):
        _var_var_14 = shlex
        if hasattr(_var_var_14, 'join'):
            return _var_var_14.join(command_list)
        return list(command_list())