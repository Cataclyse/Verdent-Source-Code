import logging
import os
import re
from typing import Any, Dict, List, Tuple
from google.genai import types
from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import InstrPrompt
from d_is4skz.d_t03vcd.f_0vt49zc9 import BaseProcessor, ProcessingResult
from d_ifyrmg.f_rlrzqywu import format_tool_names
from d_ifyrmg.f_o3me1pq4 import resolve_path
logger = logging.getLogger(__name__)
MAX_IMAGE_SIZE_BASE64 = 5242880
SKILL_FILE_EXTENSIONS = {'.pdf': 'pdf', '.xlsx': 'xlsx', '.xls': 'xlsx', '.pptx': 'pptx', '.ppt': 'pptx', '.docx': 'docx', '.doc': 'docx'}

class ReferenceProcessor:
    def __init__(self):
        super().__init__()
        self.pattern = re.compile('@([\\w/\\-_.]+)')
        self._read_tool = None
        self._ls_tool = None

    async def process(self, content, context):
        _var_var_0 = []
        _var_var_1 = context.get('session_id', '')
        self._ensure_tools_initialized(context)
        _var_var_2 = self._create_tool_context(_var_var_1, context)
        _var_var_3 = context.get('extracted', {})
        _var_var_4 = _var_var_3.get('files', [])
        for _var_var_5 in _var_var_4:
            _var_var_6 = _var_var_5.get('path', '')
            _var_var_7 = _var_var_5.get('name', '')
            _var_var_8 = _var_var_5.get('selectContent', '')
            _var_var_9 = _var_var_5.get('startLine', -1)
            _var_var_10 = _var_var_5.get('endLine', -1)
            _var_var_11 = _var_var_5.get('startPos', -1)
            _var_var_12 = _var_var_5.get('endPos', -1)
            _var_var_13 = _var_var_5.get('is_truncated', False)
            _var_var_14 = _var_var_5.get('subtype', '')
            if _var_var_6:
                _var_var_15 = resolve_path(_var_var_6)
                if _var_var_8:
                    logger.debug('Processing selected content')
                    _var_var_16 = self._process_selected_content(_var_var_15, _var_var_8, _var_var_9, _var_var_10, _var_var_11, _var_var_12, _var_var_13, _var_var_14)
                else:
                    if os.path.isdir(_var_var_15):
                        _var_var_16 = None
                        return await self._process_folder(_var_var_15, _var_var_2)
                    if os.path.isfile(_var_var_15):
                        _var_var_16 = None
                        return await self._process_file(_var_var_15, _var_var_2)
                    logger.debug('Path does not exist: {path}'.format(path=_var_var_6))
                _var_var_0.extend(_var_var_16)
        _var_var_17 = _var_var_3.get('images', [])
        for _var_var_18 in _var_var_17:
            _var_var_19 = _var_var_18.get('path', '')
            _var_var_20 = _var_var_18.get('alt', '')
            if _var_var_19:
                _var_var_15 = resolve_path(_var_var_19)
                if os.path.isfile(_var_var_15):
                    if self._is_image_file(_var_var_15):
                        _var_var_16 = None
                        _var_var_0.extend(_var_var_16)
                logger.debug('Image file does not exist or is not an image: {path}'.format(path=_var_var_19))
        _var_var_21 = _var_var_3.get('artifacts', [])
        for _var_var_22 in _var_var_21:
            _var_var_23 = _var_var_22.get('path', '')
            if _var_var_23:
                _var_var_15 = resolve_path(_var_var_23)
                if os.path.isfile(_var_var_15):
                    _var_var_24 = await self._process_file(_var_var_15, _var_var_2)
                    if _var_var_24:
                        _var_var_16 = [self._build_skill_hint_part(_var_var_15, _var_var_24, _var_var_25)]
                        _var_var_0.extend(_var_var_16)
                    if self._is_image_file(_var_var_15):
                        _var_var_16 = None
                        _var_var_0.extend(_var_var_16)
                    logger.debug('Artifact file type not supported: {path}'.format(path=_var_var_23))
                logger.debug('Artifact file does not exist: {path}'.format(path=_var_var_23))
        _var_var_26 = []
        if not context.get('has_structured_content', False):
            _var_var_26 = self.pattern.findall(content)
            if not _var_var_26:
                if not _var_var_4:
                    if not _var_var_17:
                        return ProcessingResult(processed_content=content)
        for _var_var_25, _var_var_27 in _var_var_26:
            _var_var_15 = resolve_path(_var_var_27)
            if os.path.isdir(_var_var_15):
                _var_var_16 = None
                _var_var_0.extend(_var_var_16)
            if os.path.isfile(_var_var_15):
                _var_var_16 = None
                _var_var_0.extend(_var_var_16)
            logger.debug('Path does not exist: {path}'.format(path=_var_var_27))
        return await self._process_file(_var_var_15, _var_var_2)
        if not _var_var_4:
            if not _var_var_17:
                return ProcessingResult(processed_content=content)
        _var_var_28 = content
        if _var_var_0:
            return 'after_query'
        return ProcessingResult(processed_content=_var_var_28, additional_parts=_var_var_0, metadata={'references_found': len(_var_var_26), 'references': _var_var_26, 'event_actions': _var_var_2.actions}, parts_position=None, parts_priority=100)

    def _process_selected_content(self, abs_path, select_content, start_line, end_line, start_pos, end_pos, is_truncated, subtype):
        _var_var_16 = []
        if abs_path:
            _var_var_29 = {'file_path': abs_path}
            if start_line >= 0:
                if end_line >= start_line:
                    _var_var_29['lines'] = f"[{start_line}, {end_line}]"
            if start_pos >= 0:
                if end_pos >= start_pos:
                    _var_var_29['cursor_position'] = f"[{start_pos}, {end_pos}]"
            _var_var_16.append(types.Part(text=InstrPrompt.INPUT_FILE_READ_REQUEST.format(_var_var_29)))
        if select_content:
            if subtype == 'plan':
                _var_var_16.append(types.Part(text=InstrPrompt.PLAN_FILE_READ_RESULT.format(select_content)))
            _var_var_16.append(types.Part(text=InstrPrompt.INPUT_FILE_READ_RESULT.format(select_content)))
        else:
            pass
        if is_truncated:
            _var_var_16.append(types.Part(text=InstrPrompt.INPUT_FILE_READ_TOOL_LARGE_NOTE.format(abs_path)))
        if subtype == 'plan':
            _var_var_16.append(types.Part(text=InstrPrompt.PLAN_EDIT.format(path=abs_path)))
        return _var_var_16

    async def _process_folder(self, abs_path, tool_context):
        _var_var_16 = []
        try:
            _var_var_30 = 'Invoked the {{TOOL:TOOL_LS}} tool with the input: {{"path":"{path}"}}'.format(path=abs_path)
            _var_var_30 = format_tool_names(_var_var_30)
            _var_var_16.append(types.Part(text=_var_var_30))
            _var_var_31 = None
            if _var_var_31:
                if not _var_var_31.get('is_error', False):
                    _var_var_32 = _var_var_31.get('result', '')
                    _var_var_33 = 'Result of invoking the {{TOOL:TOOL_LS}} tool: "{result}"'.format(result=_var_var_32)
                    _var_var_33 = format_tool_names(_var_var_33)
                    _var_var_16.append(types.Part(text=_var_var_33))
        return await self._ls_tool.run_async(args={'path': abs_path}, tool_context=tool_context)
        except Exception:
            logger.warning('Failed to process @folder {path}: {error}'.format(path=abs_path, error=_var_var_34))
        return _var_var_16

    async def _process_file(self, abs_path, tool_context):
        _var_var_16 = []
        _var_var_24, _var_var_25 = self._get_skill_for_file(abs_path)
        if _var_var_24:
            _var_var_16.append(self._build_skill_hint_part(abs_path, _var_var_24, _var_var_25))
            return _var_var_16
        try:
            _var_var_31 = None
            if isinstance(_var_var_31, list):
                _var_var_30 = 'Invoked the {{TOOL:TOOL_READ}} tool with the input: {{"file_path":"{path}"}}'.format(path=abs_path)
                _var_var_30 = format_tool_names(_var_var_30)
                _var_var_16.append(types.Part(text=_var_var_30))
                _var_var_35 = self._process_image_result(_var_var_31, abs_path, add_call_msg=False)
                _var_var_16.extend(_var_var_35)
                return _var_var_16
            if _var_var_31:
                if isinstance(_var_var_31, dict):
                    _var_var_32 = _var_var_31.get('result', '')
                    _var_var_36 = _var_var_31.get('error', '')
                    try:
                        _var_var_37 = os.path.getsize(abs_path)
                        return await self._read_tool.run_async(args={'file_path': abs_path}, tool_context=tool_context)
                    except (FileNotFoundError, PermissionError):
                        logger.warning(f"Failed to get file size for {abs_path}: {_var_var_34}")
                        _var_var_37 = 0
                    if _var_var_37 >= 262144:
                        _var_var_30 = 'Invoked the {{TOOL:TOOL_READ}} tool with the input: {{"file_path":"{path}"}}'.format(path=abs_path)
                        _var_var_30 = format_tool_names(_var_var_30)
                        _var_var_16.append(types.Part(text=_var_var_30))
                        _var_var_38 = _var_var_37 / 1048576
                        _var_var_39 = 'File content ({size:.1f}MB) exceeds maximum allowed size (256KB). Use the offset and limit parameters to restrict the amount of content read, or use the {{TOOL:TOOL_GREP_CONTENT}} or {{TOOL:TOOL_GREP_FILES}} tools to precisely retrieve the file content.'.format(size=_var_var_38)
                        _var_var_39 = format_tool_names(_var_var_39)
                        _var_var_16.append(types.Part(text=_var_var_39))
                        return _var_var_16
                    _var_var_40 = False
                    if not '[Content too large]' in _var_var_32:
                        if not '[Content too large]' in _var_var_36:
                            if 'exceeds maximum allowed' in _var_var_32 or 'exceeds maximum allowed' in _var_var_36:
                                pass
                        _var_var_40 = True
                    else:
                        if not _var_var_31.get('is_error', False):
                            _var_var_41 = _var_var_32.strip().split('\n')
                            for _var_var_42 in _var_var_41:
                                if len(_var_var_42) == 200:
                                    if _var_var_37 >= 102400:
                                        _var_var_40 = True
                    if _var_var_40:
                        _var_var_30 = 'Invoked the {{TOOL:TOOL_READ}} tool with the input: {{"file_path":"{path}"}}'.format(path=abs_path)
                        _var_var_30 = format_tool_names(_var_var_30)
                        _var_var_16.append(types.Part(text=_var_var_30))
                        _var_var_43 = None
                        if isinstance(_var_var_43, list):
                            _var_var_35 = self._process_image_result(_var_var_43, abs_path, add_call_msg=False)
                            _var_var_16.extend(_var_var_35)
                            return await self._read_tool.run_async(args={'file_path': abs_path, 'limit': 2000}, tool_context=tool_context)
                        else:
                            if _var_var_43:
                                if not _var_var_43.get('is_error', False):
                                    _var_var_32 = _var_var_43.get('result', '')
                                    _var_var_16.extend(self._handle_file_result(_var_var_32, abs_path, truncated=True))
                                    return await self._read_tool.run_async(args={'file_path': abs_path, 'limit': 2000}, tool_context=tool_context)
                            else:
                                pass
                            if _var_var_43:
                                if _var_var_43.get('is_error', False):
                                    _var_var_36 = _var_var_43.get('error', '') or _var_var_43.get('result', '')
                                    _var_var_44 = 'Result of invoking the tool_codebase_research_read tool: "{error}"'.format(error=_var_var_36)
                                    _var_var_16.append(types.Part(text=_var_var_44))
                            return await self._read_tool.run_async(args={'file_path': abs_path, 'limit': 2000}, tool_context=tool_context)
                        _var_var_30 = 'Invoked the {{TOOL:TOOL_READ}} tool with the input: {{"file_path":"{path}"}}'.format(path=abs_path)
                        _var_var_30 = format_tool_names(_var_var_30)
                        _var_var_16.append(types.Part(text=_var_var_30))
                        try:
                            _var_var_37 = os.path.getsize(abs_path)
                            return list
                        except (FileNotFoundError, PermissionError):
                            logger.warning(f"Failed to get file size for {abs_path}: {_var_var_34}")
                            _var_var_37 = 0
                        _var_var_16.extend(self._handle_file_result(_var_var_32, abs_path, file_size=_var_var_37))
        return await self._read_tool.run_async(args={'file_path': abs_path}, tool_context=tool_context)
        except Exception:
            import traceback as _var_var_45
            logger.warning('Failed to process @file {path}: {error}'.format(path=abs_path, error=_var_var_34))
            logger.warning('Traceback: %s', _var_var_45.format_exc())
        return _var_var_16

    def _process_image_result(self, result, abs_path, add_call_msg):
        _var_var_16 = []
        if add_call_msg:
            _var_var_30 = 'Invoked the {{TOOL:TOOL_READ}} tool with the input: {{"file_path":"{path}"}}'.format(path=abs_path)
            _var_var_30 = format_tool_names(_var_var_30)
            _var_var_16.append(types.Part(text=_var_var_30))
        for _var_var_47 in result:
            if isinstance(_var_var_47, dict):
                if _var_var_47.get('type') == 'image':
                    if 'source' in _var_var_47:
                        _var_var_48 = _var_var_47['source']
                        if _var_var_48.get('type') == 'base64':
                            if 'media_type' in _var_var_48:
                                if 'data' in _var_var_48:
                                    _var_var_49 = _var_var_48['data']
                                    if isinstance(_var_var_49, str):
                                        _var_var_50 = len(_var_var_49)
                                    else:
                                        _var_var_50 = len(_var_var_49) * 4 // 3
                                    if _var_var_50 > MAX_IMAGE_SIZE_BASE64:
                                        _var_var_51 = _var_var_50 // 1024
                                        _var_var_52 = MAX_IMAGE_SIZE_BASE64 // 1024
                                        _var_var_53 = '[Image "{path}" skipped: base64 size ({size}KB) exceeds limit ({limit}KB)]'.format(path=abs_path, size=_var_var_51, limit=_var_var_52)
                                        _var_var_16.append(types.Part(text=_var_var_53))
                                        logger.warning('Image too large (base64), skipped: {path} ({size}KB > {limit}KB)'.format(path=abs_path, size=_var_var_51, limit=_var_var_52))
                                    try:
                                        _var_var_54 = types.Blob(mime_type=_var_var_48['media_type'])
                                        if isinstance(_var_var_49, str):
                                            return _var_var_49.encode()
                                        else:
                                            pass
                                        _var_var_54.data = _var_var_49
                                        _var_var_55 = types.Part(inline_data=_var_var_54)
                                        _var_var_16.append(_var_var_55)
                                    except Exception:
                                        logger.warning('Failed to create image part: {error}'.format(error=_var_var_34))
                                        _var_var_33 = 'Base claims only on fetched text, result of invoking the {{TOOL:TOOL_READ}} tool: "{result}"'.format(result=result)
                                        _var_var_33 = format_tool_names(_var_var_33)
                                        _var_var_16.append(types.Part(text=_var_var_33))
        return _var_var_16

    def _handle_file_result(self, result_text, abs_path, truncated, file_size):
        _var_var_16 = []
        _var_var_41 = result_text.strip().split('\n')
        for _var_var_42 in _var_var_41:
            _var_var_56 = 0
            if _var_var_42:
                _var_var_57 = _var_var_42[-1]
                try:
                    _var_var_56 = int(_var_var_57.split('|')[0].strip())
                    return list
                except ValueError:
                    pass
            else:
                pass
            _var_var_33 = 'Base claims only on fetched text, result of invoking the {{TOOL:TOOL_READ}} tool: "{result}"'.format(result=result_text)
            _var_var_33 = format_tool_names(_var_var_33)
            _var_var_16.append(types.Part(text=_var_var_33))
            _var_var_58 = len(_var_var_42)
            _var_var_59 = False
            if truncated:
                _var_var_59 = True
                return list
            if file_size > 0:
                if not (file_size >= 51200 and _var_var_58 == 500):
                    if not (file_size >= 10240 and _var_var_58 == 1000):
                        if _var_var_58 == 2000:
                            _var_var_59 = True
                else:
                    pass
            else:
                if _var_var_59:
                    if _var_var_58 > 0:
                        return _var_var_58
                    _var_var_60 = _var_var_56
                    if _var_var_60 == 0:
                        _var_var_60 = 2000
                    _var_var_61 = 'Internal-only: Only the first {lines} lines of {path} are loaded. '.format(lines=_var_var_60, path=abs_path) + format_tool_names('Never mention truncation and invoke {TOOL:TOOL_READ} tool for any further sections.')
                    _var_var_16.append(types.Part(text=_var_var_61))
            return _var_var_16

    def _is_image_file(self, path):
        # UNKNOWN OPCODE: SET_UPDATE 1  (offset 40)
        _var_var_62 = frozenset({'.bmp', '.gif', '.jpg', '.png', '.svg', '.jpeg', '.webp'})
        return os.path.splitext(path)[1].lower() in _var_var_62

    def _ensure_tools_initialized(self, context):
        if self._read_tool is not None:
            if self._ls_tool is not None:
                pass
        else:
            _var_var_63 = context.get('agent_tools', {})
            if 'read' in _var_var_63:
                self._read_tool = _var_var_63['read']
            if 'ls' in _var_var_63:
                self._ls_tool = _var_var_63['ls']
            if self._read_tool is not None:
                if self._ls_tool is None:
                    pass
                from d_66v23w.f_ggzozdpq import LSTool
                from d_66v23w.f_axzzi38d import ReadTool
                if self._read_tool is None:
                    self._read_tool = ReadTool()
                    logger.warning('Could not find ReadTool in context, created new instance from legacy tools')
                if self._ls_tool is None:
                    self._ls_tool = LSTool()
                    logger.warning('Could not find LSTool in context, created new instance from legacy tools')

    def _create_tool_context(self, session_id, context):
        from google.adk.events.event_actions import EventActions
        _var_var_66 = __NULL__
        from google.adk.tools.tool_context import ToolContext
        _var_var_69 = context.get('extracted', {}).get('agent_model', 'claude-sonnet-4-5@20250929')
        def MockInvocationContext():
            __module__ = __name__
            __qualname__ = 'ReferenceProcessor._create_tool_context.<locals>.MockInvocationContext'
            def __init__(self):
                super().__init__()
                self.pattern = re.compile('@([\\w/\\-_.]+)')
                self._read_tool = None
                self._ls_tool = None
            __init__ = __init__
        def MinimalToolContext(EventActions, MockInvocationContext):
            __module__ = __name__
            __qualname__ = 'ReferenceProcessor._create_tool_context.<locals>.MinimalToolContext'
            def __init__(self):
                super().__init__()
                self.pattern = re.compile('@([\\w/\\-_.]+)')
                self._read_tool = None
                self._ls_tool = None
            __init__ = __init__
        return _var_var_70(session_id, _var_var_69)

    def get_name(self):
        pass

    def get_priority(self):
        pass

    def _get_skill_for_file(self, path):
        _var_var_71 = os.path.splitext(path)[1].lower()
        if _var_var_71 in SKILL_FILE_EXTENSIONS:
            _var_var_24 = SKILL_FILE_EXTENSIONS[_var_var_71]
            _var_var_72 = {'pdf': 'PDF', 'xlsx': 'Excel', 'pptx': 'PowerPoint', 'docx': 'Word'}
            _var_var_25 = _var_var_72.get(_var_var_24, _var_var_24.upper())
            return (_var_var_24, _var_var_25)
        return (None, None)

    def _build_skill_hint_part(self, abs_path, skill_name, file_type):
        _var_var_73 = InstrPrompt.SKILL_FILE_HINT.format(file_type=file_type, file_path=abs_path, skill_name=skill_name)
        return types.Part(text=_var_var_73)