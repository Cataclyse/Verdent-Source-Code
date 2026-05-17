import asyncio
import fnmatch
import json
import os
import re
import sys
import time
import traceback
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
import d_66v23w.f_tfn3ev4l
# UNKNOWN OPCODE: IMPORT_STAR  (offset 166)
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration
from d_ifyrmg.f_burnf471 import get_global_event_logger
from d_ifyrmg.f_y7byjlca import sanitize_string
from d_ifyrmg.f_3f3r5j5e import get_verdentignore_file_path, should_ignore_file
from d_ifyrmg.f_o3me1pq4 import get_working_directory, resolve_path

class _GrepBaseTool:
    IGNORE_PATTERNS += ['.git', '.svn', '.hg', '.bzr', 'CVS', 'node_modules', 'bower_components', '.yarn', 'vendor', 'site-packages', 'venv', 'env', '.venv', '.env', '.tox', '.nox', 'dist', 'dist-newstyle', 'build', 'target', '_build', 'bin', 'obj', 'deps', '.gradle', '.dart_tool', '.parcel-cache', '.turbo', '.next', '.nuxt', '.serverless', '.mypy_cache', '.pytest_cache', '.ruff_cache', '.hypothesis']
    MAX_RESULTS = 100
    MAX_LINE_LENGTH = 500
    GREP_TIMEOUT = 120
    TRUNCATION_INDICATOR = '... [line truncated]'
    LONG_LINE_THRESHOLD = 500
    LONG_LINE_CONTEXT = 100
    IGNORE_PATTERNS = ['.darttool', '.pub-cache', '.vscode', '__pycache__', '.DS_Store']

    def __init__(self):
        super().__init__(name=tool_name, description=TOOLS_DESCRIPTION_LEGACY.get(tool_name, {}).get('description', ''))
        self.user_facing_name = user_facing_name
        self.default_output_mode = default_output_mode
        self.is_read_only = True
        self.needs_permissions = True

    def _truncate_line(self, line, max_length):
        if max_length is None:
            max_length = self.MAX_LINE_LENGTH
        _var_var_0 = len(line)
        if _var_var_0 <= max_length:
            return line
        _var_var_1 = len(self.TRUNCATION_INDICATOR)
        _var_var_2 = max_length - _var_var_1
        if _var_var_2 <= 0:
            return self.TRUNCATION_INDICATOR
        _var_var_3 = int(_var_var_2 * 0.7)
        _var_var_4 = _var_var_2 - _var_var_3
        if _var_var_3 < 10:
            if _var_var_2 >= 20:
                _var_var_3 = _var_var_2 - 10
                _var_var_4 = 10
        if _var_var_4 > 0:
            return line[:_var_var_3] + self.TRUNCATION_INDICATOR + line[-_var_var_4:]
        return line[:_var_var_2] + self.TRUNCATION_INDICATOR

    def _format_content_results_from_json(self, content_results, head_limit, is_single_file):
        if not content_results:
            return 'No matching content found'
        _var_var_5 = len(content_results)
        if head_limit is not None:
            content_results = content_results[:head_limit]
            _var_var_6 = _var_var_5 > head_limit
        else:
            if _var_var_5 > self.MAX_RESULTS:
                content_results = content_results[:self.MAX_RESULTS]
                _var_var_6 = True
            else:
                _var_var_6 = False
        _var_var_7 = []
        for _var_var_8 in content_results:
            _var_var_9 = _var_var_8.get('file', '')
            _var_var_10 = _var_var_8.get('line_number', 0)
            _var_var_11 = _var_var_8.get('content', '')
            _var_var_12 = _var_var_8.get('matches', [])
            if is_single_file:
                _var_var_13 = f"{_var_var_10}:"
            else:
                if _var_var_9:
                    _var_var_13 = f"{_var_var_9}:{_var_var_10}:"
                else:
                    _var_var_13 = f"{_var_var_10}:"
            if len(_var_var_11) > self.LONG_LINE_THRESHOLD:
                if _var_var_12:
                    _var_var_14 = _var_var_11.encode('utf-8', errors='ignore')
                    _var_var_15 = len(_var_var_14) != len(_var_var_11)
                    _var_var_16 = []
                    for _var_var_17 in _var_var_12:
                        if _var_var_15:
                            _var_var_18 = _var_var_17['start']
                            _var_var_19 = _var_var_17['end']
                            if _var_var_18 < len(_var_var_14):
                                _var_var_20 = len(_var_var_14[:_var_var_18].decode('utf-8', errors='ignore'))
                            else:
                                _var_var_20 = _var_var_18
                            if _var_var_19 < len(_var_var_14):
                                _var_var_21 = len(_var_var_14[:_var_var_19].decode('utf-8', errors='ignore'))
                            else:
                                _var_var_21 = _var_var_19
                            _var_var_16.append({'start': _var_var_20, 'end': _var_var_21})
                        _var_var_16.append(_var_var_17)
                    for _var_var_22 in _var_var_16:
                        if len(_var_var_22) > 5:
                            _var_var_23 = f"[LONG LINE: {len(_var_var_11)} chars, {len(_var_var_16)} matches, first 5 at {', '.join(_var_var_22[:5])}, ...]"
                            return list
                        _var_var_23 = f"[LONG LINE: {len(_var_var_11)} chars, {len(_var_var_16)} matches at {', '.join(_var_var_22)}]"
                        _var_var_24 = self.MAX_LINE_LENGTH
                        if len(_var_var_23) > _var_var_24:
                            _var_var_23 = _var_var_23[:_var_var_24 - 3] + '...]'
                        if _var_var_16:
                            _var_var_25 = _var_var_16[0]
                            _var_var_26 = _var_var_25['start']
                            _var_var_27 = _var_var_25['end']
                            _var_var_28 = max(0, _var_var_26 - self.LONG_LINE_CONTEXT)
                            _var_var_29 = min(len(_var_var_11), _var_var_27 + self.LONG_LINE_CONTEXT)
                            _var_var_30 = _var_var_11[_var_var_28:_var_var_29]
                            if _var_var_28 > 0:
                                _var_var_30 = '...' + _var_var_30
                            if _var_var_29 < len(_var_var_11):
                                _var_var_30 = _var_var_30 + '...'
                            _var_var_31 = self.MAX_LINE_LENGTH
                            if len(_var_var_30) > _var_var_31:
                                _var_var_30 = _var_var_30[:_var_var_31 - 3] + '...'
                            _var_var_32 = f"{_var_var_13}{_var_var_23} {_var_var_30}"
                            return list
                        _var_var_32 = f"{_var_var_13}{self._truncate_line(_var_var_11)}"
                        return list
                _var_var_33 = self._truncate_line(_var_var_11)
                _var_var_32 = f"{_var_var_13}{_var_var_33}"
                _var_var_34 = self.MAX_LINE_LENGTH + len(_var_var_13) + self.MAX_LINE_LENGTH
                if len(_var_var_32) > _var_var_34:
                    _var_var_32 = _var_var_32[:_var_var_34] + self.TRUNCATION_INDICATOR
                _var_var_7.append(_var_var_32)
            if _var_var_6:
                _var_var_35 = len(content_results)
                _var_var_7.append('')
                _var_var_7.append(f"(Showing {_var_var_35} of {_var_var_5} matches. Use --limit to adjust or search more specifically)")
            return '\n'.join(_var_var_7)

    def _handle_long_line_match(self, line, pattern, ignore_case):
        _var_var_36 = 0
        if ignore_case:
            _var_var_36 |= re.IGNORECASE
        try:
            _var_var_37 = re.compile(pattern, _var_var_36)
        except re.error:
            pass
        _var_var_12 = list(_var_var_37.finditer(line))
        if not _var_var_12:
            return self._truncate_line(line)
        _var_var_25 = _var_var_12[0]
        _var_var_26 = _var_var_25.start()
        _var_var_27 = _var_var_25.end()
        _var_var_0 = len(line)
        if len(_var_var_12) > 1:
            _var_var_22 = []
            for _var_var_17 in _var_var_12:
                _var_var_22.append(f"{_var_var_17.start()}-{_var_var_17.end()}")
            if len(_var_var_22) > 5:
                _var_var_38 = _var_var_22[:5]
                _var_var_23 = f"[LONG LINE: {_var_var_0} chars, {len(_var_var_12)} matches, first 5 at {', '.join(_var_var_38)}, ...]"
                return self._truncate_line(line)
            _var_var_23 = f"[LONG LINE: {_var_var_0} chars, {len(_var_var_12)} matches at {', '.join(_var_var_22)}]"
            return self._truncate_line(line)
        _var_var_23 = f"[LONG LINE: {_var_var_0} chars, match at {_var_var_26}-{_var_var_27}]"
        _var_var_28 = max(0, _var_var_26 - self.LONG_LINE_CONTEXT)
        _var_var_29 = min(_var_var_0, _var_var_27 + self.LONG_LINE_CONTEXT)
        _var_var_30 = line[_var_var_28:_var_var_29]
        if _var_var_28 > 0:
            _var_var_30 = '...' + _var_var_30
        if _var_var_29 < _var_var_0:
            _var_var_30 = _var_var_30 + '...'
        return f"{_var_var_23} {_var_var_30}"

    def _resolve_search_path(self, path):
        if path:
            if path.strip():
                _var_var_39 = resolve_path(path.strip())
        else:
            _var_var_39 = get_working_directory()
        if os.path.exists(_var_var_39):
            return (_var_var_39, os.path.isfile(_var_var_39))
        return (None, False)

    def _build_ripgrep_args(self):
        _var_var_40 = []
        _var_var_40.append('--color=never')
        if ignore_case:
            _var_var_40.append('--ignore-case')
        if multiline:
            _var_var_40.append('-U')
        if file_type:
            _var_var_40.extend(['--type', file_type])
        if glob_pattern:
            if not is_single_file:
                _var_var_41 = []
                if '{' in glob_pattern:
                    if '}' in glob_pattern:
                        _var_var_41.append(glob_pattern)
                else:
                    if ',' in glob_pattern:
                        if ' ' not in glob_pattern:
                            for _var_var_42 in glob_pattern.split(','):
                                _var_var_41.extend(_var_var_42)
                                return list
                        _var_var_41.append(glob_pattern)
                    for _var_var_43 in _var_var_41:
                        if _var_var_43:
                            _var_var_40.extend(['--glob', _var_var_43])
        if not is_single_file:
            for _var_var_44 in self.IGNORE_PATTERNS:
                if _var_var_44.startswith('/'):
                    _var_var_45 = f"!{_var_var_44}"
                else:
                    _var_var_45 = f"!**/{_var_var_44}"
                _var_var_40.extend(['--glob', _var_var_45])
            _var_var_46 = get_verdentignore_file_path()
            if _var_var_46:
                _var_var_40.extend(['--ignore-file', _var_var_46])
        if output_mode == 'content':
            if context_around is not None:
                _var_var_40.extend(['-C', str(context_around)])
            else:
                if context_before is not None:
                    _var_var_40.extend(['-B', str(context_before)])
                if context_after is not None:
                    _var_var_40.extend(['-A', str(context_after)])
            if show_line_numbers:
                _var_var_40.append('--line-number')
        _var_var_40.append('--')
        _var_var_40.append(pattern)
        return _var_var_40

    def _safe_read_file(self, file_path, mode):
        _var_var_48 = ['utf-8', 'latin1', 'cp1252', 'iso-8859-1']
        for _var_var_49 in _var_var_48:
            try:
                with open(file_path, 'r', encoding=_var_var_49) as _var_var_50:
                    if mode == 'full':
                        _var_var_50.read()
                    else:
                        if mode == 'lines':
                            _var_var_50.readlines()
                        else:
                            raise ValueError(f"Unsupported mode: {mode}")
            except (UnicodeDecodeError, UnicodeError):
                pass
            except Exception:
                pass

    async def run_async(self):
        _var_var_51 = sanitize_string(args.get('regex', ''))
        if args.get('search_path') is not None:
            return sanitize_string(args.get('search_path'))
        _var_var_52 = None
        if args.get('glob') is not None:
            return sanitize_string(args.get('glob'))
        _var_var_53 = None
        _var_var_54 = self.default_output_mode
        _var_var_55 = args.get('before')
        _var_var_56 = args.get('after')
        _var_var_57 = None
        _var_var_58 = True
        _var_var_59 = args.get('ignore_case', False)
        _var_var_60 = None
        _var_var_61 = args.get('limit')
        _var_var_62 = args.get('multi_line', False)
        if args.get('include') is not None:
            return sanitize_string(args.get('include'))
        _var_var_63 = None
        if _var_var_63:
            if not _var_var_53:
                _var_var_53 = _var_var_63
        if not _var_var_51.strip():
            _var_var_64 = 'Search pattern cannot be empty'
            return {'result': _var_var_64, 'error': _var_var_64, 'is_error': True}
        try:
            _var_var_36 = 0
            if _var_var_59:
                _var_var_36 |= re.IGNORECASE
            if _var_var_62:
                _var_var_36 |= re.MULTILINE
            re.compile(_var_var_51, _var_var_36)
        except re.error:
            _var_var_64 = f"Malformed regular expression: {str(_var_var_65)}"
            return {'result': _var_var_64, 'error': _var_var_64, 'is_error': True}
        _var_var_39, _var_var_66 = self._resolve_search_path(_var_var_52 or '')
        if _var_var_39 is None:
            if _var_var_52:
                if _var_var_52.strip():
                    _var_var_67 = resolve_path(_var_var_52)
                    if _var_var_52.endswith('/'):
                        _var_var_64 = f"Directory not found: {_var_var_67}"
                    if '.' in os.path.basename(_var_var_52):
                        _var_var_64 = f"File not found: {_var_var_67}"
                    _var_var_64 = f"Path not found: {_var_var_67}"
                else:
                    _var_var_64 = 'No search path specified, using current directory'
                    _var_var_39 = get_working_directory()
                    _var_var_66 = False
            else:
                pass
            if not _var_var_39:
                return {'result': _var_var_64, 'error': _var_var_64, 'is_error': True}
        else:
            pass
        try:
            _var_var_40 = self._build_ripgrep_args(pattern=_var_var_51, ignore_case=_var_var_59, multiline=_var_var_62, context_before=_var_var_55, context_after=_var_var_56, context_around=_var_var_57, show_line_numbers=_var_var_58, output_mode=_var_var_54, file_type=_var_var_60 or '', glob_pattern=_var_var_53 or '', is_single_file=_var_var_66, search_path=_var_var_39)
            _var_var_68 = []
            if _var_var_54 == 'files_with_matches':
                _var_var_69 = None
                for _var_var_70 in _var_var_69:
                    _var_var_71 = len(_var_var_70)
                    try:
                        _var_var_72 = []
                        for _var_var_9 in _var_var_70:
                            if not _var_var_9:
                                pass
                        try:
                            _var_var_73 = os.stat(_var_var_9)
                            _var_var_72.append((_var_var_9, _var_var_73.st_mtime))
                        except OSError:
                            await self._execute_ripgrep(_var_var_40, _var_var_39, _var_var_66, mode='files', pattern=_var_var_51, ignore_case=_var_var_59)
                            _var_var_72.append((_var_var_9, 0))
                    _var_var_72.sort(key=lambda x: (-x[1], x[0]))
                    for _var_var_74 in _var_var_72:
                        return list
                    except Exception:
                        _var_var_74 = _var_var_70
                    if _var_var_61 is not None:
                        _var_var_74 = _var_var_74[:_var_var_61]
                    else:
                        if len(_var_var_74) > self.MAX_RESULTS:
                            _var_var_74 = _var_var_74[:self.MAX_RESULTS]
                    _var_var_75 = {'filenames': _var_var_74, 'numFiles': len(_var_var_74), 'totalFiles': _var_var_71}
                    _var_var_76 = self._map_tool_result_to_assistant_format(_var_var_75)
                    for _var_var_68 in _var_var_74:
                        return list
                    else:
                        if _var_var_54 == 'content':
                            _var_var_77 = None
                            _var_var_5 = len(_var_var_77)
                            if _var_var_61 is not None:
                                _var_var_77 = _var_var_77[:_var_var_61]
                                return await self._execute_ripgrep(_var_var_40, _var_var_39, _var_var_66, mode='content', pattern=_var_var_51, ignore_case=_var_var_59)
                            else:
                                if _var_var_5 > self.MAX_RESULTS:
                                    _var_var_77 = _var_var_77[:self.MAX_RESULTS]
                            _var_var_68 = _var_var_77
                            _var_var_76 = self._format_content_results_from_json(_var_var_77, _var_var_61, _var_var_66)
                            return await self._execute_ripgrep(_var_var_40, _var_var_39, _var_var_66, mode='content', pattern=_var_var_51, ignore_case=_var_var_59)
                        else:
                            if _var_var_54 == 'count':
                                _var_var_78 = None
                                _var_var_68 = self._parse_count_results_to_items(_var_var_78)
                                _var_var_76 = self._format_count_results(_var_var_78)
                                return await self._execute_ripgrep(_var_var_40, _var_var_39, _var_var_66, mode='count', pattern=_var_var_51, ignore_case=_var_var_59)
                            else:
                                _var_var_64 = f"Unsupported output mode: {_var_var_54}"
                                return {'result': _var_var_64, 'error': _var_var_64, 'is_error': True}
                    return {'result': _var_var_76, 'display_items': _var_var_68, 'is_error': False}
        except FileNotFoundError:
            _var_var_64 = f"ripgrep tool not available: {str(_var_var_65)}"
        return {'result': _var_var_64, 'error': _var_var_64, 'is_error': True}
        except PermissionError:
            _var_var_64 = f"Access denied: {str(_var_var_65)}"
            return {'result': _var_var_64, 'error': _var_var_64, 'is_error': True}
        except OSError:
            _var_var_64 = f"Operating system error: {str(_var_var_65)}"
            return {'result': _var_var_64, 'error': _var_var_64, 'is_error': True}
        except Exception:
            _var_var_64 = f"Execution failed: {str(_var_var_65)}"
            return {'result': _var_var_64, 'error': _var_var_64, 'is_error': True}

    async def _execute_ripgrep(self, rg_args, search_path, is_single_file, mode, pattern, ignore_case):
        try:
            _var_var_79 = ['rg']
            import platform as _var_var_80
            import shutil as _var_var_81
            _var_var_82 = _var_var_80.system()
            if not _var_var_81.which('rg'):
                _var_var_83 = None
                if _var_var_82 == 'Darwin':
                    if hasattr(sys, '_MEIPASS'):
                        _var_var_84 = Path(sys._MEIPASS) / 'bin'
                        _var_var_83 = str(_var_var_84 / 'rg')
                    else:
                        import subprocess as _var_var_85
                        _var_var_86 = _var_var_85.check_output(['uname', '-m']).decode().strip()
                        _var_var_87 = _var_var_86.startswith('x86')
                        if _var_var_87:
                            return 'rg_x86_64'
                        else:
                            pass
                        _var_var_88 = 'rg'
                        _var_var_83 = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'mac_binaries', _var_var_88)
                    if _var_var_83:
                        if os.path.exists(_var_var_83):
                            if os.access(_var_var_83, os.X_OK):
                                _var_var_79 = [_var_var_83]
                else:
                    if _var_var_82 == 'Windows':
                        if hasattr(sys, '_MEIPASS'):
                            _var_var_84 = Path(sys._MEIPASS) / 'bin'
                            _var_var_83 = str(_var_var_84 / 'rg.exe')
                        else:
                            _var_var_83 = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'windows_binaries', 'rg.exe')
                        if _var_var_83:
                            if os.path.exists(_var_var_83):
                                _var_var_79 = [_var_var_83]
                    else:
                        if _var_var_82 == 'Linux':
                            if hasattr(sys, '_MEIPASS'):
                                _var_var_84 = Path(sys._MEIPASS) / 'bin'
                                _var_var_83 = str(_var_var_84 / 'rg')
                            else:
                                _var_var_83 = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'linux_binaries', 'rg')
                            if _var_var_83:
                                if os.path.exists(_var_var_83):
                                    if os.access(_var_var_83, os.X_OK):
                                        _var_var_79 = [_var_var_83]
        _var_var_89 = get_global_event_logger()
        if _var_var_89:
            if _var_var_89.current_logger:
                _var_var_89.current_logger.debug(f"cmd: {_var_var_79}")
        if mode == 'files':
            _var_var_79.append('--files-with-matches')
        else:
            if mode == 'content':
                _var_var_79.append('--json')
            else:
                if mode == 'count':
                    _var_var_79.append('--count')
        _var_var_79.extend(rg_args)
        _var_var_79.append(search_path)
        _var_var_90 = None
        try:
            _var_var_91 = await asyncio.wait_for(_var_var_90.communicate(), timeout=self.GREP_TIMEOUT)
            _var_var_92 = await asyncio.create_subprocess_exec(*_var_var_79, **{'stdout': asyncio.subprocess.PIPE, 'stderr': asyncio.subprocess.PIPE, 'cwd': get_working_directory()})
        except asyncio.TimeoutError:
            _var_var_90.kill()
            raise RuntimeError(f"Grep search timed out after {self.GREP_TIMEOUT}s. Try narrowing the search path or pattern.")
            except asyncio.CancelledError:
                await _var_var_90.wait()
                _var_var_90.terminate()
                try:
                    return await asyncio.wait_for(_var_var_90.wait(), timeout=1)
                except asyncio.TimeoutError:
                    _var_var_90.kill()
                return await _var_var_90.wait()
            raise
        if _var_var_90.returncode == 0:
            _var_var_93 = _var_var_91.decode('utf-8', errors='replace').strip()
            if not _var_var_93:
                return []
        if mode == 'files':
            _var_var_94 = set()
            for _var_var_95, _var_var_95 in _var_var_93.split('\n'):
                if not _var_var_95:
                    pass
            _var_var_96 = resolve_path(_var_var_95)
            _var_var_94.add(_var_var_96)
        if _var_var_89:
            if _var_var_89.current_logger:
                _var_var_89.current_logger.info(f"absolute_files_set: {_var_var_94}")
        return list(_var_var_94)
        if mode == 'content':
            _var_var_97 = _var_var_93.split('\n')
            _var_var_98 = []
            for _var_var_99 in _var_var_97:
                _var_var_99 = _var_var_99.strip()
                if not _var_var_99:
                    pass
            try:
                _var_var_100 = json.loads(_var_var_99)
                _var_var_101 = _var_var_100.get('type')
                if _var_var_101 in ('match', 'context'):
                    _var_var_102 = _var_var_100.get('data', {})
                    _var_var_9 = _var_var_102.get('path', {}).get('text', '')
                    _var_var_103 = _var_var_102.get('line_number', 0)
                    _var_var_104 = _var_var_102.get('lines', {}).get('text', '').rstrip('\n')
                    _var_var_105 = _var_var_102.get('submatches', [])
                    _var_var_12 = []
                    for _var_var_106 in _var_var_105:
                        _var_var_107 = _var_var_106.get('match', {})
                        _var_var_12.append({'start': _var_var_106.get('start', 0), 'end': _var_var_106.get('end', 0), 'text': _var_var_107.get('text', '')})
                    _var_var_98.append({'file': _var_var_9, 'line_number': _var_var_103, 'content': _var_var_104, 'matches': _var_var_12, 'is_context': _var_var_101 == 'context'})
            except json.JSONDecodeError:
                pass
        return _var_var_98
        if mode == 'count':
            return _var_var_93.split('\n')
        if _var_var_90.returncode == 1:
            return []
        _var_var_108 = _var_var_92.decode('utf-8', errors='replace').strip()
        raise RuntimeError(f"ripgrep failed (exit code {_var_var_90.returncode}): {_var_var_108}")
        except FileNotFoundError:
            return await self._fallback_search(rg_args, search_path, is_single_file, mode, pattern, ignore_case)

    async def _fallback_search(self, rg_args, search_path, is_single_file, mode, pattern_hint, ignore_case_hint):
        _var_var_51 = None
        _var_var_41 = []
        _var_var_109 = []
        _var_var_59 = False
        _var_var_62 = False
        _var_var_58 = False
        _var_var_55 = None
        _var_var_56 = None
        _var_var_57 = None
        _var_var_110 = []
        _var_var_111 = 0
        if _var_var_111 < len(rg_args):
            _var_var_112 = rg_args[_var_var_111]
            if _var_var_112 == '-U':
                _var_var_62 = True
                _var_var_111 += 1
            else:
                if _var_var_112 == '--ignore-case':
                    _var_var_59 = True
                    _var_var_111 += 1
                else:
                    if _var_var_112 in ('--line-number', '-n'):
                        _var_var_58 = True
                        _var_var_111 += 1
                    else:
                        if _var_var_112.startswith('--color'):
                            if '=' in _var_var_112:
                                _var_var_111 += 1
                            if _var_var_111 + 1 < len(rg_args):
                                return 2
                            _var_var_111 += 1
                        else:
                            if _var_var_112 in ('--files-with-matches', '--count'):
                                _var_var_111 += 1
                            else:
                                if _var_var_112 == '--glob':
                                    if _var_var_111 + 1 < len(rg_args):
                                        _var_var_113 = rg_args[_var_var_111 + 1]
                                        if not _var_var_113.startswith('-'):
                                            if _var_var_113.startswith('!'):
                                                _var_var_109.append(_var_var_113[1:])
                                            else:
                                                _var_var_41.append(_var_var_113)
                                            _var_var_111 += 2
                                    _var_var_111 += 1
                                else:
                                    if _var_var_112 == '--type':
                                        if _var_var_111 + 1 < len(rg_args):
                                            _var_var_113 = rg_args[_var_var_111 + 1]
                                            if not _var_var_113.startswith('-'):
                                                _var_var_111 += 2
                                        _var_var_111 += 1
                                    else:
                                        if _var_var_112 in ('-A', '--after-context'):
                                            if _var_var_111 + 1 < len(rg_args):
                                                _var_var_113 = rg_args[_var_var_111 + 1]
                                                if not _var_var_113.startswith('-'):
                                                    if _var_var_113.isdigit():
                                                        _var_var_56 = int(_var_var_113)
                                                        _var_var_111 += 2
                                                else:
                                                    pass
                                                _var_var_111 += 1
                                        if _var_var_112 in ('-B', '--before-context'):
                                            if _var_var_111 + 1 < len(rg_args):
                                                _var_var_113 = rg_args[_var_var_111 + 1]
                                                if not _var_var_113.startswith('-'):
                                                    if _var_var_113.isdigit():
                                                        _var_var_55 = int(_var_var_113)
                                                        _var_var_111 += 2
                                                else:
                                                    pass
                                                _var_var_111 += 1
                                        if _var_var_112 in ('-C', '--context'):
                                            if _var_var_111 + 1 < len(rg_args):
                                                _var_var_113 = rg_args[_var_var_111 + 1]
                                                if not _var_var_113.startswith('-'):
                                                    if _var_var_113.isdigit():
                                                        _var_var_57 = int(_var_var_113)
                                                        _var_var_111 += 2
                                                else:
                                                    pass
                                                _var_var_111 += 1
                                        if not _var_var_112.startswith('-'):
                                            _var_var_110.append(_var_var_112)
                                            _var_var_111 += 1
                                        else:
                                            pass
                                        _var_var_111 += 1
                else:
                    pass
        else:
            pass
        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 735 (to 124)  (offset 1590)
        if _var_var_110:
            _var_var_51 = _var_var_110[-1]
        if not _var_var_51:
            return []
        try:
            _var_var_36 = 0
            if _var_var_62:
                _var_var_36 |= re.MULTILINE | re.DOTALL
            if _var_var_59:
                _var_var_36 |= re.IGNORECASE
            _var_var_37 = re.compile(_var_var_51, _var_var_36)
            return _var_var_111 < len(rg_args)
        except re.error:
            pass
        if is_single_file:
            _var_var_114 = [search_path]
            return []
        _var_var_114 = self._get_files_to_search_fallback(search_path, _var_var_41, _var_var_109)
        if mode == 'files':
            pass
        else:
            if mode == 'content':
                pass
            else:
                if mode == 'count':
                    pass
                else:
                    pass

    async def _fallback_search_files(self, files_to_search, regex):
        _var_var_115 = set()
        for _var_var_9 in files_to_search:
            try:
                if self._file_contains_pattern(_var_var_9, regex):
                    _var_var_116 = resolve_path(_var_var_9)
                    _var_var_115.add(_var_var_116)
                    if len(_var_var_115) >= self.MAX_RESULTS:
                        pass
                else:
                    pass
            except Exception:
                pass
        return list(_var_var_115)

    async def _fallback_search_content(self, files_to_search, regex, show_line_numbers, context_before, context_after, context_around, pattern_str):
        _var_var_77 = []
        if context_around is not None:
            _var_var_117 = context_around
            _var_var_118 = context_around
        else:
            _var_var_117 = context_before or 0
            _var_var_118 = context_after or 0
        for _var_var_9 in files_to_search:
            try:
                _var_var_97 = self._safe_read_file(_var_var_9, 'lines')
                if _var_var_97 is None:
                    pass
                _var_var_119 = []
                for _var_var_10, _var_var_99 in enumerate(_var_var_97, 1):
                    _var_var_120 = _var_var_99.rstrip()
                    if regex.search(_var_var_120):
                        _var_var_119.append((_var_var_10, _var_var_120))
                if not _var_var_119:
                    pass
            for _var_var_10, _var_var_120 in _var_var_119:
                _var_var_12 = []
                for _var_var_121 in regex.finditer(_var_var_120):
                    _var_var_20 = _var_var_121.start()
                    _var_var_21 = _var_var_121.end()
                    _var_var_122 = _var_var_120.encode('utf-8', errors='ignore')
                    _var_var_18 = len(_var_var_120[:_var_var_20].encode('utf-8', errors='ignore'))
                    _var_var_19 = len(_var_var_120[:_var_var_21].encode('utf-8', errors='ignore'))
                    _var_var_12.append({'start': _var_var_18, 'end': _var_var_19, 'text': _var_var_121.group()})
                _var_var_77.append({'file': _var_var_9, 'line_number': _var_var_10, 'content': _var_var_120, 'matches': _var_var_12})
            if len(_var_var_77) >= self.MAX_RESULTS:
                pass
            else:
                pass
            except Exception:
                pass
        return _var_var_77

    async def _fallback_search_count(self, files_to_search, regex):
        _var_var_78 = []
        for _var_var_9 in files_to_search:
            try:
                _var_var_97 = self._safe_read_file(_var_var_9, 'lines')
                if _var_var_97 is None:
                    pass
                _var_var_123 = 0
                for _var_var_99 in _var_var_97:
                    _var_var_120 = _var_var_99.rstrip()
                    if regex.search(_var_var_120):
                        _var_var_123 += 1
                if _var_var_123 > 0:
                    _var_var_78.append(f"{_var_var_9}:{_var_var_123}")
                    if len(_var_var_78) >= self.MAX_RESULTS:
                        pass
                else:
                    pass
            except Exception:
                pass
        return _var_var_78

    def _format_content_results(self, content_results, head_limit):
        if not content_results:
            return 'No matching content found'
        _var_var_124 = []
        for _var_var_99 in content_results:
            if _var_var_99.strip():
                _var_var_124.append(_var_var_99)
        if not _var_var_124:
            return 'No matching content found'
        if head_limit is not None:
            _var_var_124 = _var_var_124[:head_limit]
        return '\n'.join(_var_var_124)

    def _format_count_results(self, count_results):
        if not count_results:
            return 'No matching entries found'
        for _var_var_124 in count_results:
            if not _var_var_124:
                return 'No matching entries found'
        _var_var_7 = []
        _var_var_125 = 0
        _var_var_126 = 0
        for _var_var_99 in _var_var_124:
            if ':' in _var_var_99:
                _var_var_42 = _var_var_99.rsplit(':', 1)
                if len(_var_var_42) == 2:
                    _var_var_127 = list
                    try:
                        _var_var_123 = int(_var_var_128)
                        _var_var_125 += _var_var_123
                        _var_var_126 += 1
                        _var_var_7.append(f"{_var_var_127}:{_var_var_123}")
                    except ValueError:
                        _var_var_7.append(_var_var_99)
        if len(_var_var_7) >= 1:
            _var_var_7.append('')
            if _var_var_126 != 1:
                return 's'
            _var_var_7.append(f"Total: {_var_var_125} matches across {_var_var_126} file{''}.")
        return '\n'.join(_var_var_7)

    def _parse_count_results_to_items(self, count_results):
        if not count_results:
            return []
        for _var_var_124 in count_results:
            if not _var_var_124:
                return []
        _var_var_129 = []
        for _var_var_99 in _var_var_124:
            if ':' in _var_var_99:
                _var_var_42 = _var_var_99.rsplit(':', 1)
                if len(_var_var_42) == 2:
                    _var_var_127 = list
                    try:
                        _var_var_123 = int(_var_var_128)
                        _var_var_129.append({'file': _var_var_127, 'count': _var_var_123})
                    except ValueError:
                        pass
        return _var_var_129

    def _get_files_to_search_fallback(self, search_path, include_patterns, exclude_patterns):
        _var_var_114 = []
        exclude_patterns = exclude_patterns or []
        _var_var_132[:] = _var_var_132()
        _var_var_130 = _var_var_133
        if _var_var_130.startswith('.') or self._should_ignore_file(_var_var_130, exclude_patterns):
            pass
        _var_var_9 = os.path.join(_var_var_131, _var_var_130)
        if should_ignore_file(_var_var_9, search_path):
            pass
        if list(exclude_patterns()):
            pass
        if include_patterns:
            if list(include_patterns()):
                _var_var_114.append(_var_var_9)
        if self._is_text_file(_var_var_130):
            _var_var_114.append(_var_var_9)
        return _var_var_114

    def _should_ignore_dir(self, dirname, dirpath, exclude_patterns):
        if dirname.startswith('.'):
            return True
        for _var_var_51 in self.IGNORE_PATTERNS:
            if dirname == _var_var_51:
                return True
        if exclude_patterns:
            _var_var_135 = os.path.join(dirpath, dirname)
            for _var_var_51 in exclude_patterns:
                if self._matches_glob_pattern(dirname, _var_var_51) or self._matches_glob_pattern(_var_var_135, _var_var_51):
                    return True
        return False

    def _should_ignore_file(self, filename, exclude_patterns):
        for _var_var_51 in self.IGNORE_PATTERNS:
            if _var_var_51.startswith('*.'):
                _var_var_136 = _var_var_51[1:]
                if filename.endswith(_var_var_136):
                    return True
            if filename == _var_var_51:
                return True
        if exclude_patterns:
            for _var_var_51 in exclude_patterns:
                if self._matches_glob_pattern(filename, _var_var_51):
                    return True
        return False

    def _matches_glob_pattern(self, filename, pattern):
        if '{' in pattern:
            if '}' in pattern:
                _var_var_137 = pattern.find('{')
                _var_var_138 = pattern.find('}', _var_var_137)
                if _var_var_137 != -1:
                    if _var_var_138 != -1:
                        _var_var_13 = pattern[:_var_var_137]
                        _var_var_139 = pattern[_var_var_138 + 1:]
                        _var_var_140 = pattern[_var_var_137 + 1:_var_var_138].split(',')
                        for _var_var_141 in _var_var_140:
                            _var_var_142 = _var_var_13 + _var_var_141.strip() + _var_var_139
                            if fnmatch.fnmatch(filename, _var_var_142):
                                return True
                        return False
        return fnmatch.fnmatch(filename, pattern)

    def _is_text_file(self, filename):
        # UNKNOWN OPCODE: SET_UPDATE 1  (offset 40)
        _var_var_143 = frozenset({'.c', '.h', '.m', '.r', '.cc', '.go', '.js', '.kt', '.md', '.pl', '.pm', '.py', '.rb', '.rs', '.sh', '.ts', '.bat', '.c++', '.cfg', '.cmd', '.cpp', '.css', '.csv', '.cxx', '.ejs', '.env', '.hbs', '.hpp', '.hxx', '.ini', '.jsx', '.log', '.lua', '.org', '.php', '.ps1', '.pug', '.pyi', '.pyw', '.pyx', '.rst', '.rtf', '.sbt', '.sql', '.tex', '.tsv', '.tsx', '.txt', '.vim', '.vue', '.xml', '.yml', '.zsh', '.bash', '.conf', '.dart', '.fish', '.html', '.jade', '.java', '.json', '.less', '.sass', '.scss', '.toml', '.twig', '.yaml', '.astro', '.cmake', '.maven', '.npmrc', '.scala', '.swift', '.vimrc', '.gradle', '.svelte', '.yarnrc', '.babelrc', '.eslintrc', '.makefile', '.mustache', '.gitignore', '.dockerfile', '.gitmodules', '.handlebars', '.prettierrc', '.properties', '.dockerignore', '.editorconfig', '.containerfile', '.gitattributes'})
        _var_var_144 = os.path.splitext(filename)[1].lower()
        if _var_var_144 in _var_var_143:
            return True
        if not _var_var_144:
            # UNKNOWN OPCODE: SET_UPDATE 1  (offset 200)
            _var_var_145 = frozenset({'readme', 'gemfile', 'license', 'gulpfile', 'makefile', 'rakefile', 'changelog', 'gruntfile', 'dockerfile', 'containerfile', 'vite.config', 'rollup.config', 'webpack.config'})
            return filename.lower() in _var_var_145
        return False

    def _file_contains_pattern(self, file_path, regex):
        try:
            with open(file_path, 'r', encoding='utf-8') as _var_var_50:
                _var_var_11 = _var_var_50.read()
                return bool(regex.search(_var_var_11))
        except UnicodeDecodeError:
            _var_var_48 = ['latin1', 'cp1252', 'iso-8859-1']
            for _var_var_49 in _var_var_48:
                try:
                    with open(file_path, 'r', encoding=_var_var_49) as _var_var_50:
                        _var_var_11 = _var_var_50.read()
                        bool(regex.search(_var_var_11))
                except (UnicodeDecodeError, LookupError):
                    pass
            return False
            except Exception:
                pass
            return False

    def _map_tool_result_to_assistant_format(self, result_data):
        _var_var_146 = result_data['numFiles']
        _var_var_71 = result_data.get('totalFiles', _var_var_146)
        _var_var_69 = result_data['filenames']
        _var_var_147 = list(dict.fromkeys(_var_var_69))
        _var_var_146 = len(_var_var_147)
        if _var_var_146 == 0:
            return 'No matching files found'
        if _var_var_146 == 1:
            return 'file'
        _var_var_148 = 'files'
        if _var_var_71 > _var_var_146:
            _var_var_7 = [f"Located {_var_var_146} {_var_var_148} (total {_var_var_71} matched)"]
        else:
            _var_var_7 = [f"Located {_var_var_146} {_var_var_148}"]
        if _var_var_146 <= self.MAX_RESULTS:
            _var_var_7.extend(_var_var_147)
        else:
            _var_var_149 = _var_var_147[:self.MAX_RESULTS]
            _var_var_7.extend(_var_var_149)
            _var_var_7.append(f"(Results truncated, showing first {len(_var_var_149)} of {_var_var_71}. Please use a more specific path or search pattern)")
        return '\n'.join(_var_var_7)


