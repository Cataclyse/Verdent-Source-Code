import asyncio
import base64
import io
import itertools
import json
import os
import re
from typing import Any, Dict, List, Optional, Union
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from PIL import Image
from d_jix6my import count_tokens_for_text, get_token_count_from_response
from d_66v23w.f_tfn3ev4l import TOOL_READ
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration
from d_ifyrmg.f_rlrzqywu import format_lines_with_numbers, format_tool_names
from d_ifyrmg.f_3f3r5j5e import should_ignore_file
from d_ifyrmg.f_o3me1pq4 import get_working_directory, resolve_path
ERROR_INVALID_PARAMETER_TYPE = 'Invalid {param_name} type: expected int, got {type_name}.'
ERROR_FAILED_TO_PROCESS_IMAGE = "Cannot process image file '{file_path}' - {error}."
ERROR_FAILED_TO_PROCESS_PDF = "Cannot process PDF file '{file_path}' - {error}."
ERROR_FAILED_TO_PROCESS_DOCX = "Cannot process DOCX file '{file_path}' - {error}."
ERROR_FAILED_TO_PROCESS_JUPYTER = "Cannot process Jupyter notebook '{file_path}' - {error}."
ERROR_PERMISSION_DENIED = "Permission denied: Cannot read '{file_path}'."
ERROR_CANNOT_READ_FILE = 'Cannot read file - {error}.'
ERROR_ENCODING_ERROR = "Encoding error: cannot decode '{file_path}' (UTF-8/Latin-1) - {error}."
ERROR_FILE_NOT_FOUND = "File '{file_path}' does not exist. Current directory: {cwd}."
ERROR_CANNOT_READ_DIRECTORY = "Path '{file_path}' is a directory, not a file."
ERROR_CANNOT_READ_BINARY_FILE = "Cannot read binary file '{filename}' ({ext})."
ERROR_CANNOT_PROCESS_EMPTY_IMAGE = "Cannot process empty image file '{file_path}'."
ERROR_OFFSET_OUT_OF_RANGE = 'Offset {offset} exceeds file length ({total_lines} lines). Try offset=1, limit={total_lines} to read the entire file.'
ERROR_CONTENT_SIZE_EXCEEDED = 'File content ({content_size}) exceeds maximum allowed size ({max_size}). Use the offset and limit parameters to restrict the amount of content read, or use the {TOOL:TOOL_GREP_CONTENT} or {TOOL:TOOL_GREP_FILES} tools to precisely retrieve the file content.'
ERROR_FILE_SIZE_EXCEEDED = "[Content too large] '{file_path}' is {file_size}, exceeds max {max_file_size}. Try offset=1, limit={recommended_limit} or use {TOOL:TOOL_GREP_CONTENT}."
ERROR_TOKEN_LIMIT_EXCEEDED = "[Content too large] '{file_path}' has {token_count} tokens, exceeds max {max_tokens}. Try Read(file_path='{file_path}', offset=1, limit={suggested_lines}) or use search tools."
ERROR_PDF_SIZE_EXCEEDED = "[Content too large] '{file_path}' is {file_size}, exceeds max {max_file_size}. Try page_offset=1, page_limit={recommended_pages} or use {TOOL:TOOL_GREP_CONTENT}."
ERROR_FILE_IGNORED = "File '{file_path}' is blocked by .verdentignore rules."
ERROR_INVALID_IMAGE_FORMAT = "Cannot process image file '{file_path}' - not a valid image format."
ERROR_CORRUPTED_IMAGE = "Cannot process image file '{file_path}' - file appears to be corrupted."
ERROR_IMAGE_FORMAT_MISMATCH = "Cannot process image file '{file_path}' - file extension .{ext} does not match actual format {actual_format}."
ERROR_IMAGE_VERIFICATION_FAILED = "Cannot process image file '{file_path}' - image verification failed: {error}."
ERROR_PYMUPDF_NOT_AVAILABLE = 'PyMuPDF not available - cannot process PDF files.'
ERROR_DOCX_NOT_AVAILABLE = 'python-docx not available - cannot process DOCX files.'
CONTENT_NO_EXTRACTABLE_TEXT_PDF = '[PDF file contains no extractable text]'
CONTENT_NO_EXTRACTABLE_TEXT_DOCX = '[DOCX file contains no extractable text]'
CONTENT_NO_EXTRACTABLE_TEXT_JUPYTER = '[Jupyter notebook contains no extractable content]'
CONTENT_INVALID_JUPYTER_FORMAT = '[Invalid Jupyter notebook format] {error}'
VALIDATION_ERROR_UNKNOWN_FORMAT = 'Unknown image format'
VALIDATION_ERROR_CORRUPTED = 'Image file is corrupted or incomplete'
VALIDATION_ERROR_FORMAT_MISMATCH = 'Format mismatch detected'
VALIDATION_ERROR_VERIFICATION_FAILED = 'PIL verification failed'
MSG_PAGINATION_LINES = '-> Lines {start_line}-{end_line}/{total_lines} | Next: offset={next_start}, limit={next_limit}'
MSG_PAGINATION_PAGES = '-> Pages {page_start}-{page_end}/{total_pages} | Next: page_offset={next_page}, page_limit={next_limit}'
MSG_PAGINATION_PARAGRAPHS = '-> Paragraphs {start}-{end}/{total} | Next: offset={next_start}, limit={next_limit}'
MSG_PAGINATION_BLOCKS = '-> Blocks {start}-{end}/{total} | Next: offset={next_start}, limit={next_limit}'
MSG_CONTENT_TRUNCATED = "-> Content truncated ({token_count:,} tokens exceed limit). To continue: Read(file_path='{file_path}', {params})\n\n"
MSG_EMPTY_FILE = '{file_path} (empty file)'
MSG_PDF_HEADER = '**{file_path}** (PDF, {num_pages} pages{page_info})\n\n'
MSG_PDF_NO_TEXT = '**{file_path}** (PDF, {num_pages} pages) - No extractable text'
MSG_DOCX_HEADER = '**{file_path}** (DOCX, {num_paragraphs} paragraphs)\n\n'
MSG_DOCX_NO_TEXT = '**{file_path}** (DOCX, {num_paragraphs} paragraphs) - No extractable text'
MSG_JUPYTER_HEADER = '**{file_path}** (Jupyter notebook, {num_cells} cells)\n\n'
MSG_JUPYTER_NO_TEXT = '**{file_path}** (Jupyter notebook, {num_cells} cells) - No extractable content'
FORMAT_PDF_PAGE_HEADER = '--- Page {page_num} ---\n{text}'
FORMAT_PDF_PAGE_CLEAN = '\n**Page {page_num}**\n'
FORMAT_DOCX_PARAGRAPH = 'Paragraph {para_num}: {text}'
FORMAT_JUPYTER_CELL_HEADER = 'Cell {cell_num} ({cell_type}):'
FORMAT_JUPYTER_OUTPUT = 'Output {output_num}:\n{text}'
MEDIA_TYPE_JPEG = 'image/jpeg'
MEDIA_TYPE_IMAGE_FORMAT = 'image/{ext}'
REMINDER_PDF_VISUAL = '\n\n<system-notification>PDF text extraction may miss visual elements</system-notification>'
REMINDER_DOCX_FORMATTING = '\n\n<system-notification>DOCX extraction may miss formatting and embedded objects</system-notification>'
REMINDER_JUPYTER_EXTRACTION = '\n\n<system-notification>Notebook extraction includes code, markdown, and outputs</system-notification>'
FILE_TYPE_TEXT = 'text'
FILE_TYPE_IMAGE = 'image'
FILE_TYPE_PDF = 'pdf'
FILE_TYPE_DOCX = 'docx'
FILE_TYPE_IPYNB = 'ipynb'
SEPARATOR_CELL = '=================================================='
SEPARATOR_CELL_CLEAN = '---'
REGEX_PDF_PAGE_SEPARATOR = '--- Page \\d+ ---\\n?'
REGEX_MULTIPLE_NEWLINES = '\\n{3,}'
REGEX_DOCX_PARAGRAPH_NUMBER = 'Paragraph \\d+: '
REGEX_JUPYTER_CELL_TITLE = 'Cell (\\d+) \\((\\w+)\\):'
REGEX_JUPYTER_OUTPUT = 'Output (\\d+):'
DEFAULT_PDF_PAGE_LIMIT = 50
DEFAULT_DOCX_PARAGRAPH_LIMIT = 500
DEFAULT_JUPYTER_BLOCK_LIMIT = 50
DEFAULT_SUGGESTED_LINES = 500
DEFAULT_MIN_SUGGESTED_LINES = 100
DEFAULT_PDF_RECOMMENDED_LIMIT = 10
DEFAULT_PDF_MIN_RECOMMENDED = 5
DEFAULT_TRUNCATION_LENGTH = 50000
JPEG_QUALITY_HIGH = 95
JPEG_QUALITY_COMPRESS = 85
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 560)
UNSUPPORTED_IMAGE_FORMATS = frozenset({'bmp', 'ico', 'svg', 'tif', 'tiff'})

