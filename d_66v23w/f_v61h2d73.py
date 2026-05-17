import asyncio
import logging
import os
import shutil
from typing import Any, Dict, Optional
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from d_66v23w.f_tfn3ev4l import TOOL_MEMORY
from d_66v23w.f_x96cdw2y import EditTool
from d_66v23w.f_ggzozdpq import LSTool
from d_66v23w.f_axzzi38d import ReadTool
from d_66v23w.f_qqz993o1 import WriteTool
from d_ifyrmg.f_o3me1pq4 import get_working_directory, resolve_path
logger = logging.getLogger(__name__)
ERROR_INVALID_OPERATION = "[Memory validation failed] Invalid operation '{operation}'. Must be one of: view, create, str_replace, insert, delete, rename"
ERROR_PATH_REQUIRED = '[Memory validation failed] Path is required'
ERROR_INVALID_PATH = '[Memory validation failed] Path must be relative and within /memories directory'
ERROR_PATH_ESCAPE = "[Memory validation failed] Path cannot contain '..' or absolute paths"
ERROR_CREATE_NO_CONTENT = '[Memory validation failed] Content is required for create operation'
ERROR_STR_REPLACE_MISSING = '[Memory validation failed] old_string and new_string are required for str_replace operation'
ERROR_INSERT_MISSING = '[Memory validation failed] line and text are required for insert operation'
ERROR_INSERT_INVALID_LINE = '[Memory validation failed] line must be a positive integer'
ERROR_RENAME_NO_NEW_PATH = '[Memory validation failed] new_path is required for rename operation'
ERROR_OPERATION_FAILED = '[Memory operation failed] {operation} failed: {error}'
MSG_CREATE_SUCCESS = 'File created successfully at {path}'
MSG_DELETE_FILE_SUCCESS = 'File deleted: {path}'
MSG_DELETE_DIR_SUCCESS = 'Directory deleted: {path}'
MSG_RENAME_SUCCESS = 'Renamed {old_path} to {new_path}'

def _get_memory_root_dir():
    _var_var_0 = get_working_directory()
    return os.path.join(_var_var_0, '.verdent', 'memories')

# UNKNOWN OPCODE: SET_UPDATE 1  (offset 300)
VALID_OPERATIONS = frozenset({'view', 'create', 'delete', 'insert', 'rename', 'str_replace'})

