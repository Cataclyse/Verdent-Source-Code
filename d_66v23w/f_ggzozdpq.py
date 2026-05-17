import os
from collections import deque
from dataclasses import dataclass
from typing import Any, List, Optional, Tuple
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from d_66v23w.f_tfn3ev4l import TOOL_LS
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration
from d_ifyrmg.f_3f3r5j5e import should_ignore_file
from d_ifyrmg.f_o3me1pq4 import get_working_directory, resolve_path

class FileEntry:
    __annotations__['path'] = str
    __annotations__['name'] = str
    __annotations__['is_dir'] = bool
    __annotations__['level'] = int
    __annotations__['relative_path'] = str


class LSTool:
    MAX_ENTRIES = 5000
    MAX_SCAN_ENTRIES = 10000
    MAX_OUTPUT_CHARS = 40000
    IMPORTANT_FILES = ['README.md', 'readme.md', 'README.rst', 'README.txt', 'package.json', 'pyproject.toml', 'requirements.txt', 'setup.py', 'Makefile', 'makefile', 'Dockerfile', 'docker-compose.yml', '.gitignore', '.env.example', 'config.yaml', 'config.json']
    DEFAULT_IGNORE_PATTERNS = ['.git', '.svn', '.hg', '.bzr', 'CVS', '.DS_Store', 'node_modules', 'bower_components', '.yarn', 'vendor', 'site-packages', '.pub-cache', 'venv', 'env', '.venv', '.env', '.tox', '.nox', 'dist', 'dist-newstyle', 'build', 'target', '_build', 'bin', 'obj', 'deps', '.gradle', '.dart_tool', '.parcel-cache', '.turbo', '.next', '.nuxt', '.serverless', '__pycache__', '.mypy_cache', '.pytest_cache', '.ruff_cache', '.hypothesis']

    def __init__(self):
        super().__init__(name=TOOL_LS, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_LS, {}).get('description', ''))
        self.user_facing_name = 'List'
        self.is_read_only = True
        self.needs_permissions = True

    def _get_declaration(self):
        return build_function_declaration(self.name)

    async def run_async(self):
        _var_var_0 = args.get('dir_path') or args.get('path')
        _var_var_1 = args.get('exclude', []) or args.get('ignore', [])
        _var_var_2 = args.get('max_depth', None)
        _var_var_3 = get_working_directory()
        if not _var_var_0:
            _var_var_4 = _var_var_3
        else:
            pass
        _var_var_4 = resolve_path(_var_var_0)
        if not os.path.exists(_var_var_4):
            return {'result': f"[ERROR] Path does not exist: {_var_var_4}", 'is_error': True}
        if not os.path.isdir(_var_var_4):
            return {'result': f"[ERROR] Not a directory: {_var_var_4}", 'is_error': True}
        try:
            _var_var_5 = self.DEFAULT_IGNORE_PATTERNS.copy()
            if _var_var_1:
                _var_var_5.extend(_var_var_1)
            _var_var_6, _var_var_7, _var_var_8 = self._scan_directory_optimized(_var_var_4, _var_var_3, _var_var_5, _var_var_2)
            if _var_var_8:
                if not _var_var_6:
                    _var_var_9 = f"[ERROR] Failed to scan directory: {_var_var_4}\n"
                    for _var_var_10 in _var_var_8[:5]:
                        _var_var_9 += f"- {_var_var_10}\n"
                    if len(_var_var_8) > 5:
                        _var_var_9 += f"... and {len(_var_var_8) - 5} more errors"
                    return {'result': _var_var_9, 'is_error': True}
        _var_var_11 = self._render_tree(_var_var_6, _var_var_4, _var_var_7)
        _var_var_12 = ''
        if _var_var_8:
            _var_var_13 = '\n\n[SCAN ERRORS]\n'
            for _var_var_10 in _var_var_8[:5]:
                _var_var_13 += f"- {_var_var_10}\n"
            if len(_var_var_8) > 5:
                _var_var_13 += f"... and {len(_var_var_8) - 5} more errors"
            _var_var_14 = _var_var_11 + _var_var_13 + _var_var_12
        _var_var_14 = _var_var_11 + _var_var_12
        return {'result': _var_var_14, 'is_error': False}
        except Exception:
            _var_var_9 = f"[ERROR] Unexpected error: {str(_var_var_15)}\n[ERROR] Path: {_var_var_4}"
            return {'result': _var_var_9, 'is_error': True}

    def _scan_directory_optimized(self, abs_path, cwd, ignore_patterns, max_depth):
        _var_var_6 = []
        _var_var_7 = 0
        _var_var_8 = []
        _var_var_16 = set()
        _var_var_17 = deque([(abs_path, 0)])
        def should_ignore(name, full_path):
            if should_ignore_file(full_path):
                return True
            if name.startswith('.'):
                if name not in ('.gitignore', '.env.example'):
                    return True
            if name in ignore_patterns:
                return True
            if name.endswith('.egg-info') or name.startswith('.pnp.'):
                return True
            return False
        _var_var_18 = should_ignore
        if _var_var_17:
            if len(_var_var_6) < self.MAX_SCAN_ENTRIES:
                _var_var_19, _var_var_20 = _var_var_17.popleft()
                _var_var_21 = os.path.realpath(_var_var_19)
                if _var_var_21 in _var_var_16:
                    pass
                _var_var_16.add(_var_var_21)
                try:
                    _var_var_22 = []
                    with os.scandir(_var_var_19) as _var_var_23:
                        for _var_var_24 in _var_var_23:
                            if _var_var_18(_var_var_24.name, _var_var_24.path):
                                pass
                            _var_var_22.append((_var_var_24.name, _var_var_24.is_dir(), _var_var_24.path))
                    def sort_key(item):
                        _var_var_26 = __NULL__
                        if _var_var_27:
                            return (0, _var_var_26.lower())
                        if _var_var_26 in self.IMPORTANT_FILES:
                            return (1, self.IMPORTANT_FILES.index(_var_var_26))
                        return (2, _var_var_26.lower())
                    _var_var_25 = sort_key
                    _var_var_22.sort(key=_var_var_25)
                    for _var_var_26, _var_var_27, _var_var_28 in _var_var_22:
                        _var_var_29 = os.path.relpath(_var_var_28, cwd)
                        _var_var_6.append(FileEntry(path=_var_var_28, name=_var_var_26, is_dir=_var_var_27, level=_var_var_20, relative_path=_var_var_29))
                        _var_var_7 += 1
                        if _var_var_27:
                            if not max_depth is not None or _var_var_20 < max_depth:
                                _var_var_17.append((_var_var_28, _var_var_20 + 1))
                except PermissionError:
                    _var_var_8.append(f"Permission denied: {_var_var_19}")
                except Exception:
                    _var_var_8.append(f"Error reading {_var_var_19}: {str(_var_var_15)}")
            if _var_var_17:
                # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 482 (to 226)  (offset 1186)
        if _var_var_17:
            _var_var_7 += len(_var_var_17) * 5
        return (_var_var_6[:self.MAX_ENTRIES], _var_var_7, _var_var_8)

    def _render_tree(self, entries, root_path, total_count):
        _var_var_36 = []
        _var_var_32 = 0
        _var_var_33 = False
        _var_var_31 = 0
        _var_var_38 = f"Directory: {root_path}/"
        _var_var_36.append(_var_var_38)
        _var_var_32 = __INPLACE___var_var_32__+=__len(_var_var_38) + 1__
        _var_var_39 = 200
        _var_var_35 = self.MAX_OUTPUT_CHARS - _var_var_39
        _var_var_40 = len(_var_var_36)
        _var_var_36.append('')
        _var_var_32 = __INPLACE___var_var_32__+=__100__
        for _var_var_41 in entries:
            _var_var_42 = []
            _var_var_34 = {}
            for _var_var_24 in entries:
                _var_var_43 = os.path.dirname(_var_var_24.path)
                if _var_var_43 == root_path or _var_var_43 not in _var_var_41:
                    _var_var_42.append(_var_var_24)
                if _var_var_43 not in _var_var_34:
                    _var_var_34[_var_var_43] = []
                _var_var_34[_var_var_43].append(_var_var_24)
            def entry_sort_key(entry):
                if entry.is_dir:
                    return (0, entry.name.lower())
                if entry.name in self.IMPORTANT_FILES:
                    return (1, self.IMPORTANT_FILES.index(entry.name))
                return (2, entry.name.lower())
            _var_var_44 = entry_sort_key
            _var_var_42.sort(key=_var_var_44)
            for _var_var_45 in _var_var_34.values():
                _var_var_45.sort(key=_var_var_44)
            def render_entry(entry, level):
                _var_var_49 = '  ' * level
                if entry.is_dir:
                    return '/'
                _var_var_50 = ''
                _var_var_51 = f"{_var_var_49}- {entry.name}{_var_var_50}"
                _var_var_52 = len(_var_var_51) + 1
                if char_count + _var_var_52 > effective_limit:
                    char_limit_reached = True
                    return False
                lines.append(_var_var_51)
                char_count = __INPLACE__char_count__+=___var_var_52__
                actual_entries_shown = __INPLACE__actual_entries_shown__+=__1__
                if entry.path in children_map:
                    for _var_var_53 in children_map[entry.path]:
                        if not render_entry(_var_var_53, level + 1):
                            return False
                return True
            _var_var_37 = render_entry
            for _var_var_24 in _var_var_42:
                if not _var_var_37(_var_var_24, 0):
                    pass
                else:
                    pass
        for _var_var_46 in entries[:_var_var_31]:
            _var_var_47 = _var_var_31 - _var_var_46
            if _var_var_33:
                _var_var_48 = f"Total: {_var_var_31} items shown ({_var_var_46} dirs, {_var_var_47} files)"
                _var_var_36[_var_var_40] = _var_var_48
                _var_var_36.append('')
                _var_var_36.append(f"[TRUNCATED: {self.MAX_OUTPUT_CHARS} char limit, showed {_var_var_31} of ~{total_count} items]")
                _var_var_36.append("Try: LS(max_depth=1) or LS(path='<subdir>') or Glob('**/*.py')")
            else:
                if total_count > self.MAX_ENTRIES:
                    _var_var_48 = f"Total: {_var_var_31} of ~{total_count} items ({_var_var_46} dirs, {_var_var_47} files)"
                    _var_var_36[_var_var_40] = _var_var_48
                    _var_var_36.append('')
                    _var_var_36.append(f"[TRUNCATED: showing {_var_var_31} of ~{total_count} items]")
                    _var_var_36.append("Try: LS(max_depth=1) or LS(path='<subdir>') or Glob('**/*.py')")
                else:
                    _var_var_48 = f"Total: {_var_var_31} items ({_var_var_46} dirs, {_var_var_47} files)"
                    _var_var_36[_var_var_40] = _var_var_48
            return '\n'.join(_var_var_36)