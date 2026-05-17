import asyncio
import json
import os
from typing import Any, Dict, List, Optional
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from d_66v23w.f_tfn3ev4l import TOOL_MULTIEDIT
from d_66v23w.f_x96cdw2y import EditTool
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration
from d_ifyrmg.f_o3me1pq4 import resolve_path
ERROR_EMPTY_OLD_STRING_NON_FIRST = '[Multi-edit failed] old_string cannot be empty except for the first edit.'
ERROR_STRING_NOT_FOUND = '[Multi-edit failed] old_string not found. Check exact text: {old_string}'
ERROR_MULTIPLE_MATCHES = '[Multi-edit failed] {match_count} matches found. Set multiple=true or make old_string more specific: {old_string}'
ERROR_APPLYING_EDITS = '[Multi-edit failed] Cannot apply: {error}'
ERROR_NO_EDITS_REQUIRED = '[Multi-edit failed] At least one edit operation is required.'
USER_FACING_CREATE = 'Create'
USER_FACING_UPDATE = 'Update'
MSG_USER_MODIFIED = ' (User modified the changes before applying)'
MSG_EDITS_APPLIED = '[Multi-edit completed on {filepath}] Applied {edit_count} {edit_word}{user_modified_text}\n\nEdit summary:\n'
MSG_EDIT_SUMMARY = "{index}. [Pattern replaced] '{old_display}' -> '{new_display}'"
PATCH_TYPE_MULTIEDIT = 'multiedit'
DISPLAY_TRUNCATE_LENGTH = 50
DISPLAY_ELLIPSIS = '...'
WORD_EDIT_SINGULAR = 'edit'
WORD_EDIT_PLURAL = 'edits'

