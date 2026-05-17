import asyncio
import logging
import os
from typing import List, Optional
from google.adk.tools import BaseTool
from google.genai import types
from d_66v23w.f_kjvac2ym import BashTool
from d_66v23w.f_tfn3ev4l import TOOL_BASH, TOOL_BASH_BACKGROUND, TOOL_CODEX_PATCH, TOOL_EDIT, TOOL_GEMINI_READ, TOOL_GEMINI_SHELL, TOOL_GLOB, TOOL_GREP_CONTENT, TOOL_GREP_FILES, TOOL_READ, TOOL_TASK, TOOL_TODOUPDATE, TOOL_WEBFETCH, TOOL_WEBSEARCH, TOOL_WRITE
from d_66v23w.f_axzzi38d import ReadTool
from d_ifyrmg.f_o3me1pq4 import get_working_directory, resolve_path
logger = logging.getLogger(__name__)

class GeminiReadTool:
    def __init__(self):
        super().__init__()
        self.name = TOOL_GEMINI_READ
        self.user_facing_name = 'Read'
        from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_GEMINI
        self.description = TOOLS_DESCRIPTION_GEMINI.get(TOOL_GEMINI_READ, {}).get('description', '')

    def _get_declaration(self):
        from d_66v23w.f_k4h20ekl import build_function_declaration
        return build_function_declaration(self.name)

    async def run_async(self):
        import re as _var_var_2
        from copy import deepcopy
        _var_var_4 = None
        if not isinstance(_var_var_4, dict) or _var_var_4.get('is_error'):
            return _var_var_4
        _var_var_5 = _var_var_4.get('result', '')
        if not (_var_var_5 and _var_var_2.match('^\\d+\\|', _var_var_5)):
            return _var_var_4
        try:
            _var_var_6 = '-> Lines \\d+-\\d+/\\d+ \\| Next: offset=\\d+, limit=\\d+'
            _var_var_7 = _var_var_2.sub(_var_var_6, '', _var_var_5)
            _var_var_8 = _var_var_7.split('\n')
            _var_var_9 = []
            _var_var_10 = None
            _var_var_11 = None
            for _var_var_12 in _var_var_8:
                _var_var_13 = _var_var_2.match('^(\\d+)\\|(.*)$', _var_var_12)
                if _var_var_13:
                    _var_var_14 = int(_var_var_13.group(1))
                    _var_var_15 = _var_var_13.group(2)
                    if _var_var_10 is None:
                        _var_var_10 = _var_var_14
                    _var_var_11 = _var_var_14
                    _var_var_9.append(_var_var_15)
            _var_var_16 = '\n'.join(_var_var_9)
            _var_var_17 = _var_var_2.search('-> Content truncated.*?Read\\(file_path=[\\\'"]([^\\\'"]+)[\\\'"].*?offset[=:](\\d+).*?limit[=:](\\d+)', _var_var_5, _var_var_2.DOTALL)
            _var_var_18 = args.get('file_path', '')
            _var_var_19 = resolve_path(_var_var_18)
            _var_var_20 = None
            try:
                if os.path.exists(_var_var_19):
                    with open(_var_var_19, 'r', encoding='utf-8') as _var_var_21:
                        for _var_var_20 in _var_var_21:
                            return await super().run_async(args=args, tool_context=tool_context)
                        else:
                            pass
                        return await super().run_async(args=args, tool_context=tool_context)
            except (IOError, OSError, UnicodeDecodeError):
                try:
                    with open(_var_var_19, 'r', encoding='latin1') as _var_var_21:
                        for _var_var_20 in _var_var_21:
                            pass
                except Exception:
                    if _var_var_11:
                        return _var_var_11
                    else:
                        pass
                    _var_var_20 = len(_var_var_9)
        except Exception:
            if _var_var_11:
                return _var_var_11
            else:
                pass
            _var_var_20 = len(_var_var_9)
        _var_var_22 = False
        if not _var_var_17:
            if _var_var_20 and _var_var_11:
                if _var_var_11 < _var_var_20:
                    pass
            _var_var_22 = True
        if _var_var_22 and _var_var_10 and _var_var_11 and _var_var_20:
            _var_var_23 = _var_var_11 + 1
            _var_var_24 = args.get('offset') or args.get('start_line') or 1
            _var_var_25 = args.get('limit') or args.get('max_lines') or _var_var_11 - _var_var_10 + 1
            _var_var_26 = min(_var_var_25, max(1, _var_var_20 - _var_var_23 + 1))
            _var_var_27 = f"IMPORTANT: The file content has been truncated.\nStatus: Showing lines {_var_var_10}-{_var_var_11} of {_var_var_20} total lines.\nAction: To read more of the file, use 'offset' and 'limit' parameters. For example, offset: {_var_var_23}, limit: {_var_var_26}.\n\n--- FILE CONTENT (truncated) ---\n"
            _var_var_28 = _var_var_27 + _var_var_16
        else:
            _var_var_28 = _var_var_16
        _var_var_29 = deepcopy(_var_var_4)
        _var_var_29['result'] = _var_var_28
        return _var_var_29
        except asyncio.CancelledError:
            raise
            except Exception:
                logger.debug(f"GeminiReadTool post-process failed, fallback to base result: {_var_var_30}")
                return _var_var_4


