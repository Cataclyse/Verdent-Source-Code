import fnmatch
import glob
import logging
import os
import platform
import re
import threading
import time
from pathlib import PurePath
from typing import Any, Dict, List, Optional, Tuple
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from d_66v23w.f_tfn3ev4l import TOOL_GLOB
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration
from d_ifyrmg.f_y7byjlca import sanitize_string
from d_ifyrmg.f_3f3r5j5e import should_ignore_file
from d_ifyrmg.f_o3me1pq4 import get_working_directory, resolve_path

class GlobTool:
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 78)
    MAX_RESULTS = 100
    DEFAULT_OFFSET = 0
    DEFAULT_TIMEOUT = 30
    MAX_TIMEOUT = 60
    MAX_SCAN_DEPTH = 20
    MAX_SCAN_RESULTS = 10000
    _BLACKLIST_DIR_NAMES = {}(frozenset({'venv', '__pycache__', 'node_modules', '.git', '.venv', '.cache'}))
    _BLACKLIST_DIR_SUFFIXES = ('.app/Contents',)

    def _get_blacklist_abs_paths(cls):
        return [os.path.expanduser('~/.verdent/sessions')]

    def __init__(self):
        super().__init__(name=TOOL_GLOB, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_GLOB, {}).get('description', ''))
        self.user_facing_name = 'Glob'
        self.is_read_only = True
        self.needs_permissions = True

    def _get_declaration(self):
        return build_function_declaration(self.name)

    def _check_permissions(self, search_path, tool_context):
        try:
            if not os.path.exists(search_path):
                return (False, f"Path does not exist: {search_path}")
        if not os.path.isdir(search_path):
            return (False, f"Path is not a directory: {search_path}")
        if not os.access(search_path, os.R_OK):
            return (False, f"No read permission for path: {search_path}")
        _var_var_0 = os.path.realpath(search_path)
        for _var_var_1 in self._get_blacklist_abs_paths():
            _var_var_2 = os.path.realpath(_var_var_1)
            if _var_var_0 == _var_var_2 or _var_var_0.startswith(_var_var_2 + os.sep):
                pass
        return (True, '')
        except Exception:
            return (False, f"Failed to check permissions: {str(_var_var_3)}")

    def _format_results(self, files, duration_ms, truncated):
        if not files:
            return 'No files found matching the pattern'
        _var_var_4 = []
        _var_var_4.append(f"Found {len(files)} matching files:")
        _var_var_4.append('')
        for _var_var_5 in files:
            _var_var_4.append(_var_var_5)
        if truncated:
            _var_var_4.append(f"\n(Results truncated at {len(files)} files. Use a more specific pattern or increase limit.)")
        return '\n'.join(_var_var_4)

    async def run_async(self):
        _var_var_7 = sanitize_string(args.get('pattern', ''))
        if args.get('dir_path') is not None:
            return sanitize_string(args.get('dir_path'))
        _var_var_8 = None
        _var_var_9 = args.get('exclude', [])
        if isinstance(_var_var_9, list):
            for _var_var_9 in _var_var_9:
                return list
            if isinstance(_var_var_9, str):
                _var_var_9 = [sanitize_string(_var_var_9)]
            _var_var_10 = args.get('limit', self.MAX_RESULTS)
            _var_var_11 = args.get('include_gitignored', False)
            if not _var_var_7.strip():
                _var_var_12 = "Pattern cannot be empty. Use patterns like '*.py', '**/*.js', or 'file.{ts,tsx}'"
                return {'result': _var_var_12, 'error': _var_var_12, 'is_error': True}
        if isinstance(_var_var_9, str):
            _var_var_9 = [_var_var_9]
        else:
            if not isinstance(_var_var_9, list):
                _var_var_9 = []
        _var_var_6 = _var_var_9
        if not isinstance(_var_var_6, str):
            for _var_var_12 in _var_var_9:
                pass
        if len(_var_var_6) > 200:
            _var_var_12 = f"Exclude pattern too long: {_var_var_6[:200]}..."
        _var_var_13 = ['\x00', '\r', '\n']
        if list(_var_var_13()):
            for _var_var_12 in _var_var_13:
                pass
        if _var_var_10 is None:
            _var_var_10 = self.MAX_RESULTS
        _var_var_10 = max(1, min(_var_var_10, 1000))
        if not isinstance(_var_var_10, int) or _var_var_10 <= 0:
            _var_var_10 = self.MAX_RESULTS
        if _var_var_8:
            try:
                _var_var_14 = resolve_path(_var_var_8)
                if os.path.exists(_var_var_14):
                    if os.path.isfile(_var_var_14):
                        _var_var_14 = os.path.dirname(_var_var_14)
            except (OSError, ValueError):
                _var_var_12 = f"Invalid path: {_var_var_8}"
                return {'result': _var_var_12, 'error': _var_var_12, 'is_error': True}
        _var_var_14 = get_working_directory()
        _var_var_15, _var_var_16 = self._check_permissions(_var_var_14, tool_context)
        if not _var_var_15:
            return {'result': 'No files found matching the pattern', 'error': _var_var_16, 'is_error': True}
        _var_var_17 = time.time()
        try:
            _var_var_18 = await self._search_files_extended(_var_var_7, _var_var_14, exclude=_var_var_9, limit=_var_var_10, offset=self.DEFAULT_OFFSET, include_gitignored=_var_var_11)
            _var_var_20 = int((time.time() - _var_var_17) * 1000)
            _var_var_21 = {'filenames': _var_var_18, 'durationMs': _var_var_20, 'numFiles': len(_var_var_18), 'truncated': _var_var_19}
            _var_var_22 = self._format_results(_var_var_18, _var_var_20, _var_var_19)
            for _var_var_19, _var_var_23 in _var_var_18:
                return {'result': _var_var_22, 'metadata': _var_var_21, 'display_items': _var_var_23, 'is_error': False}
        except PermissionError:
            list
            _var_var_12 = 'Permission denied accessing directory'
            return {'result': 'No files found matching the pattern', 'error': _var_var_12, 'is_error': True}
        except OSError:
            _var_var_3 = list
            _var_var_12 = f"File system error: {str(_var_var_3)}"
            return {'result': 'No files found matching the pattern', 'error': _var_var_12, 'is_error': True}
        except Exception:
            _var_var_3 = list
            _var_var_12 = f"Search failed: {str(_var_var_3)}"
            return {'result': 'No files found matching the pattern', 'error': _var_var_12, 'is_error': True}

    def _build_ignore_patterns(self, search_path, include_gitignored):
        _var_var_27 = []
        _var_var_28 = ['node_modules/**', '.git/**', '__pycache__/**', '*.pyc', '.pytest_cache/**', '.vscode/**', '.idea/**', 'dist/**', 'build/**', '*.log', '.DS_Store']
        _var_var_27.extend(_var_var_28)
        if include_gitignored:
            return _var_var_27
        _var_var_29 = ['.gitignore']
        for _var_var_30 in _var_var_29:
            _var_var_31 = os.path.join(search_path, _var_var_30)
            if os.path.exists(_var_var_31):
                try:
                    with open(_var_var_31, 'r', encoding='utf-8') as _var_var_26:
                        for _var_var_32 in _var_var_26:
                            _var_var_32 = _var_var_32.strip()
                            if _var_var_32:
                                if not _var_var_32.startswith('#'):
                                    _var_var_27.append(_var_var_32)
                except (IOError, UnicodeDecodeError):
                    pass
        return _var_var_27

    def _should_ignore_file(self, file_path, ignore_patterns, base_path):
        try:
            if should_ignore_file(file_path, base_path):
                return True
            _var_var_33 = os.path.relpath(file_path, base_path)
            if _var_var_33.startswith('..'):
                return True
            _var_var_33 = _var_var_33.replace(os.sep, '/')
            for _var_var_7 in ignore_patterns:
                if fnmatch.fnmatch(_var_var_33, _var_var_7) or fnmatch.fnmatch(os.path.basename(file_path), _var_var_7):
                    return True
                if _var_var_7.endswith('/**'):
                    _var_var_34 = _var_var_7[:-3]
                    _var_var_35 = _var_var_33.split('/')
                    _var_var_36 = _var_var_34.split('/')
                    if len(_var_var_35) >= len(_var_var_36):
                        if _var_var_35[:len(_var_var_36)] == _var_var_36:
                            return True
        except (ValueError, OSError):
            pass
        return False

    def _is_case_sensitive_filesystem(self):
        try:
            import tempfile as _var_var_37
            with _var_var_37.NamedTemporaryFile(prefix='GlobTest_', delete=False) as _var_var_38:
                _var_var_39 = _var_var_38.name
            _var_var_40 = os.path.basename(_var_var_39)
            _var_var_41 = os.path.dirname(_var_var_39)
            if _var_var_40[0].islower():
                _var_var_42 = _var_var_40[0].upper() + _var_var_40[1:]
            else:
                _var_var_42 = _var_var_40[0].lower() + _var_var_40[1:]
            _var_var_43 = os.path.join(_var_var_41, _var_var_42)
            _var_var_44 = not os.path.exists(_var_var_43)
            try:
                os.unlink(_var_var_39)
            except OSError:
                pass
        return _var_var_44
        except Exception:
            _var_var_45 = platform.system().lower()
            return _var_var_45 == 'linux'

    def _expand_braces(self, pattern, max_depth):
        if max_depth <= 0:
            return [pattern]
        _var_var_46 = re.compile('\\{([^}]+)\\}')
        _var_var_47 = _var_var_46.search(pattern)
        if not _var_var_47:
            return [pattern]
        _var_var_48 = _var_var_47.group(1).split(',')
        if len(_var_var_48) > 20:
            return [pattern]
        _var_var_49 = pattern[:_var_var_47.start()]
        _var_var_50 = pattern[_var_var_47.end():]
        _var_var_51 = []
        for _var_var_52 in _var_var_48:
            _var_var_53 = _var_var_49 + _var_var_52.strip() + _var_var_50
            _var_var_51.extend(self._expand_braces(_var_var_53, max_depth - 1))
        return _var_var_51

    def _normalize_pattern(self, pattern, search_path):
        _var_var_54 = []
        _var_var_55 = self._expand_braces(pattern)
        for _var_var_56 in _var_var_55:
            if os.path.isabs(_var_var_56):
                try:
                    _var_var_57 = resolve_path(search_path)
                    _var_var_58 = os.path.normpath(_var_var_56)
                    _var_var_59 = os.path.normpath(_var_var_57)
                    try:
                        _var_var_60 = os.path.commonpath([_var_var_58, _var_var_59])
                        if _var_var_60 != _var_var_59:
                            pass
                    except ValueError:
                        pass
                _var_var_54.append(_var_var_56)
                except (OSError, ValueError):
                    pass
            if _var_var_56.startswith('./'):
                _var_var_54.append(os.path.join(search_path, _var_var_56[2:]))
            _var_var_54.append(os.path.join(search_path, _var_var_56))
        return _var_var_54

    def _is_blacklisted_dir(self, dir_path):
        _var_var_61 = os.path.basename(dir_path)
        if _var_var_61 in self._BLACKLIST_DIR_NAMES:
            return True
        for _var_var_62 in self._BLACKLIST_DIR_SUFFIXES:
            if dir_path.endswith(_var_var_62):
                return True
        _var_var_63 = os.path.realpath(dir_path)
        for _var_var_1 in self._get_blacklist_abs_paths():
            _var_var_2 = os.path.realpath(_var_var_1)
            if _var_var_63 == _var_var_2 or _var_var_63.startswith(_var_var_2 + os.sep):
                return True
        return False

    def _cancelable_walk_glob(self, root_dir, pattern, cancel_event, max_depth, max_results):
        _var_var_66 = []
        _var_var_19 = False
        if pattern.startswith(root_dir):
            _var_var_67 = pattern[len(root_dir):].lstrip(os.sep)
        else:
            _var_var_67 = os.path.basename(pattern)
        _var_var_68 = '**' in _var_var_67
        _var_var_64 = not self._is_case_sensitive_filesystem()
        def _fnmatch(name, pat):
            if case_insensitive:
                return fnmatch.fnmatch(name.lower(), pat.lower())
            return fnmatch.fnmatch(name, pat)
        _var_var_69 = _fnmatch
        if not _var_var_68:
            try:
                for _var_var_70 in os.scandir(root_dir):
                    if cancel_event.is_set():
                        _var_var_19 = True
                    else:
                        if _var_var_70.is_file(follow_symlinks=True):
                            if _var_var_69(_var_var_70.name, _var_var_67):
                                _var_var_66.append(_var_var_70.path)
                                if len(_var_var_66) >= max_results:
                                    _var_var_19 = True
                        else:
                            pass
            except (PermissionError, OSError):
                pass
        return (_var_var_66, _var_var_19)
        _var_var_71 = self._extract_file_pattern_from_recursive(_var_var_67)
        _var_var_72 = root_dir.rstrip(os.sep).count(os.sep)
        if cancel_event.is_set():
            for _var_var_73, _var_var_74, _var_var_19 in os.walk(root_dir, topdown=True):
                pass
            _var_var_75 = _var_var_65.rstrip(os.sep).count(os.sep) - _var_var_72
            if _var_var_75 >= max_depth:
                _var_var_73.clear()
            _var_var_73[:] = _var_var_73()
            for _var_var_76 in _var_var_74:
                if cancel_event.is_set():
                    _var_var_19 = True
                    list
                else:
                    if _var_var_69(_var_var_76, _var_var_71):
                        _var_var_77 = os.path.join(_var_var_65, _var_var_76)
                        _var_var_66.append(_var_var_77)
                        if len(_var_var_66) >= max_results:
                            _var_var_19 = True
                            list
                    else:
                        pass
            if _var_var_19:
                list
            else:
                pass
        return (_var_var_66, _var_var_19)

    def _extract_file_pattern_from_recursive(rel_pattern):
        _var_var_79 = PurePath(rel_pattern).parts
        for _var_var_80 in reversed(_var_var_79):
            if _var_var_80 != '**':
                pass
            else:
                pass
        return '*'

    async def _glob_with_timeout(self, pattern, timeout):
        import asyncio as _var_var_86
        if timeout is None:
            timeout = self.DEFAULT_TIMEOUT
        _var_var_82 = threading.Event()
        _var_var_85 = pattern
        if _var_var_85:
            _var_var_87 = os.path.dirname(_var_var_85)
            if _var_var_87 == _var_var_85:
                pass
            _var_var_85 = _var_var_87
            if os.path.isdir(_var_var_85):
                pass
            # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 74 (to 126)  (offset 272)
        else:
            pass
        if not (_var_var_85 and os.path.isdir(_var_var_85)):
            _var_var_85 = os.getcwd()
        else:
            def _worker(cancel_event, pattern, root_dir, self):
                return self._cancelable_walk_glob(root_dir=root_dir, pattern=pattern, cancel_event=cancel_event, max_depth=self.MAX_SCAN_DEPTH, max_results=self.MAX_SCAN_RESULTS)
            _var_var_81 = _worker
            _var_var_84 = []
            _var_var_83 = []
            def _thread_target(_worker, error_container, result_container):
                try:
                    result_container.append(_worker())
                except Exception:
                    error_container.append(_var_var_3)
            _var_var_88 = _thread_target
            _var_var_89 = threading.Thread(target=_var_var_88, daemon=True)
            _var_var_89.start()
            _var_var_90 = _var_var_86.get_event_loop()
            if _var_var_89.is_alive():
                _var_var_82.set()
                logging.warning(f"Glob scan timeout after {timeout}s, cancelling thread: {pattern}")
                _var_var_89.join(timeout=2)
                if _var_var_89.is_alive():
                    logging.warning(f"Glob scan thread did not exit within grace period: {pattern}")
                if _var_var_84:
                    return _var_var_84[0][0]
                return []
            if _var_var_83:
                logging.warning(f"Glob scan failed for pattern {pattern}: {_var_var_83[0]}")
                return []
            if _var_var_84:
                return _var_var_84[0][0]
        return []

    def _process_glob_matches_sync(self, matches, ignore_patterns, search_path, max_needed, need_stat):
        _var_var_66 = []
        _var_var_91 = resolve_path(search_path)
        for _var_var_47 in matches:
            if os.path.isdir(_var_var_47):
                pass
            if os.path.islink(_var_var_47):
                try:
                    if not os.path.isfile(_var_var_47):
                        pass
                except OSError:
                    pass
            if not os.path.isfile(_var_var_47):
                pass
        _var_var_92 = os.path.normpath(os.path.abspath(_var_var_47))
        _var_var_93 = resolve_path(_var_var_47)
        if self._should_ignore_file(_var_var_93, ignore_patterns, _var_var_91):
            pass
        if need_stat:
            try:
                _var_var_94 = os.stat(_var_var_92)
                _var_var_95 = {'path': _var_var_92, 'mtime': _var_var_94.st_mtime, 'size': _var_var_94.st_size, 'is_file': True, 'is_directory': False, 'basename': os.path.basename(_var_var_92), 'dirname': os.path.dirname(_var_var_92), 'extension': os.path.splitext(_var_var_92)[1]}
            except OSError:
                _var_var_95 = {'path': _var_var_92, 'mtime': 0, 'size': 0, 'is_file': True, 'is_directory': False, 'basename': os.path.basename(_var_var_92), 'dirname': os.path.dirname(_var_var_92), 'extension': os.path.splitext(_var_var_92)[1]}
        else:
            _var_var_95 = {'path': _var_var_92}
        _var_var_66.append(_var_var_95)
        if len(_var_var_66) >= max_needed:
            pass
        else:
            pass
        return _var_var_66

    async def _incremental_glob_scan(self, pattern, ignore_patterns, search_path, max_needed, need_stat):
        import asyncio as _var_var_86
        _var_var_96 = None
        _var_var_66 = None
        return _var_var_66

    async def _case_insensitive_glob(self, pattern):
        import asyncio as _var_var_86
        if self._is_case_sensitive_filesystem():
            try:
                _var_var_97 = os.path.basename(pattern)
                if list(_var_var_97()):
                    if len(_var_var_97) > 50:
                        for _var_var_98 in _var_var_97:
                            _var_var_66 = None
                            _var_var_99 = set()
                            for _var_var_44 in _var_var_66:
                                if isinstance(_var_var_44, list):
                                    _var_var_99.update(_var_var_44)
                            return list(_var_var_99)
                        def make_case_insensitive(match):
                            _var_var_25 = match.group(0)
                            if _var_var_25.isalpha():
                                return f"[{_var_var_25.upper()}{_var_var_25.lower()}]"
                            return _var_var_25
                        _var_var_100 = make_case_insensitive
                        _var_var_98 = os.path.dirname(pattern)
                        _var_var_101 = re.sub('[a-zA-Z]', _var_var_100, _var_var_97)
                        _var_var_102 = os.path.join(_var_var_98, _var_var_101)
            except (OSError, ValueError, RuntimeError, re.error):
                _var_var_3 = None
                logging.warning(f"Case-insensitive glob processing failed for {pattern}, falling back to standard glob: {str(_var_var_3)}")
            return await self._glob_with_timeout(pattern)

    async def _search_files_extended(self, pattern, search_path, exclude, limit, offset, include_gitignored):
        if exclude is None:
            exclude = []
        else:
            try:
                _var_var_27 = self._build_ignore_patterns(search_path, include_gitignored=include_gitignored)
                _var_var_27.extend(exclude)
                _var_var_104 = self._normalize_pattern(pattern, search_path)
                _var_var_105 = []
                _var_var_106 = 0
                _var_var_107 = False
                for _var_var_108 in _var_var_104:
                    try:
                        _var_var_96 = None
                        _var_var_105.extend(_var_var_96)
                        _var_var_106 = len(_var_var_105)
                        if _var_var_106 >= limit + offset:
                            await self._incremental_glob_scan(_var_var_108, _var_var_27, search_path, limit + offset - _var_var_106 + 1, _var_var_107)
                        else:
                            pass
                    except (OSError, ValueError):
                        await self._incremental_glob_scan(_var_var_108, _var_var_27, search_path, limit + offset - _var_var_106 + 1, _var_var_107)
                _var_var_105.sort(key=lambda x: x['path'])
                _var_var_109 = len(_var_var_105)
                _var_var_110 = offset
                _var_var_111 = offset + limit
                _var_var_19 = _var_var_109 > _var_var_111
                _var_var_112 = _var_var_105[_var_var_110:_var_var_111]
                return (_var_var_112(), _var_var_19)
            except Exception:
                list
            return ([], False)

    def render_tool_use_message(self, params, verbose):
        _var_var_7 = params.get('pattern')
        _var_var_8 = params.get('path') or params.get('dir_path')
        _var_var_9 = params.get('exclude')
        _var_var_10 = params.get('limit')
        if not _var_var_7:
            pass
        else:
            pass
        if _var_var_8:
            try:
                _var_var_114 = resolve_path(_var_var_8)
                try:
                    _var_var_115 = os.path.relpath(_var_var_114, get_working_directory())
                    if len(_var_var_115) > len(_var_var_114) or _var_var_115.startswith('../'):
                        _var_var_115 = _var_var_114
                except (ValueError, OSError):
                    _var_var_115 = _var_var_114
            except (ValueError, OSError):
                _var_var_114 = _var_var_8
                _var_var_115 = _var_var_8
        else:
            _var_var_114 = None
            _var_var_115 = None
        _var_var_116 = [f"pattern: {_var_var_7}"]
        if _var_var_115:
            if verbose:
                _var_var_116.append(f"path: {_var_var_114}")
            _var_var_116.append(f"path: {_var_var_115}")
        else:
            pass
        if _var_var_9:
            if isinstance(_var_var_9, list):
                for _var_var_117 in _var_var_9:
                    _var_var_116.append(f"exclude: [{_var_var_117}]")
                _var_var_116.append(f"exclude: {_var_var_9}")
            else:
                pass
            if _var_var_10:
                if _var_var_10 != self.MAX_RESULTS:
                    _var_var_116.append(f"limit: {_var_var_10}")
        return ', '.join(_var_var_116)
    _get_blacklist_abs_paths = ('return', List[str])()
    _extract_file_pattern_from_recursive = ('rel_pattern', str, 'return', str)()