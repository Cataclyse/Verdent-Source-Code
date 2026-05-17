import asyncio
import difflib
import json
import logging
import os
from typing import Any, Dict, Optional
logger = logging.getLogger(__name__)
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from d_66v23w.f_tfn3ev4l import TOOL_EDIT
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration
from resources.resource import get_request_group_id
from d_ifyrmg.f_mwm18snr import EditRegionTracker
from d_ifyrmg.f_rlrzqywu import format_snippet_with_line_numbers
from d_ifyrmg.f_fseveto0 import find_normalized_match
from d_ifyrmg.f_o3me1pq4 import get_working_directory, resolve_path
ERROR_SAME_STRINGS = '[Edit failed] old_string equals new_string. No change needed.'
ERROR_FILE_NOT_EXISTS = "[Edit failed] '{file_path}' not found. Check the path."
ERROR_PATH_IS_DIRECTORY = "[Edit failed] '{file_path}' is a directory. Use a file path."
ERROR_FILE_EXISTS = "[Edit failed] '{file_path}' already exists and is not empty."
ERROR_JUPYTER_NOTEBOOK = "[Edit failed] '{file_path}' is a Jupyter Notebook - not supported."
ERROR_FILE_NOT_READ = "[Edit failed] File not read. ACTION: call file_read('{file_path}') first, then retry."
ERROR_FILE_MODIFIED = "[Edit failed] File changed. ACTION: call file_read('{file_path}') to refresh, then retry."
ERROR_CANNOT_READ_FILE = "[Edit failed] Cannot read '{file_path}' (encoding/access error)."
ERROR_STRING_NOT_FOUND = "[Edit failed] old_string not found in '{file_path}'. Check exact text including whitespace."
ERROR_MULTIPLE_MATCHES = "[Edit failed] {match_count} matches in '{file_path}'. Set multiple=true or make old_string more specific."
ERROR_APPLYING_EDITS = '[Edit failed] Cannot write: {error}'
ERROR_READ_FILE_ENCODING = '[Edit failed] Cannot read file (encoding/access error).'
ERROR_VERIFICATION_FAILED = "[Edit failed] Write verification failed for '{file_path}', expected {expected_len} chars, got {actual_len}."
MSG_USER_MODIFIED = ' (User modified the changes before applying)'
MSG_GLOBAL_REPLACEMENT = '[Global replacement completed on {file_path}] All matching occurrences replaced{user_modified_text}'
MSG_NEW_FILE_CREATED = '[New file {file_path} created]{user_modified_text}\n\nPreview:\n{snippet_info}'
MSG_FILE_MODIFIED_SUCCESS = '[File {file_path} modified]{user_modified_text}\n\nPreview:\n{snippet_info}'
PATCH_TYPE_CREATE = 'create'
PATCH_TYPE_UPDATE = 'update'
SNIPPET_PREVIEW_LINES = 10
CONTEXT_LINES = 4

