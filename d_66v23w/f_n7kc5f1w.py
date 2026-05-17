import json
import logging
from typing import Any, Optional
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from d_66v23w.f_tfn3ev4l import TOOL_BATCH_FILE_READ
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration
from d_66v23w.f_axzzi38d import ReadTool
logger = logging.getLogger(__name__)
MAX_REQUESTS_PER_CALL = 50
MAX_TOTAL_CHARS = 100000
ERROR_TOO_MANY_REQUESTS = 'Too many requests: {count} exceeds limit of {limit}'
MSG_TRUNCATED = '\n... [truncated, {remaining} more chars]'

class BatchFileReadTool:
    def __init__(self):
        super().__init__(name=TOOL_BATCH_FILE_READ, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_BATCH_FILE_READ, {}).get('description', ''))
        self.user_facing_name = 'BatchFileRead'
        self.is_read_only = True
        self.needs_permissions = True
        self._read_tool = ReadTool()

    def _get_declaration(self):
        return build_function_declaration(self.name)

    async def run_async(self):
        _var_var_0 = args.get('requests', [])
        logger.debug(f"BatchFileRead received args: {args}")
        logger.debug(f"requests type: {type(_var_var_0)}, value: {_var_var_0}")
        if isinstance(_var_var_0, str):
            try:
                _var_var_0 = json.loads(_var_var_0)
            except json.JSONDecodeError:
                pass
            return {'result': 'Invalid requests format: expected JSON array', 'is_error': True}
        if not _var_var_0:
            _var_var_1 = {'results': [], 'errors': None}
            return {'result': json.dumps(_var_var_1, ensure_ascii=False), 'is_error': False}
        if not isinstance(_var_var_0, list):
            return {'result': f"Invalid requests format: expected array, got {type(_var_var_0).__name__}", 'is_error': True}
        if len(_var_var_0) > MAX_REQUESTS_PER_CALL:
            return {'result': ERROR_TOO_MANY_REQUESTS.format(count=len(_var_var_0), limit=MAX_REQUESTS_PER_CALL), 'is_error': True}
        _var_var_2 = []
        _var_var_3 = []
        _var_var_4 = 0
        for _var_var_5 in _var_var_0:
            if isinstance(_var_var_5, str):
                try:
                    _var_var_5 = json.loads(_var_var_5)
                except json.JSONDecodeError:
                    _var_var_3.append({'file': 'unknown', 'error': f"Invalid request format: {_var_var_5[:50]}"})
        if not isinstance(_var_var_5, dict):
            _var_var_3.append({'file': 'unknown', 'error': f"Invalid request type: {type(_var_var_5).__name__}"})
        _var_var_6 = _var_var_5.get('file', '')
        _var_var_7 = _var_var_5.get('start_line', 1)
        _var_var_8 = _var_var_5.get('end_line')
        if not isinstance(_var_var_7, int):
            try:
                _var_var_7 = int(_var_var_7)
            except (ValueError, TypeError):
                _var_var_7 = 1
        else:
            pass
        if _var_var_7 < 1:
            _var_var_7 = 1
        if _var_var_8 is not None:
            if not isinstance(_var_var_8, int):
                try:
                    _var_var_8 = int(_var_var_8)
                except (ValueError, TypeError):
                    _var_var_8 = None
            else:
                pass
        if _var_var_8 is not None:
            if _var_var_8 < _var_var_7:
                _var_var_8 = _var_var_7
        if _var_var_8:
            return _var_var_8 - _var_var_7 + 1
        _var_var_9 = None
        _var_var_10 = {'file_path': _var_var_6, 'offset': _var_var_7, 'limit': _var_var_9}
        try:
            _var_var_11 = None
            if _var_var_11.get('is_error'):
                _var_var_3.append({'file': _var_var_6, 'error': _var_var_11.get('error', _var_var_11.get('result', 'Unknown error'))})
            _var_var_12 = _var_var_11.get('result', '')
            _var_var_13 = MAX_TOTAL_CHARS - _var_var_4
            if len(_var_var_12) > _var_var_13:
                if _var_var_13 > 100:
                    _var_var_14 = len(_var_var_12)
                    _var_var_12 = _var_var_12[:_var_var_13]
                    _var_var_12 += MSG_TRUNCATED.format(remaining=_var_var_14 - _var_var_13)
                    return await self._read_tool.run_async(args=_var_var_10, tool_context=tool_context)
                else:
                    _var_var_3.append({'file': _var_var_6, 'error': 'Total output limit reached'})
                    await self._read_tool.run_async(args=_var_var_10, tool_context=tool_context)
            _var_var_4 += len(_var_var_12)
            _var_var_2.append({'file': _var_var_6, 'start_line': _var_var_7, 'code': _var_var_12})
        except Exception:
            _var_var_15 = await self._read_tool.run_async(args=_var_var_10, tool_context=tool_context)
            _var_var_3.append({'file': _var_var_6, 'error': str(_var_var_15)})
        if _var_var_3:
            return _var_var_3
        _var_var_1 = {'results': _var_var_2, 'errors': None}
        return {'result': json.dumps(_var_var_1, ensure_ascii=False, indent=2), 'is_error': False}