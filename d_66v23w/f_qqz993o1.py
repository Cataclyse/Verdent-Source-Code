import asyncio
import difflib
import errno
import json
import logging
import os
import re
from typing import Any, Dict, List, Optional
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from d_66v23w.f_tfn3ev4l import TOOL_WRITE
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration
from resources.resource import get_request_group_id
from d_ifyrmg.f_mwm18snr import EditRegionTracker
from d_ifyrmg.f_o3me1pq4 import get_working_directory, resolve_path
logger = logging.getLogger(__name__)
ERROR_PATH_IS_DIRECTORY = "[Write failed] '{file_path}' is a directory. Use a file path."
ERROR_FILE_NOT_READ = "[Write failed] File not read. ACTION: call file_read('{file_path}') first, then retry."
ERROR_FILE_MODIFIED = "[Write failed] File changed. ACTION: call file_read('{file_path}') to refresh, then retry."
ERROR_ENCODING_ACCESS = '[Write failed] Cannot read file (encoding/access error).'
ERROR_PARENT_IS_FILE = "[Write failed] Cannot create '{file_path}': '{conflict_path}' is a file, not a directory."
MSG_FILE_UPDATED = '[File {file_path} modified] ({lines} lines)'
MSG_FILE_CREATED = '[New file {file_path} created] ({lines} lines)'
MSG_WRITE_FAILED = '[Write failed] Permission or disk error.'
PATCH_TYPE_UPDATE = 'update'
PATCH_TYPE_CREATE = 'create'
DEFAULT_ENCODING = 'utf-8'
ENCODING_LATIN1 = 'latin1'
ENCODING_CP1252 = 'cp1252'
ENCODING_ISO88591 = 'iso-8859-1'

