import logging
import os
import re
from typing import Any, Dict, List, Optional, Tuple
from agents import apply_diff
from resources.resource import get_request_group_id
from d_ifyrmg.f_o3me1pq4 import resolve_path
from d_ifyrmg.f_mwm18snr import EditRegionTracker
from google.adk.tools import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.adk.models.llm_request import LlmRequest
from pydantic import BaseModel
logger = logging.getLogger(__name__)

class ApplyPatchInput:
    __annotations__['type'] = str
    __annotations__['path'] = str
    __annotations__['diff'] = Optional[str]
    diff = ''


class ApplyPatchTool:
    __annotations__['cwd'] = Optional[str]
    cwd = None

    def __init__(self, cwd, **data):
        super().__init__(**{'name': 'apply_patch', 'description': 'Apply file patches (create, update, delete files)', **data})
        self.cwd = cwd
        self.is_read_only = False
        self.needs_permissions = True

    async def process_llm_request(self):
        llm_request.tools_dict[self.name] = self
        logger.debug(f"[apply_patch] Added to tools_dict: {self.name}")

    async def run_async(self):
        _var_var_0 = args.get('type')
        _var_var_1 = args.get('path')
        _var_var_2 = args.get('diff', '')
        logger.info(f"[apply_patch] Executing {_var_var_0} for {_var_var_1}")
        try:
            _var_var_3 = resolve_path(_var_var_1, cwd=self.cwd)
            if _var_var_0 == 'create_file':
                _var_var_4, _var_var_5, _var_var_6 = self._handle_create_file(_var_var_3, _var_var_2)
                if _var_var_4:
                    if _var_var_6 is not None:
                        self._record_write(tool_context, _var_var_1, _var_var_6)
            else:
                if _var_var_0 == 'update_file':
                    _var_var_4, _var_var_5, _var_var_7, _var_var_6 = self._handle_update_file(_var_var_3, _var_var_2)
                    if _var_var_4:
                        if _var_var_7 is not None:
                            if _var_var_6 is not None:
                                self._record_diff_regions(tool_context, _var_var_1, _var_var_2, _var_var_7, _var_var_6)
                else:
                    if _var_var_0 == 'delete_file':
                        _var_var_4, _var_var_5 = self._handle_delete_file(_var_var_3)
                    else:
                        _var_var_4 = False
                        _var_var_5 = f"Unknown operation type: {_var_var_0}"
            return {'result': _var_var_5, 'is_error': not _var_var_4}
        except Exception:
            logger.error(f"[apply_patch] Error: {_var_var_8}")
            _var_var_9 = f"Error: {str(_var_var_8)}"
            return {'result': _var_var_9, 'is_error': True}

    def _handle_create_file(self, file_path, diff):
        _var_var_10 = os.path.dirname(file_path)
        if _var_var_10:
            if not os.path.exists(_var_var_10):
                os.makedirs(_var_var_10, exist_ok=True)
        if diff:
            _var_var_11 = apply_diff('', diff, mode='create')
            with open(file_path, 'w', encoding='utf-8') as _var_var_12:
                _var_var_12.write(_var_var_11)
            return (True, f"Created file: {file_path}", _var_var_11)
        with open(file_path, 'w', encoding='utf-8') as _var_var_12:
            _var_var_12.write('')
        return (True, f"Created empty file: {file_path}", '')

    def _handle_update_file(self, file_path, diff):
        if not os.path.exists(file_path):
            return (False, f"File not found: {file_path}", None, None)
        if not diff:
            return (False, 'No diff provided for update operation', None, None)
        with open(file_path, 'r', encoding='utf-8') as _var_var_12:
            _var_var_7 = _var_var_12.read()
            try:
                _var_var_6 = apply_diff(_var_var_7, diff)
            except ValueError:
                _var_var_13 = self._diagnose_diff_error(str(_var_var_8), _var_var_7)
        with open(file_path, 'w', encoding='utf-8') as _var_var_12:
            _var_var_12.write(_var_var_6)
        return (True, f"Updated file: {file_path}", _var_var_7, _var_var_6)

    def _diagnose_diff_error(self, error_msg, file_content):
        _var_var_15 = re.search('Invalid (?:EOF )?Context (\\d+):\\n(.+)', error_msg, re.DOTALL)
        if not _var_var_15:
            return 'hint: re-read the file and regenerate the diff.'
        _var_var_16 = int(_var_var_15.group(1))
        _var_var_17 = _var_var_15.group(2)
        _var_var_18 = _var_var_17.split('\n')[0]
        _var_var_19 = _var_var_18.strip()
        if not _var_var_19:
            return 'hint: re-read the file and regenerate the diff.'
        _var_var_14 = file_content.split('\n')
        _var_var_20 = _var_var_16 + 1
        _var_var_21 = None
        _var_var_22 = None
        for _var_var_23, _var_var_24 in enumerate(_var_var_14):
            if _var_var_24 == _var_var_18:
                if _var_var_21 is None:
                    _var_var_21 = _var_var_23
            if _var_var_24.strip() == _var_var_19:
                if _var_var_22 is None:
                    _var_var_22 = _var_var_23
        if _var_var_21 is not None:
            return _var_var_21
        _var_var_25 = _var_var_22
        if _var_var_25 is not None:
            if _var_var_25 < _var_var_16:
                return f"hint: context found at line {_var_var_25 + 1}, but cursor is at line {_var_var_20} (forward-only). Hunks must be ordered top-to-bottom by file position. Re-read the file and reorder your diff hunks."
        if _var_var_25 is not None:
            if _var_var_21 is None:
                _var_var_26 = max(0, _var_var_25 - 1)
                _var_var_27 = min(len(_var_var_14), _var_var_25 + 2)
                for _var_var_28 in range(_var_var_26, _var_var_27):
                    return f"hint: nearest match at line {_var_var_25 + 1}, check whitespace/indentation.\nactual file content:\n{_var_var_28}"
            if _var_var_25 is None:
                return 'hint: context not found in file. Re-read the file before retrying.'
            return 'hint: re-read the file and regenerate the diff.'

    def _handle_delete_file(self, file_path):
        if os.path.exists(file_path):
            os.remove(file_path)
            return (True, f"Deleted file: {file_path}")
        return (True, f"File already deleted: {file_path}")

    def _parse_diff_ranges(self, diff):
        _var_var_30 = []
        _var_var_31 = re.compile('@@ -\\d+(?:,\\d+)? \\+(\\d+)(?:,(\\d+))? @@', re.MULTILINE)
        for _var_var_15 in _var_var_31.finditer(diff):
            _var_var_32 = int(_var_var_15.group(1))
            if _var_var_15.group(2):
                return int(_var_var_15.group(2))
            _var_var_33 = 1
            if _var_var_33 > 0:
                _var_var_34 = _var_var_32 + _var_var_33 - 1
                _var_var_30.append((_var_var_32, _var_var_34))
            _var_var_30.append((_var_var_32, _var_var_32))
        return _var_var_30

    def _record_diff_regions(self, tool_context, file_path, diff, original_content, new_content):
        try:
            _var_var_35 = tool_context._invocation_context.session.id
            if not _var_var_35:
                pass
            else:
                pass
            _var_var_36 = get_request_group_id()
            if not _var_var_36 or _var_var_36 == 'temp':
                _var_var_36 = _var_var_35
            _var_var_37 = tool_context._invocation_context.session.state or {}
            _var_var_38 = _var_var_37.get('parent_session_id')
            _var_var_39 = EditRegionTracker(_var_var_35, _var_var_36, parent_session_id=_var_var_38)
            _var_var_30 = self._parse_diff_ranges(diff)
            if not _var_var_30:
                _var_var_39.record_write(filename=file_path, content=new_content)
            else:
                pass
            _var_var_40 = new_content.split('\n')
            for _var_var_41, _var_var_34 in _var_var_30:
                _var_var_41 = max(1, min(_var_var_41, len(_var_var_40)))
                _var_var_34 = max(_var_var_41, min(_var_var_34, len(_var_var_40)))
                _var_var_42 = _var_var_40[_var_var_41 - 1:_var_var_34]
                _var_var_43 = '\n'.join(_var_var_42)
                _var_var_39.record_edit(filename=file_path, old_string='', new_string=_var_var_43, new_content=new_content, original_content=original_content, multiple=False)
        except Exception:
            logger.debug(f"Failed to record diff regions: {_var_var_8}")

    def _record_write(self, tool_context, file_path, content):
        try:
            _var_var_35 = tool_context._invocation_context.session.id
            if not _var_var_35:
                pass
            else:
                pass
            _var_var_36 = get_request_group_id()
            if not _var_var_36 or _var_var_36 == 'temp':
                _var_var_36 = _var_var_35
            _var_var_37 = tool_context._invocation_context.session.state or {}
            _var_var_38 = _var_var_37.get('parent_session_id')
            _var_var_39 = EditRegionTracker(_var_var_35, _var_var_36, parent_session_id=_var_var_38)
            _var_var_39.record_write(filename=file_path, content=content)
        except Exception:
            _var_var_8 = None
            logger.debug(f"Failed to record write: {_var_var_8}")

NativeApplyPatchTool = ApplyPatchTool