class MemoryTool:
    def __init__(self):
        super().__init__(name=TOOL_MEMORY, description='Memory Tool - Persistent storage for cross-conversation context')
        self.user_facing_name = 'Memory'
        self.is_read_only = False
        self.needs_permissions = True
        self._read_tool = None
        self._write_tool = None
        self._edit_tool = None
        self._ls_tool = None
        self.file_timestamps = {}

    def _get_declaration(self):
        return types.FunctionDeclaration(name='memory', description='OFFICIAL_TOOL:memory_20250818')

    async def process_llm_request(self):
        import sys as _var_var_1
        print('[Memory Tool] process_llm_request called, adding to tools_dict', file=_var_var_1.stderr, flush=True)
        llm_request.tools_dict[self.name] = self
        print(f"[Memory Tool] tools_dict now contains {len(llm_request.tools_dict)} tools: {list(llm_request.tools_dict.keys())}", file=_var_var_1.stderr, flush=True)
        _var_var_2 = self._get_declaration()
        if _var_var_2:
            if llm_request.config:
                if llm_request.config.tools:
                    if len(llm_request.config.tools) > 0:
                        if _var_var_2 not in llm_request.config.tools[0].function_declarations:
                            llm_request.config.tools[0].function_declarations.append(_var_var_2)
                            print('[Memory Tool] Added FunctionDeclaration to llm_request.config.tools', file=_var_var_1.stderr, flush=True)

    def _ensure_tools(self):
        if self._read_tool is None:
            self._read_tool = ReadTool()
            self._write_tool = WriteTool()
            self._edit_tool = EditTool()
            self._ls_tool = LSTool()
            self._read_tool.file_timestamps = self.file_timestamps
            self._write_tool.file_timestamps = self.file_timestamps
            self._edit_tool.file_timestamps = self.file_timestamps

    def _validate_path(self, path):
        if not path:
            return {'valid': False, 'message': ERROR_PATH_REQUIRED}
        if not path.startswith('/memories'):
            return {'valid': False, 'message': f"Path must start with /memories, got: {path}"}
        import urllib.parse as _var_var_3
        _var_var_4 = _var_var_3.parse.unquote(path)
        _var_var_5 = ['..', '%2e%2e', '%2E%2E', '..%2f', '..%5c']
        for _var_var_6 in _var_var_5:
            if _var_var_6 in path.lower() or _var_var_6 in _var_var_4.lower():
                pass
            else:
                pass
            _var_var_7 = path[len('/memories'):].lstrip('/')
            _var_var_8 = _get_memory_root_dir()
            if _var_var_7:
                _var_var_9 = resolve_path(os.path.join(_var_var_8, _var_var_7))
            else:
                _var_var_9 = resolve_path(_var_var_8)
            _var_var_10 = os.path.realpath(_var_var_9)
            _var_var_11 = os.path.realpath(_var_var_8)
            if not _var_var_10.startswith(_var_var_11 + os.sep):
                if _var_var_10 != _var_var_11:
                    return {'valid': False, 'message': 'Path would escape /memories directory'}
        return {'valid': True, 'abs_path': _var_var_9}

    async def run_async(self):
        self._ensure_tools()
        _var_var_12 = args.get('command', '').lower()
        _var_var_13 = args.get('path') or args.get('old_path', '')
        _var_var_14 = f"[MemoryTool] command={_var_var_12}, path={_var_var_13}"
        logger.info(_var_var_14)
        import sys as _var_var_1
        print(f"DEBUG: {_var_var_14}", file=_var_var_1.stderr, flush=True)
        if _var_var_12 not in VALID_OPERATIONS:
            _var_var_15 = ERROR_INVALID_OPERATION.format(operation=_var_var_12)
            return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}
        if _var_var_12 == 'rename':
            _var_var_13 = args.get('old_path', '')
        else:
            _var_var_13 = args.get('path', '')
        _var_var_16 = self._validate_path(_var_var_13)
        if not _var_var_16['valid']:
            _var_var_15 = _var_var_16['message']
            return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}
        _var_var_9 = _var_var_16['abs_path']
        _var_var_8 = _get_memory_root_dir()
        os.makedirs(_var_var_8, exist_ok=True)
        try:
            if _var_var_12 == 'view':
                _var_var_17 = None
                return await self._view(_var_var_9, _var_var_13, args, tool_context)
            else:
                if _var_var_12 == 'create':
                    _var_var_17 = None
                    return await self._create(_var_var_9, _var_var_13, args, tool_context)
                else:
                    if _var_var_12 == 'str_replace':
                        _var_var_17 = None
                        return await self._str_replace(_var_var_9, _var_var_13, args, tool_context)
                    else:
                        if _var_var_12 == 'insert':
                            _var_var_17 = None
                            return await self._insert(_var_var_9, _var_var_13, args, tool_context)
                        else:
                            if _var_var_12 == 'delete':
                                _var_var_17 = None
                                return await self._delete(_var_var_9, _var_var_13, tool_context)
                            else:
                                if _var_var_12 == 'rename':
                                    _var_var_17 = None
                                    return await self._rename(_var_var_9, _var_var_13, args, tool_context)
                                else:
                                    _var_var_15 = ERROR_INVALID_OPERATION.format(operation=_var_var_12)
                                    return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}
            import sys as _var_var_1
            if _var_var_17.get('is_error'):
                _var_var_14 = f"[MemoryTool] {_var_var_12} failed: {_var_var_17.get('error', 'Unknown error')}"
                logger.warning(_var_var_14)
                print(f"DEBUG: {_var_var_14}", file=_var_var_1.stderr, flush=True)
            else:
                _var_var_14 = f"[MemoryTool] {_var_var_12} succeeded"
                logger.info(_var_var_14)
                print(f"DEBUG: {_var_var_14}", file=_var_var_1.stderr, flush=True)
            return _var_var_17
        except asyncio.CancelledError:
            raise
            except Exception:
                _var_var_15 = ERROR_OPERATION_FAILED.format(operation=_var_var_12, error=str(_var_var_18))
                logger.error(f"[MemoryTool] {_var_var_12} exception: {str(_var_var_18)}")
                return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}

    async def _view(self, abs_path, rel_path, args, tool_context):
        if not os.path.exists(abs_path):
            _var_var_19 = f"Path not found: {rel_path}"
            return {'result': _var_var_19, 'is_error': True}
        if os.path.isdir(abs_path):
            pass
        else:
            _var_var_20 = args.get('view_range')
            if _var_var_20:
                if isinstance(_var_var_20, list):
                    if len(_var_var_20) == 2:
                        _var_var_21 = None
                        _var_var_22 = await self._ls_tool.run_async(args={'dir_path': abs_path}, tool_context=tool_context)
                        _var_var_23 = {'file_path': abs_path}
                        if _var_var_21 > 1:
                            _var_var_23['offset'] = _var_var_21
                        if _var_var_22 != -1:
                            if _var_var_21 > 1:
                                return _var_var_21
                            _var_var_24 = _var_var_22 - 1 + 1
                            _var_var_23['limit'] = _var_var_24
            else:
                pass

    async def _create(self, abs_path, rel_path, args, tool_context):
        _var_var_25 = args.get('file_text')
        if _var_var_25 is None:
            _var_var_15 = ERROR_CREATE_NO_CONTENT
            return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}
        _var_var_26 = os.path.dirname(abs_path)
        os.makedirs(_var_var_26, exist_ok=True)
        _var_var_17 = None
        if not _var_var_17.get('is_error'):
            _var_var_27 = MSG_CREATE_SUCCESS.format(path=rel_path)
            return {'result': _var_var_27, 'is_error': False}
        return _var_var_17

    async def _str_replace(self, abs_path, rel_path, args, tool_context):
        _var_var_28 = args.get('old_str')
        _var_var_29 = args.get('new_str')
        if _var_var_28 is not None:
            if _var_var_29 is None:
                pass
            _var_var_15 = ERROR_STR_REPLACE_MISSING
            return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}
        if not os.path.exists(abs_path):
            _var_var_15 = f"File not found: {rel_path}"
            return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}
        try:
            with open(abs_path, 'r', encoding='utf-8') as _var_var_30:
                _var_var_31 = _var_var_30.read()
        except Exception:
            _var_var_15 = f"Cannot read file {rel_path}: {_var_var_18}"
        _var_var_32 = _var_var_31.count(_var_var_28)
        if _var_var_32 == 0:
            _var_var_15 = f"Text not found in {rel_path}"
            return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}
        if _var_var_32 > 1:
            _var_var_15 = f"Text appears {_var_var_32} times in {rel_path}. Must be unique."
            return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}
        _var_var_17 = None
        if not _var_var_17.get('is_error'):
            _var_var_27 = f"File {rel_path} has been edited"
            return {'result': _var_var_27, 'is_error': False}
        return _var_var_17

    async def _insert(self, abs_path, rel_path, args, tool_context):
        _var_var_33 = args.get('insert_line')
        _var_var_34 = args.get('insert_text')
        if _var_var_33 is not None:
            if _var_var_34 is None:
                pass
            _var_var_15 = ERROR_INSERT_MISSING
            return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}
        else:
            try:
                _var_var_35 = int(_var_var_33)
                if _var_var_35 < 0:
                    raise ValueError()
            except (ValueError, TypeError):
                _var_var_15 = ERROR_INSERT_INVALID_LINE
        if not os.path.exists(abs_path):
            _var_var_15 = f"File not found: {rel_path}"
            return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}
        try:
            with open(abs_path, 'r', encoding='utf-8') as _var_var_30:
                _var_var_36 = _var_var_30.read().splitlines()
                return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}
        except Exception:
            _var_var_15 = f"Cannot read file {rel_path}: {_var_var_18}"
        if _var_var_35 > len(_var_var_36):
            _var_var_15 = f"Invalid insert_line {_var_var_35}. Must be 0-{len(_var_var_36)}"
            return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}
        _var_var_36.insert(_var_var_35, _var_var_34.rstrip('\n'))
        _var_var_37 = '\n'.join(_var_var_36) + '\n'
        _var_var_38 = None
        if _var_var_38.get('is_error'):
            return _var_var_38
        _var_var_27 = f"Text inserted at line {_var_var_35} in {rel_path}"
        return {'result': _var_var_27, 'is_error': False}

    async def _delete(self, abs_path, rel_path, tool_context):
        if not os.path.exists(abs_path):
            _var_var_19 = f"[Memory path {rel_path} does not exist, nothing to delete]"
            return {'result': _var_var_19, 'is_error': False}
        try:
            if os.path.isdir(abs_path):
                shutil.rmtree(abs_path)
                _var_var_27 = MSG_DELETE_DIR_SUCCESS.format(path=rel_path)
            else:
                os.remove(abs_path)
                _var_var_27 = MSG_DELETE_FILE_SUCCESS.format(path=rel_path)
            return {'result': _var_var_27, 'is_error': False}
        except Exception:
            _var_var_15 = ERROR_OPERATION_FAILED.format(operation='delete', error=str(_var_var_18))
            return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}

    async def _rename(self, abs_path, rel_path, args, tool_context):
        _var_var_39 = args.get('new_path')
        if not _var_var_39:
            _var_var_15 = ERROR_RENAME_NO_NEW_PATH
            return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}
        _var_var_40 = self._validate_path(_var_var_39)
        if not _var_var_40['valid']:
            _var_var_15 = _var_var_40['message']
            return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}
        _var_var_41 = _var_var_40['abs_path']
        _var_var_42 = os.path.dirname(_var_var_41)
        os.makedirs(_var_var_42, exist_ok=True)
        try:
            shutil.move(abs_path, _var_var_41)
            _var_var_27 = MSG_RENAME_SUCCESS.format(old_path=rel_path, new_path=_var_var_39)
            return {'result': _var_var_27, 'is_error': False}
        except Exception:
            _var_var_15 = ERROR_OPERATION_FAILED.format(operation='rename', error=str(_var_var_18))
            return {'result': _var_var_15, 'error': _var_var_15, 'is_error': True}