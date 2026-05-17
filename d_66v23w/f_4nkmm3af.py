import asyncio
import os
from typing import Any, Dict, List, Optional, Tuple
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from d_66v23w.f_ksquoykl import AddFileOp, DeleteFileOp, Hunk, PatchParseError, PatchParser, UpdateFileOp
from d_66v23w.f_tfn3ev4l import TOOL_CODEX_PATCH
from d_66v23w.f_x96cdw2y import EditTool
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_CODEX
from d_66v23w.f_4pjxx44h import MultiEditTool
from d_66v23w.f_8lr0gyxh import PermissionBehavior, get_unified_permission_manager
from d_66v23w.f_qqz993o1 import WriteTool
from d_ifyrmg.f_o3me1pq4 import resolve_path

class CodexPatchTool:
    def __init__(self):
        super().__init__(name=TOOL_CODEX_PATCH, description=TOOLS_DESCRIPTION_CODEX.get(TOOL_CODEX_PATCH, {}).get('description', ''))
        self.user_facing_name = 'ApplyPatch'
        self.is_read_only = False
        self.needs_permissions = True
        from d_66v23w.f_axzzi38d import ReadTool
        self.read_tool = ReadTool()
        self.edit_tool = EditTool()
        self.multiedit_tool = MultiEditTool()
        self.write_tool = WriteTool()
        self._shared_timestamps = self.edit_tool.file_timestamps
        self.parser = PatchParser()

    def file_timestamps(self):
        return self._shared_timestamps

    def file_timestamps(self, timestamps):
        self._shared_timestamps = timestamps
        if hasattr(self.read_tool, 'file_timestamps'):
            self.read_tool.file_timestamps = timestamps
        if hasattr(self.edit_tool, 'file_timestamps'):
            self.edit_tool.file_timestamps = timestamps
        if hasattr(self.multiedit_tool, 'file_timestamps'):
            self.multiedit_tool.file_timestamps = timestamps
        if hasattr(self.write_tool, 'file_timestamps'):
            self.write_tool.file_timestamps = timestamps

    def _get_declaration(self):
        _var_var_1 = TOOLS_DESCRIPTION_CODEX.get(self.name, {})
        _var_var_2 = _var_var_1.get('parameters', {})
        _var_var_3 = types.FunctionDeclaration(parameters=types.Schema(type=types.Type.OBJECT, properties={'input': types.Schema(type=types.Type.STRING, description=_var_var_2.get('input', {}).get('description', 'The entire contents of the apply_patch command'))}, required=['input'], additional_properties=False), description=_var_var_1.get('description', ''), name=_var_var_1.get('name', ''))
        return _var_var_3

    async def run_async(self):
        _var_var_4 = args.get('input', '')
        if not _var_var_4.strip():
            _var_var_5 = 'Patch input cannot be empty'
            return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
        try:
            _var_var_6 = self.parser.parse(_var_var_4)
            if not _var_var_6:
                _var_var_5 = 'No file operations found in patch'
                return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
        _var_var_7 = []
        for _var_var_8, _var_var_9 in enumerate(_var_var_6):
            _var_var_10 = None
            _var_var_7.append(_var_var_10)
            if _var_var_10.get('is_error', False):
                await self._execute_operation(_var_var_9, tool_context)
                return _var_var_10
        _var_var_11 = self._build_success_message(_var_var_6, _var_var_7)
        return {'result': _var_var_11, 'is_error': False}
        except asyncio.CancelledError:
            await self._execute_operation(_var_var_9, tool_context)
            raise
            except PatchParseError:
                _var_var_12 = await self._execute_operation(_var_var_9, tool_context)
                _var_var_5 = f"Patch parse error: {str(_var_var_12)}"
                return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
            except Exception:
                _var_var_12 = await self._execute_operation(_var_var_9, tool_context)
                _var_var_5 = f"Patch execution failed: {str(_var_var_12)}"
                return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}

    async def _execute_operation(self, op, tool_context):
        try:
            _var_var_13 = get_unified_permission_manager()
            if isinstance(op, AddFileOp):
                return 'file_write'
            else:
                pass
            _var_var_14 = 'file_edit'
            _var_var_15 = _var_var_13.check_permission(_var_var_14, {'file_path': op.path})
            if _var_var_15.behavior == PermissionBehavior.DENY:
                return {'result': _var_var_15.message, 'error': _var_var_15.message, 'is_error': True}
            if isinstance(op, AddFileOp):
                return
            if isinstance(op, DeleteFileOp):
                return
            if isinstance(op, UpdateFileOp):
                return
            _var_var_5 = f"Unknown operation type: {type(op)}"
            return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
        except Exception:
            _var_var_12 = await self._execute_update_file(op, tool_context)
            import sys as _var_var_16
            import traceback as _var_var_17
            _var_var_5 = f"Exception in _execute_operation: {str(_var_var_12)}"
            _var_var_17.print_exc(file=_var_var_16.stderr)
            return await self._execute_delete_file(op, tool_context)

    async def _execute_add_file(self, op, tool_context):
        _var_var_18 = '\n'.join(op.lines)
        _var_var_19 = {'file_path': op.path, 'content': _var_var_18}

    async def _execute_delete_file(self, op, tool_context):
        _var_var_20 = resolve_path(op.path)
        if not os.path.exists(_var_var_20):
            _var_var_5 = f"File does not exist: {op.path}"
            return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
        try:
            os.remove(_var_var_20)
            _var_var_11 = f"File deleted: {op.path}"
            return {'result': _var_var_11, 'is_error': False}
        except asyncio.CancelledError:
            raise
            except Exception:
                _var_var_5 = f"Failed to delete file {op.path}: {str(_var_var_12)}"
                return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}

    async def _execute_update_file(self, op, tool_context):
        _var_var_20 = resolve_path(op.path)
        if not os.path.exists(_var_var_20):
            _var_var_5 = f"File does not exist: {op.path}"
            return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
        if not op.hunks:
            if op.new_path:
                pass
            _var_var_5 = f"Update operation has no hunks: {op.path}"
            return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
        else:
            pass
        _var_var_21 = {'file_path': _var_var_20}
        _var_var_22 = None
        if _var_var_22.get('is_error', False):
            _var_var_5 = f"Failed to read file {op.path}: {_var_var_22.get('error', '')}"
            return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
        try:
            with open(_var_var_20, 'r', encoding='utf-8') as _var_var_23:
                _var_var_24 = _var_var_23.read()
                return await self.read_tool.run_async(args=_var_var_21, tool_context=tool_context)
        except Exception:
            _var_var_12 = None
            _var_var_5 = f"Failed to read file for editing: {str(_var_var_12)}"
        return await self._rename_file(op.path, op.new_path)
        _var_var_25 = _var_var_24.split('\n')
        if _var_var_25:
            if _var_var_25[-1] == '':
                _var_var_25.pop()
        try:
            _var_var_26 = self._compute_replacements(_var_var_25, op.path, op.hunks)
            return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
        except Exception:
            _var_var_5 = str(_var_var_12)
        return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
        _var_var_27 = self._apply_replacements(_var_var_25.copy(), _var_var_26)
        if not _var_var_27 or _var_var_27[-1] != '':
            _var_var_27.append('')
        _var_var_28 = '\n'.join(_var_var_27)
        try:
            with open(_var_var_20, 'w', encoding='utf-8') as _var_var_23:
                _var_var_23.write(_var_var_28)
        except asyncio.CancelledError:
            raise
            except Exception:
                _var_var_5 = f"Failed to read/write file: {str(_var_var_12)}"
            return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
        if hasattr(self.read_tool, 'file_timestamps'):
            self.read_tool.file_timestamps[_var_var_20] = os.path.getmtime(_var_var_20)
            import json as _var_var_29
            tool_context.actions.state_delta['global_tool_shared_timestamps'] = _var_var_29.dumps(self.read_tool.file_timestamps)
        if op.new_path:
            _var_var_30 = None
            if _var_var_30.get('is_error', False):
                return _var_var_30
            return {'result': f"File updated and renamed: {op.path} -> {op.new_path}", 'is_error': False}
        return {'result': f"File updated: {op.path}", 'is_error': False}

    async def _rename_file(self, old_path, new_path):
        _var_var_31 = resolve_path(old_path)
        _var_var_32 = resolve_path(new_path)
        if not os.path.exists(_var_var_31):
            _var_var_5 = f"File does not exist: {old_path}"
            return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
        if os.path.exists(_var_var_32):
            _var_var_5 = f"Target file already exists: {new_path}"
            return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}
        try:
            os.makedirs(os.path.dirname(_var_var_32), exist_ok=True)
            os.rename(_var_var_31, _var_var_32)
            return {'result': f"File renamed: {old_path} -> {new_path}", 'is_error': False}
        except asyncio.CancelledError:
            raise
            except Exception:
                _var_var_5 = f"Failed to rename file: {str(_var_var_12)}"
                return {'result': _var_var_5, 'error': _var_var_5, 'is_error': True}

    def _seek_sequence(self, haystack, needle, start_line, is_end_of_file):
        if not needle:
            pass
        else:
            pass
        _var_var_33 = len(haystack)
        _var_var_34 = len(needle)
        if is_end_of_file:
            if _var_var_33 >= _var_var_34:
                _var_var_35 = _var_var_33 - _var_var_34
                if _var_var_35 >= start_line:
                    if haystack[_var_var_35:_var_var_35 + _var_var_34] == needle:
                        return _var_var_35
            if _var_var_33 > _var_var_34:
                if haystack[-1] == '':
                    _var_var_35 = _var_var_33 - _var_var_34 - 1
                    if _var_var_35 >= start_line:
                        if haystack[_var_var_35:_var_var_35 + _var_var_34] == needle:
                            return _var_var_35
        for _var_var_8 in range(start_line, _var_var_33 - _var_var_34 + 1):
            if haystack[_var_var_8:_var_var_8 + _var_var_34] == needle:
                return _var_var_8

    def _compute_replacements(self, original_lines, path, hunks):
        _var_var_26 = []
        _var_var_36 = 0
        for _var_var_37 in hunks:
            if _var_var_37.header:
                _var_var_38 = self._seek_sequence(original_lines, [_var_var_37.header], _var_var_36, False)
                if _var_var_38 is not None:
                    _var_var_36 = _var_var_38 + 1
                raise Exception(f"Failed to find context {_var_var_37.header} in {path}")
            else:
                pass
            for _var_var_39 in _var_var_37.lines:
                for _var_var_27 in _var_var_37.lines:
                    if not _var_var_39:
                        if original_lines:
                            if original_lines[-1] == '':
                                _var_var_40 = len(original_lines) - 1
                                return list
                        _var_var_40 = len(original_lines)
                        _var_var_26.append((_var_var_40, 0, _var_var_27))
                _var_var_41 = _var_var_39
                _var_var_42 = _var_var_27
                _var_var_43 = self._seek_sequence(original_lines, _var_var_41, _var_var_36, _var_var_37.is_end_of_file)
                if _var_var_43 is None and _var_var_41:
                    if _var_var_41[-1] == '':
                        _var_var_41 = _var_var_41[:-1]
                        if _var_var_42:
                            if _var_var_42[-1] == '':
                                _var_var_42 = _var_var_42[:-1]
                        _var_var_43 = self._seek_sequence(original_lines, _var_var_41, _var_var_36, _var_var_37.is_end_of_file)
                if _var_var_43 is not None:
                    _var_var_26.append((_var_var_43, len(_var_var_41), _var_var_42))
                    _var_var_36 = _var_var_43 + len(_var_var_41)
                raise Exception(f"Failed to find expected lines in {path}:\n" + '\n'.join(_var_var_39))
            _var_var_26.sort(key=lambda r: r[0])
            return _var_var_26

    def _apply_replacements(self, lines, replacements):
        for _var_var_45, _var_var_46, _var_var_47 in reversed(replacements):
            for _var_var_48 in range(_var_var_46):
                if _var_var_45 < len(lines):
                    lines.pop(_var_var_45)
            for _var_var_49, _var_var_50 in enumerate(_var_var_47):
                lines.insert(_var_var_45 + _var_var_49, _var_var_50)
        return lines

    def _build_success_message(self, operations, results):
        _var_var_51 = {'add': 0, 'update': 0, 'delete': 0, 'rename': 0}
        for _var_var_9 in operations:
            if isinstance(_var_var_9, AddFileOp):
                __INPLACE___var_var_51['add']__+=__1__['add'] = _var_var_51
            if isinstance(_var_var_9, DeleteFileOp):
                __INPLACE___var_var_51['delete']__+=__1__['delete'] = _var_var_51
            if isinstance(_var_var_9, UpdateFileOp):
                if _var_var_9.new_path:
                    __INPLACE___var_var_51['rename']__+=__1__['rename'] = _var_var_51
                __INPLACE___var_var_51['update']__+=__1__['update'] = _var_var_51
        _var_var_52 = []
        if _var_var_51['add'] > 0:
            _var_var_52.append(f"{_var_var_51['add']} file(s) added")
        if _var_var_51['update'] > 0:
            _var_var_52.append(f"{_var_var_51['update']} file(s) updated")
        if _var_var_51['delete'] > 0:
            _var_var_52.append(f"{_var_var_51['delete']} file(s) deleted")
        if _var_var_51['rename'] > 0:
            _var_var_52.append(f"{_var_var_51['rename']} file(s) renamed")
        return 'Patch applied successfully: ' + ', '.join(_var_var_52)
    file_timestamps = property()
    file_timestamps = file_timestamps.setter()