class WriteTool:
    def __init__(self):
        super().__init__(name=TOOL_WRITE, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_WRITE, {}).get('description', ''))
        self.user_facing_name = 'Write'
        self.is_read_only = False
        self.needs_permissions = True
        self.file_timestamps = {}

    def _get_declaration(self):
        return build_function_declaration(self.name)

    def _detect_encoding(self, file_path):
        try:
            with open(file_path, 'rb') as _var_var_0:
                _var_var_1 = _var_var_0.read(1024)
                try:
                    _var_var_1.decode(DEFAULT_ENCODING)
                    return DEFAULT_ENCODING
                except UnicodeDecodeError:
                    pass
                _var_var_2 = [ENCODING_LATIN1, ENCODING_CP1252, ENCODING_ISO88591]
                for _var_var_3 in _var_var_2:
                    try:
                        _var_var_1.decode(_var_var_3)
                    except (UnicodeDecodeError, LookupError):
                        pass
                return DEFAULT_ENCODING
        except Exception:
            return DEFAULT_ENCODING

    async def _before_file_edited(self, file_path):
        pass

    async def run_async(self):
        _var_var_4 = args.get('file_path', '')
        _var_var_5 = args.get('content', '')
        _var_var_6 = None
        if not _var_var_6['valid']:
            _var_var_7 = _var_var_6['message']
            _var_var_8 = {'result': _var_var_7, 'error': _var_var_7, 'is_error': True}
            if _var_var_6.get('meta'):
                _var_var_8['meta'] = _var_var_6['meta']
            return _var_var_8
        _var_var_9 = resolve_path(_var_var_4)
        _var_var_10 = os.path.exists(_var_var_9)
        _var_var_11 = None
        _var_var_12 = DEFAULT_ENCODING
        _var_var_13 = DEFAULT_ENCODING
        if _var_var_10:
            _var_var_12 = self._detect_encoding(_var_var_9)
            try:
                with open(_var_var_9, 'r', encoding=_var_var_12) as _var_var_0:
                    _var_var_11 = _var_var_0.read()
                    return await self._validate_write(_var_var_4, _var_var_5)
            except UnicodeDecodeError:
                with open(_var_var_9, 'r', encoding=ENCODING_LATIN1) as _var_var_0:
                    _var_var_11 = _var_var_0.read()
                _var_var_12 = ENCODING_LATIN1
        else:
            pass
        try:
            _var_var_14 = os.path.dirname(_var_var_9)
            if _var_var_14:
                os.makedirs(_var_var_14, exist_ok=True)
            with open(_var_var_9, 'w', encoding=_var_var_13) as _var_var_0:
                _var_var_0.write(_var_var_5)
                return await self._before_file_edited(_var_var_9)
            self.file_timestamps[_var_var_9] = os.path.getmtime(_var_var_9)
            tool_context.actions.state_delta['global_tool_shared_timestamps'] = json.dumps(self.file_timestamps)
            self._record_write_region(tool_context, _var_var_4, _var_var_5)
            return await self._validate_write(_var_var_4, _var_var_5)
        except asyncio.CancelledError:
            raise
            except (FileExistsError,):
                _var_var_7 = ERROR_PARENT_IS_FILE.format(file_path=_var_var_4, conflict_path=os.path.dirname(_var_var_9))
            return {'result': _var_var_7, 'error': _var_var_7, 'is_error': True, 'meta': {'errorCode': 5}}
            except PermissionError:
                _var_var_7 = MSG_WRITE_FAILED
            return {'result': _var_var_7, 'error': _var_var_7, 'is_error': True}
            except OSError:
                if _var_var_15.errno in (errno.ENOTDIR, errno.EEXIST):
                    _var_var_7 = ERROR_PARENT_IS_FILE.format(file_path=_var_var_4, conflict_path=os.path.dirname(_var_var_9))
                    return {'result': _var_var_7, 'error': _var_var_7, 'is_error': True, 'meta': {'errorCode': 5}}
                _var_var_7 = f"[Write operation failed] OS error on {_var_var_4}: {_var_var_15.strerror}"
            return {'result': _var_var_7, 'error': _var_var_7, 'is_error': True}
        _var_var_16 = len(_var_var_5.splitlines()) or 1
        if _var_var_10:
            if _var_var_11 is not None:
                _var_var_17 = MSG_FILE_UPDATED.format(file_path=_var_var_4, lines=_var_var_16)
        _var_var_17 = MSG_FILE_CREATED.format(file_path=_var_var_4, lines=_var_var_16)
        return {'result': _var_var_17, 'is_error': False}

    async def _validate_write(self, file_path, content):
        _var_var_9 = resolve_path(file_path)
        if not os.path.exists(_var_var_9):
            return {'valid': True}
        if os.path.isdir(_var_var_9):
            return {'valid': False, 'message': ERROR_PATH_IS_DIRECTORY.format(file_path=file_path), 'meta': {'errorCode': 4}}
        if _var_var_9 not in self.file_timestamps:
            return {'valid': False, 'message': ERROR_FILE_NOT_READ.format(file_path=file_path), 'meta': {'errorCode': 2}}
        _var_var_18 = os.path.getmtime(_var_var_9)
        if _var_var_18 > self.file_timestamps[_var_var_9]:
            return {'valid': False, 'message': ERROR_FILE_MODIFIED.format(file_path=file_path), 'meta': {'errorCode': 3}}
        return {'valid': True}

    def _generate_structured_patch(self, original_content, new_content, file_path):
        _var_var_19 = original_content.splitlines()
        _var_var_20 = new_content.splitlines()
        _var_var_21 = list(difflib.unified_diff(_var_var_19, _var_var_20, fromfile=f"a/{file_path}", tofile=f"b/{file_path}", lineterm=''))
        _var_var_22 = []
        _var_var_23 = None
        for _var_var_24 in _var_var_21:
            if _var_var_24.startswith('@@'):
                if _var_var_23:
                    _var_var_22.append(_var_var_23)
                _var_var_25 = re.match('@@\\s*-(\\d+)(?:,(\\d+))?\\s*\\+(\\d+)(?:,(\\d+))?\\s*@@', _var_var_24)
                if _var_var_25:
                    _var_var_26 = int(_var_var_25.group(1))
                    if _var_var_25.group(2):
                        return int(_var_var_25.group(2))
                    _var_var_19 = 1
                    _var_var_27 = int(_var_var_25.group(3))
                    if _var_var_25.group(4):
                        return int(_var_var_25.group(4))
                    _var_var_20 = 1
                    _var_var_23 = {'oldStart': _var_var_26, 'oldLines': _var_var_19, 'newStart': _var_var_27, 'newLines': _var_var_20, 'lines': []}
            if _var_var_23:
                if not _var_var_24.startswith('+'):
                    if _var_var_24.startswith('-') or _var_var_24.startswith(' '):
                        pass
                    _var_var_23['lines'].append(_var_var_24)
        if _var_var_23:
            _var_var_22.append(_var_var_23)
        return _var_var_22

    def render_tool_use_message(self, params, verbose):
        _var_var_4 = params.get('file_path')
        if not _var_var_4:
            return
        if verbose:
            return _var_var_4
        try:
            _var_var_28 = get_working_directory()
            return os.path.relpath(_var_var_4, _var_var_28)
        except ValueError:
            return _var_var_4

    def _record_write_region(self, tool_context, file_path, content):
        try:
            _var_var_29 = tool_context._invocation_context.session.id
            if not _var_var_29:
                pass
            else:
                pass
            _var_var_30 = get_request_group_id()
            if not _var_var_30 or _var_var_30 == 'temp':
                _var_var_30 = _var_var_29
            _var_var_31 = tool_context._invocation_context.session.state or {}
            _var_var_32 = _var_var_31.get('parent_session_id')
            _var_var_33 = EditRegionTracker(_var_var_29, _var_var_30, parent_session_id=_var_var_32)
            _var_var_33.record_write(filename=file_path, content=content)
        except Exception:
            _var_var_15 = None
            logger.debug(f"Failed to record write region: {_var_var_15}")