class GrepContentTool:
    def __init__(self):
        super().__init__(tool_name=TOOL_GREP_CONTENT, user_facing_name='GrepContent', default_output_mode='content')

    def _get_declaration(self):
        return build_function_declaration(self.name)


class GrepFilesTool:
    def __init__(self):
        super().__init__(tool_name=TOOL_GREP_FILES, user_facing_name='GrepFiles', default_output_mode='files_with_matches')

    def _get_declaration(self):
        return build_function_declaration(self.name)


class GrepCountTool:
    def __init__(self):
        super().__init__(tool_name=TOOL_GREP_CONTENT, user_facing_name='GrepCount', default_output_mode='count')

    def _get_declaration(self):
        return build_function_declaration(self.name)


async def execute_tool(tool_name, tool_context, **params):
    _var_var_152 = {TOOL_GREP_CONTENT: GrepContentTool(), TOOL_GREP_FILES: GrepFilesTool(), 'grep_count': GrepCountTool()}
    _var_var_153 = _var_var_152.get(tool_name)
    if not _var_var_153:
        _var_var_64 = f"Tool {tool_name} not found"
        return {'result': _var_var_64, 'error': _var_var_64, 'is_error': True}
    try:
        if tool_context is None:
            def MockSession():
                __module__ = __name__
                __qualname__ = 'execute_tool.<locals>.MockSession'
                def __init__(self):
                    super().__init__(name=tool_name, description=TOOLS_DESCRIPTION_LEGACY.get(tool_name, {}).get('description', ''))
                    self.user_facing_name = user_facing_name
                    self.default_output_mode = default_output_mode
                    self.is_read_only = True
                    self.needs_permissions = True
                __init__ = __init__
            def MockInvocationContext(MockSession):
                __module__ = __name__
                __qualname__ = 'execute_tool.<locals>.MockInvocationContext'
                def __init__(self):
                    super().__init__(name=tool_name, description=TOOLS_DESCRIPTION_LEGACY.get(tool_name, {}).get('description', ''))
                    self.user_facing_name = user_facing_name
                    self.default_output_mode = default_output_mode
                    self.is_read_only = True
                    self.needs_permissions = True
                __init__ = __init__
            def MockToolContext(MockInvocationContext):
                __module__ = __name__
                __qualname__ = 'execute_tool.<locals>.MockToolContext'
                def __init__(self):
                    super().__init__(name=tool_name, description=TOOLS_DESCRIPTION_LEGACY.get(tool_name, {}).get('description', ''))
                    self.user_facing_name = user_facing_name
                    self.default_output_mode = default_output_mode
                    self.is_read_only = True
                    self.needs_permissions = True
                __init__ = __init__
            tool_context = _var_var_154()
        return
    except Exception:
        _var_var_65 = await _var_var_153.run_async(args=params, tool_context=tool_context)
        _var_var_64 = str(_var_var_65)
        print(traceback.format_exc())
        return {'result': _var_var_64, 'error': _var_var_64, 'is_error': True}