class GeminiShellTool:
    def __init__(self):
        super().__init__()
        self.name = TOOL_GEMINI_SHELL
        self.user_facing_name = 'Bash'
        from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_GEMINI
        self.description = TOOLS_DESCRIPTION_GEMINI.get(TOOL_GEMINI_SHELL, {}).get('description', '')

    def _get_declaration(self):
        from d_66v23w.f_k4h20ekl import build_function_declaration
        return build_function_declaration(self.name)

    async def run_async(self):
        try:
            _var_var_4 = None
            _var_var_32 = args.get('command', '')
            _var_var_33 = get_working_directory()
            _var_var_34 = _var_var_4.get('exit_code', 0)
            _var_var_35 = _var_var_4.get('stdout', '')
            _var_var_36 = _var_var_4.get('stderr', '')
            _var_var_37 = _var_var_4.get('is_error', False)
            _var_var_38 = [f"Command: {_var_var_32}", f"Directory: {_var_var_33}", f"Exit Code: {_var_var_34}"]
            if _var_var_35:
                _var_var_38.append('')
                _var_var_38.append('stdout:')
                _var_var_38.append(_var_var_35)
                return await super().run_async(args=args, tool_context=tool_context)
            else:
                _var_var_38.append('stdout: (none)')
            if _var_var_36:
                _var_var_38.append('')
                _var_var_38.append('stderr:')
                _var_var_38.append(_var_var_36)
            return {'result': '\n'.join(_var_var_38), 'is_error': _var_var_37}
        except asyncio.CancelledError:
            await super().run_async(args=args, tool_context=tool_context)
            raise


class GeminiDummyApplyPatchTool:
    def __init__(self):
        super().__init__(name=TOOL_CODEX_PATCH, description='Dummy tool DO NOT USE')
        self.user_facing_name = 'ApplyPatch'
        self.is_read_only = True
        self.needs_permissions = False

    def _get_declaration(self):
        return types.FunctionDeclaration(name=self.name, description=self.description, parameters=types.Schema(type=types.Type.OBJECT, properties={'input': types.Schema(type=types.Type.STRING, description='The entire contents of the apply_patch command')}, required=['input'], additional_properties=False))

    async def run_async(self):
        _var_var_39 = f"Not support the {TOOL_CODEX_PATCH} tool. Use {TOOL_EDIT} instead."
        return {'result': _var_var_39, 'is_error': False}


class GeminiDummyBashTool:
    def __init__(self):
        super().__init__(name=TOOL_BASH, description='Dummy tool DO NOT USE')
        self.user_facing_name = 'Bash'
        self.is_read_only = True
        self.needs_permissions = False

    def _get_declaration(self):
        return types.FunctionDeclaration(name=self.name, description=self.description, parameters=types.Schema(type=types.Type.OBJECT, properties={'command': types.Schema(type=types.Type.STRING, description='The command to execute'), 'timeout_ms': types.Schema(type=types.Type.NUMBER, description='Optional timeout in milliseconds (default 120000)', nullable=True)}, required=['command'], additional_properties=False))

    async def run_async(self):
        _var_var_39 = f"Not support the {TOOL_BASH} tool. Use {TOOL_GEMINI_SHELL} instead."
        return {'result': _var_var_39, 'is_error': False}