def format_file_size(size_bytes):
    if size_bytes >= 1048576:
        _var_var_0 = size_bytes / 1048576
        return f"{_var_var_0:.1f}MB"
    _var_var_1 = round(size_bytes / 1024)
    return f"{_var_var_1}KB"


class ReadTool:
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 50)
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 78)
    IMAGE_EXTENSIONS = frozenset({'.bmp', '.gif', '.jpg', '.png', '.jpeg', '.webp'})
    MAX_FILE_SIZE = 262144
    MAX_TOKENS = 25000
    MAX_DIMENSION = 2000
    LARGE_IMAGE_THRESHOLD = 3932160
    SMALL_FILE_THRESHOLD = 10240
    BINARY_EXTENSIONS = frozenset({'z', '7z', 'ai', 'db', 'gz', 'so', 'xd', 'xz', '3ds', 'aac', 'app', 'avi', 'bin', 'bz2', 'dat', 'deb', 'dll', 'doc', 'eot', 'eps', 'exe', 'fig', 'fla', 'flv', 'idx', 'iso', 'jar', 'm4a', 'm4v', 'max', 'mdb', 'mkv', 'mov', 'mp3', 'mp4', 'mpg', 'msi', 'obj', 'odp', 'ods', 'odt', 'ogg', 'otf', 'ppt', 'psd', 'pyc', 'pyo', 'rar', 'rpm', 'swf', 'tar', 'tgz', 'ttf', 'war', 'wav', 'wma', 'wmv', 'xls', 'zip', 'aiff', 'flac', 'mpeg', 'opus', 'pptx', 'rlib', 'webm', 'woff', 'xlsx', 'blend', 'class', 'dylib', 'woff2', 'sketch', 'sqlite', 'sqlite3'})

    def __init__(self):
        super().__init__(name=TOOL_READ, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_READ, {}).get('description', ''))
        self.user_facing_name = 'Read'
        self.is_read_only = True
        self.needs_permissions = True
        self.file_timestamps = {}
        self._check_optional_dependencies()

    def _get_declaration(self):
        return build_function_declaration(self.name)

    def _detect_image_format(self, header):
        if header.startswith(b'\xff\xd8\xff'):
            return 'jpeg'
        if header.startswith(b'\x89PNG\r\n\x1a\n'):
            return 'png'
        if header.startswith(b'GIF87a') or header.startswith(b'GIF89a'):
            return 'gif'
        if header.startswith(b'RIFF'):
            if len(header) >= 12:
                if header[8:12] == b'WEBP':
                    return 'webp'
        if header.startswith(b'BM'):
            return 'bmp'
        if header.startswith(b'\x00\x00\x01\x00') or header.startswith(b'\x00\x00\x02\x00'):
            return 'ico'
        if header.startswith(b'II*\x00') or header.startswith(b'MM\x00*'):
            return 'tiff'

    def _validate_image(self, file_path, ext):
        try:
            with open(file_path, 'rb') as _var_var_2:
                _var_var_3 = _var_var_2.read(32)
            _var_var_4 = self._detect_image_format(_var_var_3)
            if _var_var_4 is None:
                return {'valid': False, 'error': VALIDATION_ERROR_UNKNOWN_FORMAT, 'error_type': 'invalid_format'}
            else:
                try:
                    with Image.open(file_path) as _var_var_5:
                        _var_var_5.verify()
                        with Image.open(file_path) as _var_var_6:
                            if _var_var_6.format:
                                return _var_var_6.format.lower()
                            else:
                                pass
                            _var_var_7 = None
                except Exception:
                    pass
                return {'valid': False, 'error': VALIDATION_ERROR_CORRUPTED, 'error_type': 'corrupted', 'details': str(_var_var_8)}
        if ext == 'jpg':
            return 'jpeg'
        else:
            pass
        _var_var_9 = ext
        if ext in UNSUPPORTED_IMAGE_FORMATS:
            return {'valid': True, 'actual_format': _var_var_4}
        if _var_var_7:
            if _var_var_9 == 'jpeg':
                if _var_var_4 == 'jpeg':
                    return {'valid': True, 'actual_format': _var_var_4}
            if _var_var_9 == _var_var_4:
                return {'valid': True, 'actual_format': _var_var_4}
            if _var_var_7.lower() == _var_var_9:
                return {'valid': True, 'actual_format': _var_var_7.lower()}
            return {'valid': False, 'error': VALIDATION_ERROR_FORMAT_MISMATCH, 'error_type': 'mismatch', 'ext': ext, 'actual_format': _var_var_4}
        return {'valid': True, 'actual_format': _var_var_4}
        except Exception:
            return {'valid': False, 'error': VALIDATION_ERROR_VERIFICATION_FAILED, 'error_type': 'exception', 'details': str(_var_var_8)}

    async def run_async(self):
        self._current_agent_model = tool_context.state.get('agent_model', 'claude-sonnet-4-5@20250929')
        self._current_session_id = tool_context.state.get('start_session_id')
        self._current_conv_id = tool_context.state.get('conversation_id')
        _var_var_10 = args.get('file_path', '')
        _var_var_11 = args.get('offset') or args.get('start_line')
        _var_var_12 = args.get('limit') or args.get('max_lines')
        _var_var_13 = args.get('page_offset')
        _var_var_14 = args.get('page_limit')
        _var_var_15 = _var_var_11
        if _var_var_15 is not None:
            if not isinstance(_var_var_15, int):
                try:
                    _var_var_15 = int(float(_var_var_15))
                except (ValueError, TypeError):
                    _var_var_16 = ERROR_INVALID_PARAMETER_TYPE.format(param_name='offset', type_name=type(_var_var_15).__name__)
                return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        _var_var_15 = max(1, _var_var_15)
        else:
            _var_var_15 = 1
        _var_var_17 = _var_var_12
        if _var_var_17 is not None:
            if not isinstance(_var_var_17, int):
                try:
                    _var_var_17 = int(float(_var_var_17))
                except (ValueError, TypeError):
                    _var_var_16 = ERROR_INVALID_PARAMETER_TYPE.format(param_name='limit', type_name=type(_var_var_17).__name__)
                return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        _var_var_17 = max(1, _var_var_17)
        else:
            _var_var_17 = 2000
        _var_var_18 = _var_var_13
        if _var_var_18 is not None:
            if not isinstance(_var_var_18, int):
                try:
                    _var_var_18 = int(float(_var_var_18))
                except (ValueError, TypeError):
                    _var_var_16 = ERROR_INVALID_PARAMETER_TYPE.format(param_name='page_offset', type_name=type(_var_var_18).__name__)
                return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        _var_var_18 = max(1, _var_var_18)
        else:
            _var_var_18 = 1
        _var_var_19 = _var_var_14
        if _var_var_19 is not None:
            if not isinstance(_var_var_19, int):
                try:
                    _var_var_19 = int(float(_var_var_19))
                except (ValueError, TypeError):
                    _var_var_16 = ERROR_INVALID_PARAMETER_TYPE.format(param_name='page_limit', type_name=type(_var_var_19).__name__)
                return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        _var_var_19 = max(1, _var_var_19)
        else:
            _var_var_19 = 50
        _var_var_20 = None
        if not _var_var_20['valid']:
            _var_var_16 = _var_var_20['message']
            _var_var_21 = {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
            if _var_var_20.get('meta'):
                _var_var_21['meta'] = _var_var_20['meta']
            return _var_var_21
        _var_var_22 = resolve_path(_var_var_10)
        _var_var_23 = os.path.splitext(_var_var_22)[1].lower().lstrip('.')
        _var_var_24 = os.path.getmtime(_var_var_22)
        self.file_timestamps[_var_var_22] = _var_var_24
        tool_context.actions.state_delta['global_tool_shared_timestamps'] = json.dumps(self.file_timestamps)
        if list in self.IMAGE_EXTENSIONS():
            try:
                for _var_var_25 in self.IMAGE_EXTENSIONS:
                    return _var_var_25
            except asyncio.CancelledError:
                await self._process_image(_var_var_22, _var_var_23)
                raise
                except Exception:
                    _var_var_8 = await self._process_image(_var_var_22, _var_var_23)
                    _var_var_16 = ERROR_FAILED_TO_PROCESS_IMAGE.format(file_path=_var_var_10, error=str(_var_var_8))
                return await self._validate_read(_var_var_10, _var_var_11, _var_var_12, _var_var_13, _var_var_14)
        if _var_var_23 == 'pdf':
            try:
                _var_var_25 = None
                if _var_var_25.get('is_error'):
                    return _var_var_25
                _var_var_26 = self._map_tool_result_to_assistant_format(_var_var_25)
                return {'result': _var_var_26, 'is_error': False}
            except asyncio.CancelledError:
                await self._process_pdf(_var_var_22, _var_var_18, _var_var_19)
                raise
                except Exception:
                    _var_var_8 = await self._process_pdf(_var_var_22, _var_var_18, _var_var_19)
                    _var_var_16 = ERROR_FAILED_TO_PROCESS_PDF.format(file_path=_var_var_10, error=str(_var_var_8))
                return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        if _var_var_23 == 'docx':
            try:
                _var_var_25 = None
                if _var_var_25.get('is_error'):
                    return _var_var_25
                _var_var_26 = self._map_tool_result_to_assistant_format(_var_var_25)
                return {'result': _var_var_26, 'is_error': False}
            except asyncio.CancelledError:
                await self._process_docx(_var_var_22, _var_var_15, _var_var_17)
                raise
                except Exception:
                    _var_var_8 = await self._process_docx(_var_var_22, _var_var_15, _var_var_17)
                    _var_var_16 = ERROR_FAILED_TO_PROCESS_DOCX.format(file_path=_var_var_10, error=str(_var_var_8))
                return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        if _var_var_23 == 'ipynb':
            try:
                _var_var_25 = None
                if _var_var_25.get('is_error'):
                    return _var_var_25
                _var_var_26 = self._map_tool_result_to_assistant_format(_var_var_25)
                return {'result': _var_var_26, 'is_error': False}
            except asyncio.CancelledError:
                await self._process_ipynb(_var_var_22, _var_var_15, _var_var_17)
                raise
                except Exception:
                    _var_var_8 = await self._process_ipynb(_var_var_22, _var_var_15, _var_var_17)
                    _var_var_16 = ERROR_FAILED_TO_PROCESS_JUPYTER.format(file_path=_var_var_10, error=str(_var_var_8))
                return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        try:
            _var_var_27 = self._read_file_lines_streaming(_var_var_22, _var_var_15, _var_var_17)
            return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        except Exception:
            if 'Permission denied' in str(_var_var_8):
                _var_var_16 = ERROR_PERMISSION_DENIED.format(file_path=_var_var_10)
            else:
                _var_var_16 = ERROR_CANNOT_READ_FILE.format(error=str(_var_var_8))
        _var_var_28 = ''.join(_var_var_27)
        _var_var_29 = len(_var_var_27)
        try:
            with open(_var_var_22, 'r', encoding='utf-8') as _var_var_2:
                for _var_var_30 in _var_var_2:
                    return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        except (IOError, OSError, UnicodeDecodeError):
            try:
                with open(_var_var_22, 'r', encoding='latin1') as _var_var_2:
                    for _var_var_30 in _var_var_2:
                        pass
            except Exception:
                _var_var_30 = _var_var_29
        if _var_var_29 == 0:
            if _var_var_30 > 0:
                if args.get('offset') is not None:
                    _var_var_16 = ERROR_OFFSET_OUT_OF_RANGE.format(offset=_var_var_15, total_lines=_var_var_30)
                    return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        _var_var_31 = len(_var_var_28.encode('utf-8'))
        if _var_var_31 > self.MAX_FILE_SIZE:
            _var_var_16 = format_tool_names(ERROR_CONTENT_SIZE_EXCEEDED).format(content_size=format_file_size(_var_var_31), max_size=format_file_size(self.MAX_FILE_SIZE))
            return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        _var_var_32 = len(_var_var_28)
        if _var_var_32 > self.SMALL_FILE_THRESHOLD:
            _var_var_33 = _var_var_32 // 2
            if _var_var_33 > self.MAX_TOKENS * 0.8:
                try:
                    _var_var_34 = count_tokens_for_text(_var_var_28, model=getattr(self, '_current_agent_model', 'claude-sonnet-4-5@20250929'), session_id=getattr(self, '_current_session_id', None), conv_id=getattr(self, '_current_conv_id', None))
                    _var_var_35 = get_token_count_from_response(_var_var_34)
                    if _var_var_35 > self.MAX_TOKENS:
                        if _var_var_29 > 0:
                            _var_var_36 = max(DEFAULT_MIN_SUGGESTED_LINES, int(self.MAX_TOKENS / (_var_var_35 / _var_var_29)))
                        else:
                            _var_var_36 = DEFAULT_SUGGESTED_LINES
                        _var_var_16 = ERROR_TOKEN_LIMIT_EXCEEDED.format(token_count=_var_var_35, max_tokens=self.MAX_TOKENS, file_path=_var_var_10, suggested_lines=_var_var_36)
                        return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
                except Exception:
                    pass
            else:
                pass
        else:
            _var_var_37 = None
        if _var_var_17 is not None:
            _var_var_38 = _var_var_15 + _var_var_29 - 1
            if _var_var_38 < _var_var_30:
                _var_var_39 = _var_var_38 + 1
                _var_var_40 = min(_var_var_17, _var_var_30 - _var_var_39 + 1)
                _var_var_37 = MSG_PAGINATION_LINES.format(start_line=_var_var_15, end_line=_var_var_38, total_lines=_var_var_30, next_start=_var_var_39, next_limit=_var_var_40)
        _var_var_25 = {'type': FILE_TYPE_TEXT, 'file': {'filePath': _var_var_10, 'content': _var_var_28, 'numLines': _var_var_29, 'startLine': _var_var_15, 'totalLines': _var_var_30}}
        _var_var_26 = self._map_tool_result_to_assistant_format(_var_var_25)
        if _var_var_37:
            _var_var_26 = _var_var_26.rstrip('\n')
            _var_var_41 = _var_var_26.rsplit('\n\n<system-notification>', 1)
            if len(_var_var_41) == 2:
                _var_var_26 = _var_var_41[0] + _var_var_37 + '\n\n<system-notification>' + _var_var_41[1]
            _var_var_26 += _var_var_37
        return {'result': _var_var_26, 'is_error': False}

    def _read_file_lines_streaming(self, file_path, offset, limit):
        if offset is None:
            offset = 1
        if limit is None:
            _var_var_43 = os.path.getsize(file_path)
            limit = self._calculate_default_lines(_var_var_43)
        _var_var_44 = max(0, offset - 1)
        try:
            with open(file_path, 'r', encoding='utf-8') as _var_var_2:
                _var_var_27 = list(itertools.islice(_var_var_2, _var_var_44, _var_var_44 + limit))
            return _var_var_27
        except UnicodeDecodeError:
            try:
                with open(file_path, 'r', encoding='latin1') as _var_var_2:
                    _var_var_27 = list(itertools.islice(_var_var_2, _var_var_44, _var_var_44 + limit))
                return _var_var_27
            except UnicodeDecodeError:
                raise Exception(ERROR_ENCODING_ERROR.format(file_path=file_path, error=str(_var_var_8)))
                except Exception:
                    if 'Permission denied' in str(_var_var_8):
                        raise Exception(ERROR_PERMISSION_DENIED.format(file_path=file_path))
                    raise Exception(ERROR_CANNOT_READ_FILE.format(error=str(_var_var_8)))
                except Exception:
                    if 'Permission denied' in str(_var_var_8):
                        raise Exception(ERROR_PERMISSION_DENIED.format(file_path=file_path))
                    raise Exception(ERROR_CANNOT_READ_FILE.format(error=str(_var_var_8)))

    async def _validate_read(self, file_path, offset, limit, page_offset, page_limit):
        _var_var_22 = resolve_path(file_path)
        if not os.path.exists(_var_var_22):
            _var_var_45 = get_working_directory()
            _var_var_16 = ERROR_FILE_NOT_FOUND.format(file_path=file_path, cwd=_var_var_45)
            return {'valid': False, 'message': _var_var_16, 'meta': {'errorCode': 2}}
        if os.path.isdir(_var_var_22):
            return {'valid': False, 'message': ERROR_CANNOT_READ_DIRECTORY.format(file_path=file_path), 'meta': {'errorCode': 7}}
        if should_ignore_file(_var_var_22):
            return {'valid': False, 'message': ERROR_FILE_IGNORED.format(file_path=file_path), 'meta': {'errorCode': 8}}
        _var_var_43 = os.path.getsize(_var_var_22)
        _var_var_23 = os.path.splitext(_var_var_22)[1].lower().lstrip('.')
        if _var_var_23 in self.BINARY_EXTENSIONS:
            _var_var_46 = os.path.basename(file_path)
            return {'valid': False, 'message': ERROR_CANNOT_READ_BINARY_FILE.format(filename=_var_var_46, ext=_var_var_23), 'meta': {'errorCode': 4}}
        if _var_var_43 == 0:
            if list in self.IMAGE_EXTENSIONS():
                return {'valid': False, 'message': ERROR_CANNOT_PROCESS_EMPTY_IMAGE.format(file_path=file_path), 'meta': {'errorCode': 5}}
        if list not in self.IMAGE_EXTENSIONS():
            if _var_var_43 > self.MAX_FILE_SIZE:
                if _var_var_23 == 'pdf':
                    if page_offset is None:
                        if page_limit is None:
                            for _var_var_47 in self.IMAGE_EXTENSIONS:
                                return {'valid': False, 'message': format_tool_names(ERROR_PDF_SIZE_EXCEEDED).format(file_path=file_path, file_size=format_file_size(_var_var_43), max_file_size=format_file_size(self.MAX_FILE_SIZE), recommended_pages=_var_var_47), 'meta': {'fileSize': _var_var_43, 'errorCode': 6, 'recommendedPages': _var_var_47}}
                    if offset is None:
                        if limit is None:
                            _var_var_48 = self._calculate_default_lines(_var_var_43)
                            return {'valid': False, 'message': format_tool_names(ERROR_FILE_SIZE_EXCEEDED).format(file_size=format_file_size(_var_var_43), max_file_size=format_file_size(self.MAX_FILE_SIZE), file_path=file_path, recommended_limit=_var_var_48), 'meta': {'fileSize': _var_var_43, 'errorCode': 6, 'recommendedLimit': _var_var_48}}
            else:
                pass
            return {'valid': True}

    async def _process_image(self, file_path, ext):
        try:
            _var_var_43 = os.path.getsize(file_path)
            if _var_var_43 == 0:
                _var_var_16 = ERROR_CANNOT_PROCESS_EMPTY_IMAGE.format(file_path=file_path)
                return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
            _var_var_20 = self._validate_image(file_path, ext)
            if not _var_var_20['valid']:
                _var_var_49 = _var_var_20.get('error_type', 'unknown')
                if _var_var_49 == 'invalid_format':
                    _var_var_16 = ERROR_INVALID_IMAGE_FORMAT.format(file_path=file_path)
                else:
                    if _var_var_49 == 'corrupted':
                        _var_var_16 = ERROR_CORRUPTED_IMAGE.format(file_path=file_path)
                    else:
                        if _var_var_49 == 'mismatch':
                            _var_var_16 = ERROR_IMAGE_FORMAT_MISMATCH.format(file_path=file_path, ext=_var_var_20.get('ext', ext), actual_format=_var_var_20.get('actual_format', 'unknown'))
                        else:
                            _var_var_50 = _var_var_20.get('details', _var_var_20.get('error', 'unknown error'))
                            _var_var_16 = ERROR_IMAGE_VERIFICATION_FAILED.format(file_path=file_path, error=_var_var_50)
                return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        with Image.open(file_path) as _var_var_5:
            _var_var_51, _var_var_52 = _var_var_5.size
            _var_var_53 = ext in UNSUPPORTED_IMAGE_FORMATS
            if _var_var_43 <= self.LARGE_IMAGE_THRESHOLD:
                if _var_var_51 <= self.MAX_DIMENSION:
                    if _var_var_52 <= self.MAX_DIMENSION:
                        if not _var_var_53:
                            with open(file_path, 'rb') as _var_var_2:
                                _var_var_54 = _var_var_2.read()
                            if ext != 'jpg':
                                return ext
                            else:
                                pass
                            return [{'type': FILE_TYPE_IMAGE, 'source': {'type': 'base64', 'data': base64.b64encode(_var_var_54).decode(), 'media_type': MEDIA_TYPE_IMAGE_FORMAT.format(ext='jpeg')}}]
        _var_var_56 = _var_var_52
        _var_var_55 = _var_var_51
        if _var_var_55 > self.MAX_DIMENSION:
            _var_var_56 = round(_var_var_56 * self.MAX_DIMENSION / _var_var_55)
            _var_var_55 = self.MAX_DIMENSION
        if _var_var_56 > self.MAX_DIMENSION:
            _var_var_55 = round(_var_var_55 * self.MAX_DIMENSION / _var_var_56)
            _var_var_56 = self.MAX_DIMENSION
        _var_var_57 = _var_var_5.resize((_var_var_55, _var_var_56), Image.Resampling.LANCZOS)
        _var_var_58 = io.BytesIO()
        _var_var_53 = ext in UNSUPPORTED_IMAGE_FORMATS
        if _var_var_57.mode == 'RGBA':
            return 4
        else:
            pass
        _var_var_59 = _var_var_55 * _var_var_56 * 3
        if _var_var_53 or _var_var_59 > self.LARGE_IMAGE_THRESHOLD:
            if _var_var_57.mode not in ('RGB', 'L'):
                _var_var_57 = _var_var_57.convert('RGB')
            if _var_var_53:
                _var_var_60 = JPEG_QUALITY_HIGH
            else:
                _var_var_60 = JPEG_QUALITY_COMPRESS
            _var_var_57.save(_var_var_58, format='JPEG', quality=_var_var_60, optimize=True)
            _var_var_54 = _var_var_58.getvalue()
            return [{'type': FILE_TYPE_IMAGE, 'source': {'type': 'base64', 'data': base64.b64encode(_var_var_54).decode(), 'media_type': MEDIA_TYPE_JPEG}}]
        if ext == 'png':
            _var_var_57.save(_var_var_58, format='PNG', optimize=True)
            _var_var_61 = 'image/png'
        else:
            if ext in ('jpg', 'jpeg'):
                if _var_var_57.mode not in ('RGB', 'L'):
                    _var_var_57 = _var_var_57.convert('RGB')
                _var_var_57.save(_var_var_58, format='JPEG', quality=JPEG_QUALITY_HIGH, optimize=True)
                _var_var_61 = 'image/jpeg'
            else:
                if ext == 'gif':
                    _var_var_57.save(_var_var_58, format='GIF', optimize=True)
                    _var_var_61 = 'image/gif'
                else:
                    if ext == 'webp':
                        _var_var_57.save(_var_var_58, format='WEBP', quality=JPEG_QUALITY_HIGH, optimize=True)
                        _var_var_61 = 'image/webp'
                    else:
                        if _var_var_57.mode not in ('RGB', 'L'):
                            _var_var_57 = _var_var_57.convert('RGB')
                        _var_var_57.save(_var_var_58, format='JPEG', quality=JPEG_QUALITY_HIGH, optimize=True)
                        _var_var_61 = 'image/jpeg'
        _var_var_54 = _var_var_58.getvalue()
        return [{'type': FILE_TYPE_IMAGE, 'source': {'type': 'base64', 'data': base64.b64encode(_var_var_54).decode(), 'media_type': _var_var_61}}]
        except Exception:
            if ext in UNSUPPORTED_IMAGE_FORMATS:
                with Image.open(file_path) as _var_var_5:
                    if _var_var_5.mode not in ('RGB', 'L'):
                        _var_var_5 = _var_var_5.convert('RGB')
                    _var_var_58 = io.BytesIO()
                    _var_var_5.save(_var_var_58, format='JPEG', quality=JPEG_QUALITY_HIGH, optimize=True)
                    _var_var_54 = _var_var_58.getvalue()
                    _var_var_61 = 'image/jpeg'
            else:
                with open(file_path, 'rb') as _var_var_2:
                    _var_var_54 = _var_var_2.read()
                if ext != 'jpg':
                    return ext
                else:
                    pass
                _var_var_61 = MEDIA_TYPE_IMAGE_FORMAT.format(ext='jpeg')
        [{'type': FILE_TYPE_IMAGE, 'source': {'type': 'base64', 'data': base64.b64encode(_var_var_54).decode(), 'media_type': _var_var_61}}]
        raise _var_var_8

    async def _process_pdf(self, file_path, page_offset, page_limit):
        if not self.pdf_available:
            _var_var_16 = ERROR_PYMUPDF_NOT_AVAILABLE
            return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        try:
            import fitz as _var_var_62
            _var_var_63 = _var_var_62.open(file_path)
            _var_var_64 = len(_var_var_63)
            if page_offset is None:
                page_offset = 1
            if page_limit is None:
                page_limit = min(DEFAULT_PDF_PAGE_LIMIT, _var_var_64)
            _var_var_65 = max(0, page_offset - 1)
            _var_var_66 = min(_var_var_64, _var_var_65 + page_limit)
            if page_offset == 1:
                if page_limit >= _var_var_64:
                    if _var_var_64 > 20:
                        _var_var_48 = min(DEFAULT_PDF_RECOMMENDED_LIMIT, max(DEFAULT_PDF_MIN_RECOMMENDED, _var_var_64 // 4))
                        _var_var_66 = min(_var_var_64, _var_var_65 + _var_var_48)
            _var_var_67 = []
            for _var_var_68 in range(_var_var_65, _var_var_66):
                _var_var_69 = _var_var_63[_var_var_68]
                _var_var_70 = _var_var_69.get_text()
                if _var_var_70.strip():
                    _var_var_67.append(FORMAT_PDF_PAGE_HEADER.format(page_num=_var_var_68 + 1, text=_var_var_70))
            _var_var_63.close()
        _var_var_28 = '\n\n'.join(_var_var_67)
        if not _var_var_28.strip():
            _var_var_28 = CONTENT_NO_EXTRACTABLE_TEXT_PDF.format(page_offset=page_offset, page_end=page_offset + _var_var_66 - _var_var_65 - 1)
        _var_var_71 = _var_var_66 - _var_var_65
        if _var_var_71 < _var_var_64:
            if _var_var_64 > page_offset + _var_var_71 - 1:
                _var_var_72 = page_offset + _var_var_71
                _var_var_40 = min(page_limit, _var_var_64 - _var_var_72 + 1)
                _var_var_28 += MSG_PAGINATION_PAGES.format(page_start=page_offset, page_end=page_offset + _var_var_71 - 1, total_pages=_var_var_64, next_page=_var_var_72, next_limit=_var_var_40)
        try:
            _var_var_34 = count_tokens_for_text(_var_var_28, model=getattr(self, '_current_agent_model', 'claude-sonnet-4-5@20250929'), session_id=getattr(self, '_current_session_id', None), conv_id=getattr(self, '_current_conv_id', None))
            _var_var_35 = get_token_count_from_response(_var_var_34)
            if _var_var_35 > self.MAX_TOKENS:
                _var_var_73 = max(1, page_limit // 2)
                _var_var_74 = MSG_CONTENT_TRUNCATED.format(token_count=_var_var_35, file_path=file_path, params=f"page_offset={page_offset}, page_limit={_var_var_73}")
                _var_var_28 = _var_var_74 + _var_var_28[:DEFAULT_TRUNCATION_LENGTH]
        except Exception:
            pass
        return {'type': FILE_TYPE_PDF, 'file': {'filePath': file_path, 'content': _var_var_28, 'numPages': _var_var_64, 'pagesProcessed': _var_var_71, 'startPage': page_offset, 'endPage': page_offset + _var_var_71 - 1}}
        except Exception:
            _var_var_16 = ERROR_FAILED_TO_PROCESS_PDF.format(file_path=file_path, error=str(_var_var_8))
            return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}

    async def _process_docx(self, file_path, offset, limit):
        if not self.docx_available:
            _var_var_16 = ERROR_DOCX_NOT_AVAILABLE
            return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        try:
            from docx import Document
            _var_var_76 = Document(file_path)
            _var_var_77 = []
            for _var_var_78 in _var_var_76.paragraphs:
                _var_var_70 = _var_var_78.text.strip()
                if _var_var_70:
                    _var_var_77.append(_var_var_70)
            for _var_var_79 in _var_var_76.tables:
                for _var_var_80 in _var_var_79.rows:
                    _var_var_81 = []
                    for _var_var_82 in _var_var_80.cells:
                        _var_var_83 = _var_var_82.text.strip()
                        if _var_var_83:
                            _var_var_81.append(_var_var_83)
                    if _var_var_81:
                        _var_var_77.append(' | '.join(_var_var_81))
            if not _var_var_77:
                return {'type': FILE_TYPE_DOCX, 'file': {'filePath': file_path, 'content': CONTENT_NO_EXTRACTABLE_TEXT_DOCX, 'numParagraphs': 0}}
        if offset is None:
            offset = 1
        if limit is None:
            limit = min(DEFAULT_DOCX_PARAGRAPH_LIMIT, len(_var_var_77))
        _var_var_44 = max(0, offset - 1)
        _var_var_84 = min(len(_var_var_77), _var_var_44 + limit)
        _var_var_85 = _var_var_77[_var_var_44:_var_var_84]
        for _var_var_28 in enumerate(_var_var_85):
            if _var_var_84 < len(_var_var_77):
                _var_var_39 = offset + len(_var_var_85)
                _var_var_40 = min(limit, len(_var_var_77) - _var_var_39 + 1)
                _var_var_28 += MSG_PAGINATION_PARAGRAPHS.format(start=offset, end=offset + len(_var_var_85) - 1, total=len(_var_var_77), next_start=_var_var_39, next_limit=_var_var_40)
            try:
                _var_var_34 = count_tokens_for_text(_var_var_28, model=getattr(self, '_current_agent_model', 'claude-sonnet-4-5@20250929'), session_id=getattr(self, '_current_session_id', None), conv_id=getattr(self, '_current_conv_id', None))
                _var_var_35 = get_token_count_from_response(_var_var_34)
                if _var_var_35 > self.MAX_TOKENS:
                    _var_var_73 = max(50, limit // 2)
                    _var_var_74 = MSG_CONTENT_TRUNCATED.format(token_count=_var_var_35, file_path=file_path, params=f"offset={offset}, limit={_var_var_73}")
                    _var_var_28 = _var_var_74 + _var_var_28[:DEFAULT_TRUNCATION_LENGTH]
            except Exception:
                pass
        return {'type': FILE_TYPE_DOCX, 'file': {'filePath': file_path, 'content': _var_var_28, 'numParagraphs': len(_var_var_77), 'paragraphsProcessed': len(_var_var_85), 'startParagraph': offset, 'endParagraph': offset + len(_var_var_85) - 1}}
        except Exception:
            _var_var_16 = ERROR_FAILED_TO_PROCESS_DOCX.format(file_path=file_path, error=str(_var_var_8))
            return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}

    async def _process_ipynb(self, file_path, offset, limit):
        try:
            with open(file_path, 'r', encoding='utf-8') as _var_var_2:
                _var_var_88 = json.load(_var_var_2)
            _var_var_89 = []
            for _var_var_86, _var_var_82 in enumerate(_var_var_88.get('cells', [])):
                _var_var_90 = _var_var_82.get('cell_type', 'unknown')
                _var_var_91 = _var_var_82.get('source', [])
                if isinstance(_var_var_91, list):
                    _var_var_92 = ''.join(_var_var_91)
                else:
                    _var_var_92 = str(_var_var_91)
                if _var_var_92.strip():
                    _var_var_93 = FORMAT_JUPYTER_CELL_HEADER.format(cell_num=_var_var_86 + 1, cell_type=_var_var_90)
                    _var_var_89.append(f"{_var_var_93}\n{_var_var_92.strip()}")
                    if _var_var_90 == 'code':
                        if 'outputs' in _var_var_82:
                            _var_var_94 = _var_var_82['outputs']
                            for _var_var_95, _var_var_58 in enumerate(_var_var_94):
                                if 'text' in _var_var_58:
                                    if isinstance(_var_var_58['text'], list):
                                        return ''.join(_var_var_58['text'])
                                    else:
                                        pass
                                    _var_var_96 = str(_var_var_58['text'])
                                    if _var_var_96.strip():
                                        _var_var_89.append(FORMAT_JUPYTER_OUTPUT.format(output_num=_var_var_95 + 1, text=_var_var_96.strip()))
            if not _var_var_89:
                return {'type': FILE_TYPE_IPYNB, 'file': {'filePath': file_path, 'content': CONTENT_NO_EXTRACTABLE_TEXT_JUPYTER, 'numCells': len(_var_var_88.get('cells', []))}}
        if offset is None:
            offset = 1
        if limit is None:
            limit = min(DEFAULT_JUPYTER_BLOCK_LIMIT, len(_var_var_89))
        _var_var_44 = max(0, offset - 1)
        _var_var_84 = min(len(_var_var_89), _var_var_44 + limit)
        _var_var_97 = _var_var_89[_var_var_44:_var_var_84]
        _var_var_28 = '\n\n' + SEPARATOR_CELL + '\n\n'.join(_var_var_97)
        if _var_var_84 < len(_var_var_89):
            _var_var_39 = offset + len(_var_var_97)
            _var_var_40 = min(limit, len(_var_var_89) - _var_var_39 + 1)
            _var_var_28 += MSG_PAGINATION_BLOCKS.format(start=offset, end=offset + len(_var_var_97) - 1, total=len(_var_var_89), next_start=_var_var_39, next_limit=_var_var_40)
        try:
            _var_var_34 = count_tokens_for_text(_var_var_28, model=getattr(self, '_current_agent_model', 'claude-sonnet-4-5@20250929'), session_id=getattr(self, '_current_session_id', None), conv_id=getattr(self, '_current_conv_id', None))
            _var_var_35 = get_token_count_from_response(_var_var_34)
            if _var_var_35 > self.MAX_TOKENS:
                _var_var_73 = max(10, limit // 2)
                _var_var_74 = MSG_CONTENT_TRUNCATED.format(token_count=_var_var_35, file_path=file_path, params=f"offset={offset}, limit={_var_var_73}")
                _var_var_28 = _var_var_74 + _var_var_28[:DEFAULT_TRUNCATION_LENGTH]
        except Exception:
            pass
        return {'type': FILE_TYPE_IPYNB, 'file': {'filePath': file_path, 'content': _var_var_28, 'numCells': len(_var_var_88.get('cells', [])), 'contentBlocksProcessed': len(_var_var_97), 'startBlock': offset, 'endBlock': offset + len(_var_var_97) - 1}}
        except json.JSONDecodeError:
            _var_var_16 = CONTENT_INVALID_JUPYTER_FORMAT.format(error=str(_var_var_8))
            return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}
        except Exception:
            _var_var_16 = ERROR_FAILED_TO_PROCESS_JUPYTER.format(file_path=file_path, error=str(_var_var_8))
            return {'result': _var_var_16, 'error': _var_var_16, 'is_error': True}

    def _map_tool_result_to_assistant_format(self, result_data):
        if result_data.get('type') == FILE_TYPE_IMAGE:
            return ''
        if result_data.get('type') == FILE_TYPE_TEXT:
            return self._format_text_content(result_data['file'])
        if result_data.get('type') == FILE_TYPE_PDF:
            return self._format_pdf_content(result_data['file'])
        if result_data.get('type') == FILE_TYPE_DOCX:
            return self._format_docx_content(result_data['file'])
        if result_data.get('type') == FILE_TYPE_IPYNB:
            return self._format_ipynb_content(result_data['file'])
        if isinstance(result_data, list):
            if len(result_data) > 0:
                if result_data[0].get('type') == FILE_TYPE_IMAGE:
                    return result_data

    def _format_text_content(self, file_data):
        _var_var_28 = file_data['content']
        _var_var_10 = file_data.get('filePath', 'unknown')
        _var_var_98 = file_data.get('startLine', 1)
        if not _var_var_28:
            return MSG_EMPTY_FILE.format(file_path=_var_var_10)
        _var_var_99 = format_lines_with_numbers(_var_var_28, _var_var_98)
        return _var_var_99

    def _format_pdf_content(self, file_data):
        _var_var_28 = file_data.get('content', '')
        _var_var_100 = file_data.get('numPages', 0)
        _var_var_10 = file_data.get('filePath', '')
        _var_var_71 = file_data.get('pagesProcessed', 0)
        _var_var_65 = file_data.get('startPage', 1)
        if not _var_var_28:
            return MSG_PDF_NO_TEXT.format(file_path=_var_var_10, num_pages=_var_var_100)
        _var_var_101 = ''
        if _var_var_71 < _var_var_100:
            _var_var_101 = f", showing pages {_var_var_65}-{_var_var_65 + _var_var_71 - 1}"
        _var_var_3 = MSG_PDF_HEADER.format(file_path=_var_var_10, num_pages=_var_var_100, page_info=_var_var_101)
        _var_var_102 = self._clean_pdf_content(_var_var_28)
        return _var_var_3 + _var_var_102 + REMINDER_PDF_VISUAL

    def _clean_pdf_content(self, content):
        content = re.sub(REGEX_PDF_PAGE_SEPARATOR, lambda m: FORMAT_PDF_PAGE_CLEAN.format(page_num=m.group().split()[2]), content)
        content = re.sub(REGEX_MULTIPLE_NEWLINES, '\n\n', content)
        return content.strip()

    def _format_docx_content(self, file_data):
        _var_var_28 = file_data.get('content', '')
        _var_var_103 = file_data.get('numParagraphs', 0)
        _var_var_10 = file_data.get('filePath', '')
        if not _var_var_28:
            return MSG_DOCX_NO_TEXT.format(file_path=_var_var_10, num_paragraphs=_var_var_103)
        _var_var_3 = MSG_DOCX_HEADER.format(file_path=_var_var_10, num_paragraphs=_var_var_103)
        _var_var_102 = self._clean_docx_content(_var_var_28)
        return _var_var_3 + _var_var_102 + REMINDER_DOCX_FORMATTING

    def _clean_docx_content(self, content):
        content = re.sub(REGEX_DOCX_PARAGRAPH_NUMBER, '', content)
        content = re.sub(REGEX_MULTIPLE_NEWLINES, '\n\n', content)
        return content.strip()

    def _check_optional_dependencies(self):
        self.pdf_available = False
        self.docx_available = False
        try:
            import fitz as _var_var_62
            self.pdf_available = True
        except ImportError:
            pass
        try:
            from docx import Document
            self.docx_available = True
        except ImportError:
            pass

    def _calculate_default_lines(self, file_size):
        if file_size < self.SMALL_FILE_THRESHOLD:
            return 2000
        if file_size < 50000:
            return 1000
        if file_size < 100000:
            return 500
        return max(200, min(500, int(self.MAX_FILE_SIZE / (file_size / 100))))

    def _format_ipynb_content(self, file_data):
        _var_var_28 = file_data.get('content', '')
        _var_var_104 = file_data.get('numCells', 0)
        _var_var_10 = file_data.get('filePath', '')
        if not _var_var_28 or _var_var_28 == CONTENT_NO_EXTRACTABLE_TEXT_JUPYTER:
            return MSG_JUPYTER_NO_TEXT.format(file_path=_var_var_10, num_cells=_var_var_104)
        _var_var_3 = MSG_JUPYTER_HEADER.format(file_path=_var_var_10, num_cells=_var_var_104)
        _var_var_102 = self._clean_ipynb_content(_var_var_28)
        return _var_var_3 + _var_var_102 + REMINDER_JUPYTER_EXTRACTION

    def _clean_ipynb_content(self, content):
        content = re.sub('={50}', SEPARATOR_CELL_CLEAN, content)
        content = re.sub(REGEX_JUPYTER_CELL_TITLE, '**Cell \\1** (\\2):', content)
        content = re.sub(REGEX_JUPYTER_OUTPUT, '-> Output \\1:', content)
        content = re.sub(REGEX_MULTIPLE_NEWLINES, '\n\n', content)
        return content.strip()