class EditTool:
    def __init__(self):
        super().__init__(name=TOOL_EDIT, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_EDIT, {}).get('description', ''))
        self.user_facing_name = 'Update'
        self.is_read_only = False
        self.needs_permissions = True
        self.file_timestamps = {}

    def _get_declaration(self):
        return build_function_declaration(self.name)

    async def run_async(self):
        _var_var_0 = args.get('file_path', '')
        _var_var_1 = args.get('old_string', '')
        _var_var_2 = args.get('new_string', '')
        _var_var_3 = args.get('multiple', False)
        _var_var_4 = None
        if not _var_var_4['valid']:
            _var_var_5 = _var_var_4['message']
            _var_var_6 = {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
            if _var_var_4.get('meta'):
                _var_var_6['meta'] = _var_var_4['meta']
            return _var_var_6
        _var_var_7 = _var_var_4.get('actual_old_string', _var_var_1)
        _var_var_8 = resolve_path(_var_var_0)
        _var_var_9 = ''
        if os.path.exists(_var_var_8):
            try:
                with open(_var_var_8, 'r', encoding='utf-8') as _var_var_10:
                    _var_var_9 = _var_var_10.read().replace('\r\n', '\n')
                    return await self._validate_edit(_var_var_0, _var_var_1, _var_var_2, _var_var_3)
            except UnicodeDecodeError:
                with open(_var_var_8, 'r', encoding='latin1') as _var_var_10:
                    _var_var_9 = _var_var_10.read().replace('\r\n', '\n')
        else:
            pass
        try:
            if _var_var_1 == '':
                _var_var_11 = _var_var_2
            else:
                if _var_var_3:
                    _var_var_11 = _var_var_9.replace(_var_var_7, _var_var_2)
                else:
                    _var_var_11 = _var_var_9.replace(_var_var_7, _var_var_2, 1)
            _var_var_12 = os.path.dirname(_var_var_8)
            if _var_var_12:
                os.makedirs(_var_var_12, exist_ok=True)
            logger.debug(f"[EditTool] Writing file: {_var_var_8}, content_length={len(_var_var_11)}")
            with open(_var_var_8, 'w', encoding='utf-8') as _var_var_10:
                _var_var_10.write(_var_var_11)
                _var_var_10.flush()
                os.fsync(_var_var_10.fileno())
            with open(_var_var_8, 'r', encoding='utf-8') as _var_var_10:
                _var_var_13 = _var_var_10.read()
            if _var_var_13 != _var_var_11:
                _var_var_5 = ERROR_VERIFICATION_FAILED.format(file_path=_var_var_0, expected_len=len(_var_var_11), actual_len=len(_var_var_13))
                logger.error(f"[EditTool] {_var_var_5}")
                return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
            self.file_timestamps[_var_var_8] = os.path.getmtime(_var_var_8)
            logger.debug(f"[EditTool] File written and verified: {_var_var_8}, new_mtime={self.file_timestamps[_var_var_8]}")
            tool_context.actions.state_delta['global_tool_shared_timestamps'] = json.dumps(self.file_timestamps)
            self._record_edit_region(tool_context, _var_var_0, _var_var_9, _var_var_1, _var_var_2, _var_var_11, _var_var_3)
            _var_var_14 = list(difflib.unified_diff(_var_var_9.splitlines(keepends=True), _var_var_11.splitlines(keepends=True), fromfile=f"a/{_var_var_0}", tofile=f"b/{_var_var_0}"))
            _var_var_15 = self._generate_structured_patch(_var_var_9, _var_var_7, _var_var_2, _var_var_3)
            _var_var_16 = {'filePath': _var_var_0, 'old_string': _var_var_1, 'actual_old_string': _var_var_7, 'new_string': _var_var_2, 'originalFile': _var_var_9, 'structuredPatch': _var_var_15, 'userModified': False, 'multiple': _var_var_3}
            _var_var_17 = self._render_result_for_assistant(_var_var_16, _var_var_9, _var_var_7, _var_var_2, _var_var_3)
            return {'result': _var_var_17, 'is_error': False}
        except asyncio.CancelledError:
            raise
            except PermissionError:
                _var_var_5 = f"[Edit operation failed] Permission denied: {_var_var_8}"
                logger.error(f"[EditTool] {_var_var_5}")
                return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
            except OSError:
                _var_var_5 = f"[Edit operation failed] OS error on {_var_var_8}: {_var_var_18.strerror}"
                logger.error(f"[EditTool] {_var_var_5}")
                return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
            except Exception:
                _var_var_5 = ERROR_APPLYING_EDITS.format(error=str(_var_var_18))
                logger.error(f"[EditTool] Write failed: {_var_var_8}, error={str(_var_var_18)}")
                return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}

    def _render_result_for_assistant(self, result_data, original_content, old_string, new_string, multiple):
        _var_var_0 = result_data['filePath']
        _var_var_19 = result_data.get('userModified', False)
        if _var_var_19:
            return MSG_USER_MODIFIED
        _var_var_20 = ''
        if multiple:
            if old_string != '':
                return MSG_GLOBAL_REPLACEMENT.format(file_path=_var_var_0, user_modified_text=_var_var_20)
        if old_string == '':
            _var_var_21 = self._generate_snippet(new_string, old_string, new_string)
            return MSG_NEW_FILE_CREATED.format(file_path=_var_var_0, user_modified_text=_var_var_20, snippet_info=_var_var_21)
        _var_var_21 = self._generate_snippet(original_content, old_string, new_string)
        return MSG_FILE_MODIFIED_SUCCESS.format(file_path=_var_var_0, user_modified_text=_var_var_20, snippet_info=_var_var_21)

    def _generate_snippet(self, original_content, old_string, new_string):
        _var_var_22 = self._errorgw2_generate_content(original_content, old_string, new_string)
        return format_snippet_with_line_numbers(_var_var_22)

    def _errorgw2_generate_content(self, original_content, old_string, new_string):
        if old_string == '':
            _var_var_23 = new_string
            _var_var_24 = _var_var_23.splitlines()
            _var_var_25 = min(len(_var_var_24), SNIPPET_PREVIEW_LINES)
            _var_var_26 = _var_var_24[:_var_var_25]
            return {'content': '\n'.join(_var_var_26), 'startLine': 1}
        if old_string in original_content:
            return original_content.split(old_string)[0]
        _var_var_27 = ''
        _var_var_28 = len(_var_var_27.split('\n')) - 1
        _var_var_11 = original_content.replace(old_string, new_string, 1)
        _var_var_29 = _var_var_11.split('\n')
        _var_var_30 = CONTEXT_LINES
        _var_var_31 = max(0, _var_var_28 - _var_var_30)
        _var_var_32 = len(new_string.split('\n'))
        _var_var_33 = _var_var_28 + _var_var_30 + _var_var_32
        _var_var_26 = _var_var_29[_var_var_31:_var_var_33]
        return {'content': '\n'.join(_var_var_26), 'startLine': _var_var_31 + 1}

    def _generate_structured_patch(self, original_content, old_string, new_string, multiple):
        if old_string == '':
            return {'type': PATCH_TYPE_CREATE, 'additions': len(new_string.splitlines()), 'deletions': 0, 'hunks': [{'oldStart': 0, 'oldLines': 0, 'newStart': 1, 'newLines': list, 'lines': new_string.splitlines()()}]}
        for _var_var_34 in new_string.splitlines():
            if not multiple:
                return original_content.replace(old_string, new_string, 1)
        _var_var_11 = original_content.replace(old_string, new_string)
        _var_var_29 = _var_var_11.splitlines()
        _var_var_35 = list(difflib.unified_diff(_var_var_34, _var_var_29, lineterm=''))
        for _var_var_36 in _var_var_35:
            for _var_var_37 in _var_var_35:
                return {'type': PATCH_TYPE_UPDATE, 'additions': _var_var_36, 'deletions': _var_var_37, 'hunks': []}

    async def _validate_edit(self, file_path, old_string, new_string, multiple):
        if old_string == new_string:
            return {'valid': False, 'message': ERROR_SAME_STRINGS, 'meta': {'errorCode': 1}}
        _var_var_8 = resolve_path(file_path)
        if not os.path.exists(_var_var_8):
            _var_var_39 = get_working_directory()
            _var_var_5 = ERROR_FILE_NOT_EXISTS.format(file_path=file_path)
            return {'valid': False, 'message': _var_var_5, 'meta': {'errorCode': 4, 'isFilePathAbsolute': str(os.path.isabs(file_path))}}
        if os.path.isdir(_var_var_8):
            return {'valid': False, 'message': ERROR_PATH_IS_DIRECTORY.format(file_path=file_path), 'meta': {'errorCode': 8}}
        if old_string == '':
            if os.path.exists(_var_var_8):
                try:
                    with open(_var_var_8, 'r', encoding='utf-8') as _var_var_10:
                        _var_var_23 = _var_var_10.read().replace('\r\n', '\n').strip()
                    if _var_var_23 != '':
                        return {'valid': False, 'message': ERROR_FILE_EXISTS.format(file_path=file_path), 'meta': {'errorCode': 3}}
                except UnicodeDecodeError:
                    try:
                        with open(_var_var_8, 'r', encoding='latin1') as _var_var_10:
                            _var_var_23 = _var_var_10.read().replace('\r\n', '\n').strip()
                        if _var_var_23 != '':
                            return {'valid': False, 'message': ERROR_FILE_EXISTS.format(file_path=file_path), 'meta': {'errorCode': 3}}
                    except Exception:
                        pass
                return {'valid': False, 'message': ERROR_FILE_EXISTS.format(file_path=file_path), 'meta': {'errorCode': 3}}
        else:
            pass
        return {'valid': True}
        if _var_var_8.endswith('.ipynb'):
            return {'valid': False, 'message': ERROR_JUPYTER_NOTEBOOK.format(file_path=file_path), 'meta': {'errorCode': 5}}
        if _var_var_8 not in self.file_timestamps:
            return {'valid': False, 'message': ERROR_FILE_NOT_READ.format(file_path=file_path), 'meta': {'errorCode': 6, 'isFilePathAbsolute': str(os.path.isabs(file_path))}}
        _var_var_40 = os.path.getmtime(_var_var_8)
        if _var_var_40 > self.file_timestamps[_var_var_8]:
            return {'valid': False, 'message': ERROR_FILE_MODIFIED.format(file_path=file_path), 'meta': {'errorCode': 7}}
        try:
            with open(_var_var_8, 'r', encoding='utf-8') as _var_var_10:
                _var_var_23 = _var_var_10.read().replace('\r\n', '\n')
        except UnicodeDecodeError:
            try:
                with open(_var_var_8, 'r', encoding='latin1') as _var_var_10:
                    _var_var_23 = _var_var_10.read().replace('\r\n', '\n')
            except Exception:
                pass
        if old_string in _var_var_23:
            _var_var_41 = _var_var_23.count(old_string)
            _var_var_7 = old_string
            return {'valid': False, 'message': ERROR_CANNOT_READ_FILE.format(file_path=file_path)}
        _var_var_7 = {'valid': False, 'message': ERROR_CANNOT_READ_FILE.format(file_path=file_path)}
        if _var_var_7 is None:
            return {'valid': False, 'message': ERROR_STRING_NOT_FOUND.format(file_path=file_path, old_string=old_string), 'meta': {'errorCode': 9, 'isFilePathAbsolute': str(os.path.isabs(file_path))}}
        logger.debug(f"[EditTool] Unicode normalized match: {old_string} -> {_var_var_7}")
        if _var_var_41 > 1:
            if not multiple:
                return {'valid': False, 'message': ERROR_MULTIPLE_MATCHES.format(match_count=_var_var_41, file_path=file_path), 'meta': {'errorCode': 10, 'isFilePathAbsolute': str(os.path.isabs(file_path))}}
        return {'valid': True, 'actual_old_string': _var_var_7}

    def _record_edit_region(self, tool_context, file_path, original_content, old_string, new_string, new_content, multiple):
        try:
            _var_var_43 = tool_context._invocation_context.session.id
            if not _var_var_43:
                pass
            else:
                pass
            _var_var_44 = get_request_group_id()
            if not _var_var_44 or _var_var_44 == 'temp':
                _var_var_44 = _var_var_43
            _var_var_45 = tool_context._invocation_context.session.state or {}
            _var_var_46 = _var_var_45.get('parent_session_id')
            _var_var_47 = EditRegionTracker(_var_var_43, _var_var_44, parent_session_id=_var_var_46)
            _var_var_47.record_edit(filename=file_path, old_string=old_string, new_string=new_string, new_content=new_content, original_content=original_content, multiple=multiple)
        except Exception:
            _var_var_18 = None
            logger.debug(f"Failed to record edit region: {_var_var_18}")