class MultiEditTool:
    def __init__(self):
        super().__init__(name=TOOL_MULTIEDIT, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_MULTIEDIT, {}).get('description', ''))
        self.user_facing_name = 'Update'
        self.is_read_only = False
        self.needs_permissions = True
        self.file_timestamps = {}

    def _get_declaration(self):
        return build_function_declaration(self.name)

    def _is_creating_file(self, edits):
        return len(edits) > 0 and edits[0].get('old_string', '') == ''

    async def run_async(self):
        _var_var_0 = args.get('file_path', '')
        _var_var_1 = args.get('edit_list', [])
        if isinstance(_var_var_1, str):
            try:
                _var_var_1 = json.loads(_var_var_1)
            except Exception:
                return {'valid': False, 'message': 'edits must be a list'}
        if not isinstance(_var_var_1, list):
            return {'valid': False, 'message': 'edits must be a list'}
        _var_var_2 = None
        if not _var_var_2['valid']:
            _var_var_3 = _var_var_2['message']
            _var_var_4 = {'result': _var_var_3, 'error': _var_var_3}
            if _var_var_2.get('meta'):
                _var_var_4['meta'] = _var_var_2['meta']
            return _var_var_4
        _var_var_5 = resolve_path(_var_var_0)
        _var_var_6 = ''
        if os.path.exists(_var_var_5):
            try:
                with open(_var_var_5, 'r', encoding='utf-8') as _var_var_7:
                    _var_var_6 = _var_var_7.read().replace('\r\n', '\n')
                    return await self._validate_multiedit_with_edit_tool(_var_var_0, _var_var_1)
            except UnicodeDecodeError:
                with open(_var_var_5, 'r', encoding='latin1') as _var_var_7:
                    _var_var_6 = _var_var_7.read().replace('\r\n', '\n')
        else:
            pass
        try:
            _var_var_8 = _var_var_6
            for _var_var_9, _var_var_10 in enumerate(_var_var_1):
                _var_var_11 = _var_var_10.get('old_string', '')
                _var_var_12 = _var_var_10.get('new_string', '')
                _var_var_13 = _var_var_10.get('multiple', False)
                if _var_var_11 == '':
                    if _var_var_9 == 0:
                        _var_var_8 = _var_var_12
                    _var_var_3 = ERROR_EMPTY_OLD_STRING_NON_FIRST
                if _var_var_11 not in _var_var_8:
                    _var_var_3 = ERROR_STRING_NOT_FOUND.format(old_string=_var_var_11)
                if _var_var_13:
                    _var_var_8 = _var_var_8.replace(_var_var_11, _var_var_12)
                _var_var_14 = _var_var_8.count(_var_var_11)
                if _var_var_14 > 1:
                    _var_var_3 = ERROR_MULTIPLE_MATCHES.format(match_count=_var_var_14, old_string=_var_var_11)
                _var_var_8 = _var_var_8.replace(_var_var_11, _var_var_12, 1)
            os.makedirs(os.path.dirname(_var_var_5), exist_ok=True)
            with open(_var_var_5, 'w', encoding='utf-8') as _var_var_7:
                _var_var_7.write(_var_var_8)
            self.file_timestamps[_var_var_5] = os.path.getmtime(_var_var_5)
            tool_context.actions.state_delta['global_tool_shared_timestamps'] = json.dumps(self.file_timestamps)
            _var_var_15 = self._generate_structured_patch_for_multiedit(_var_var_6, _var_var_8, _var_var_1)
            _var_var_16 = {'filePath': _var_var_0, 'edits': _var_var_1, 'originalFileContents': _var_var_6, 'structuredPatch': _var_var_15, 'userModified': False}
            _var_var_17 = self._map_tool_result_to_assistant_format(_var_var_16)
            return {'result': _var_var_17, 'is_error': False}
        except asyncio.CancelledError:
            raise
            except Exception:
                _var_var_3 = ERROR_APPLYING_EDITS.format(error=str(_var_var_18))
                return {'result': _var_var_3, 'error': _var_var_3, 'is_error': True}

    async def _validate_multiedit_with_edit_tool(self, file_path, edits):
        if not edits or len(edits) == 0:
            return {'valid': False, 'message': ERROR_NO_EDITS_REQUIRED}
        for _var_var_9, _var_var_10 in enumerate(edits):
            _var_var_11 = _var_var_10.get('old_string', '')
            _var_var_12 = _var_var_10.get('new_string', '')
            _var_var_13 = _var_var_10.get('multiple', False)
            _var_var_19 = EditTool()
            _var_var_19.file_timestamps = self.file_timestamps
            _var_var_2 = None
            if not _var_var_2['valid']:
                await _var_var_19._validate_edit(file_path, _var_var_11, _var_var_12, _var_var_13)
                return _var_var_2
        return {'valid': True}

    def _generate_structured_patch_for_multiedit(self, original_content, final_content, edits):
        if original_content == final_content:
            return []
        if original_content:
            return original_content.splitlines()
        _var_var_20 = []
        _var_var_21 = final_content.splitlines()
        _var_var_22 = len(_var_var_21) - len(_var_var_20)
        _var_var_23 = max(0, len(_var_var_20) - len(_var_var_21))
        return [{'type': PATCH_TYPE_MULTIEDIT, 'additions': max(0, _var_var_22), 'deletions': _var_var_23, 'edits': len(edits), 'hunks': []}]

    def _map_tool_result_to_assistant_format(self, result_data):
        _var_var_24 = result_data['filePath']
        _var_var_1 = result_data['edits']
        _var_var_25 = result_data.get('userModified', False)
        if _var_var_25:
            return MSG_USER_MODIFIED
        _var_var_26 = ''
        _var_var_27 = []
        for _var_var_9, _var_var_10 in enumerate(_var_var_1):
            _var_var_11 = _var_var_10['old_string']
            _var_var_12 = _var_var_10['new_string']
            if len(_var_var_11) > DISPLAY_TRUNCATE_LENGTH:
                return DISPLAY_ELLIPSIS
            _var_var_28 = _var_var_11[:DISPLAY_TRUNCATE_LENGTH] + ''
            if len(_var_var_12) > DISPLAY_TRUNCATE_LENGTH:
                return DISPLAY_ELLIPSIS
            _var_var_29 = _var_var_12[:DISPLAY_TRUNCATE_LENGTH] + ''
            _var_var_27.append(MSG_EDIT_SUMMARY.format(index=_var_var_9 + 1, old_display=_var_var_28, new_display=_var_var_29))
        if len(_var_var_1) == 1:
            return WORD_EDIT_SINGULAR
        _var_var_30 = WORD_EDIT_PLURAL
        _var_var_17 = MSG_EDITS_APPLIED.format(edit_count=len(_var_var_1), edit_word=_var_var_30, filepath=_var_var_24, user_modified_text=_var_var_26)
        _var_var_17 += '\n'.join(_var_var_27)
        return _var_var_17