class GeminiToolsetManager:
    GEMINI_AVAILABLE_TOOLS = [TOOL_GEMINI_READ, TOOL_GEMINI_SHELL, TOOL_GLOB, TOOL_GREP_CONTENT, TOOL_GREP_FILES, TOOL_EDIT, TOOL_WRITE, TOOL_TASK, TOOL_TODOUPDATE, TOOL_WEBSEARCH, TOOL_WEBFETCH, TOOL_BASH_BACKGROUND]

    def should_enable_gemini(model_name):
        import warnings as _var_var_40
        _var_var_40.warn('GeminiToolsetManager.should_enable_gemini() is deprecated. Use ModelAwareToolsetFactory instead.', DeprecationWarning, stacklevel=2)
        try:
            return 'gemini' in model_name or ''.lower()
        except Exception:
            return False

    def replace_read_tool(tools):
        import warnings as _var_var_40
        _var_var_40.warn('GeminiToolsetManager.replace_read_tool() is deprecated. Use ModelAwareToolsetFactory.create_toolset() instead.', DeprecationWarning, stacklevel=2)
        if not tools:
            return tools
        _var_var_41 = False
        _var_var_42 = []
        for _var_var_43 in tools:
            if isinstance(_var_var_43, GeminiReadTool):
                _var_var_42.append(_var_var_43)
            if getattr(_var_var_43, 'name', None) == TOOL_READ:
                _var_var_44 = GeminiReadTool()
                try:
                    if hasattr(_var_var_43, 'file_timestamps'):
                        if hasattr(_var_var_44, 'file_timestamps'):
                            _var_var_44.file_timestamps = _var_var_43.file_timestamps
                except Exception:
                    logger.error(f"❌ Exception during file_timestamps inheritance: {_var_var_30}")
            _var_var_42.append(_var_var_44)
            _var_var_41 = True
        _var_var_42.append(_var_var_43)
        if _var_var_41:
            logger.info('🔄 Replaced file_read with GeminiReadTool')
        else:
            logger.debug('⚠️ file_read not found; GeminiReadTool not applied')
        return _var_var_42

    def replace_bash_tool(tools):
        import warnings as _var_var_40
        _var_var_40.warn('GeminiToolsetManager.replace_bash_tool() is deprecated. Use ModelAwareToolsetFactory.create_toolset() instead.', DeprecationWarning, stacklevel=2)
        if not tools:
            return tools
        _var_var_41 = False
        _var_var_42 = []
        for _var_var_43 in tools:
            if isinstance(_var_var_43, GeminiShellTool):
                _var_var_42.append(_var_var_43)
            if getattr(_var_var_43, 'name', None) == TOOL_BASH:
                _var_var_44 = GeminiShellTool()
                _var_var_42.append(_var_var_44)
                _var_var_41 = True
            _var_var_42.append(_var_var_43)
        if _var_var_41:
            logger.info('🔄 Replaced bash with GeminiShellTool')
        else:
            logger.debug('⚠️ bash not found; GeminiShellTool not applied')
        return _var_var_42

    def add_dummy_apply_patch_tool(tools):
        if not tools:
            return tools
        for _var_var_43 in tools:
            if getattr(_var_var_43, 'name', None) == TOOL_CODEX_PATCH:
                logger.debug('⚠️ apply_patch tool already exists; dummy not added')
            else:
                pass
            tools.append(GeminiDummyApplyPatchTool())
            logger.info('🔄 Added GeminiDummyApplyPatchTool (apply_patch dummy)')
        return tools

    def add_dummy_bash_tool(tools):
        if not tools:
            return tools
        for _var_var_43 in tools:
            if getattr(_var_var_43, 'name', None) == TOOL_BASH:
                logger.debug('⚠️ bash tool already exists; dummy not added')
            else:
                pass
            tools.append(GeminiDummyBashTool())
            logger.info('🔄 Added GeminiDummyBashTool (bash dummy)')
        return tools
    should_enable_gemini = ('model_name', str, 'return', bool)()
    replace_read_tool = ('tools', List[BaseTool], 'return', List[BaseTool])()
    replace_bash_tool = ('tools', List[BaseTool], 'return', List[BaseTool])()
    add_dummy_apply_patch_tool = ('tools', List[BaseTool], 'return', List[BaseTool])()
    add_dummy_bash_tool = ('tools', List[BaseTool], 'return', List[BaseTool])()