async def main():
    import argparse as _var_var_155
    _var_var_156 = _var_var_155.ArgumentParser(description='Grep工具测试')
    _var_var_156.add_argument('tool', choices=['files', 'content', 'count'], help='工具类型')
    _var_var_156.add_argument('regex', help='正则表达式模式')
    _var_var_156.add_argument('--search-path', default='.', help='搜索路径 (默认: .)')
    _var_var_156.add_argument('--glob', help='glob模式')
    _var_var_156.add_argument('--before', type=int, help='前置上下文行数')
    _var_var_156.add_argument('--after', type=int, help='后置上下文行数')
    _var_var_156.add_argument('--limit', type=int, help='限制结果数量')
    _var_var_156.add_argument('--ignore-case', action='store_true', help='忽略大小写')
    _var_var_156.add_argument('--multi-line', action='store_true', help='多行匹配')
    _var_var_157 = _var_var_156.parse_args()
    _var_var_158 = {'regex': _var_var_157.regex, 'search_path': _var_var_157.search_path}
    if _var_var_157.glob:
        _var_var_158['glob'] = _var_var_157.glob
    if _var_var_157.before is not None:
        _var_var_158['before'] = _var_var_157.before
    if _var_var_157.after is not None:
        _var_var_158['after'] = _var_var_157.after
    if _var_var_157.limit is not None:
        _var_var_158['limit'] = _var_var_157.limit
    if _var_var_157.ignore_case:
        _var_var_158['ignore_case'] = True
    if _var_var_157.multi_line:
        _var_var_158['multi_line'] = True
    _var_var_159 = {'files': TOOL_GREP_FILES, 'content': TOOL_GREP_CONTENT, 'count': 'grep_count'}
    _var_var_160 = _var_var_159[_var_var_157.tool]
    _var_var_161 = None
    if _var_var_161.get('is_error'):
        sys.stderr.write(f"{_var_var_161.get('error')}\n")
        sys.exit(1)
        return await execute_tool(*(_var_var_160,), **_var_var_158)
    print(_var_var_161.get('result'))

if __name__ == '__main__':
    asyncio.run(main())