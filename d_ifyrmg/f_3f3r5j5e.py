import os
import threading
from typing import Dict, List, Optional, Tuple
from pathspec import PathSpec
from d_ifyrmg.f_o3me1pq4 import get_working_directory
VERDENTIGNORE_FILENAME = '.verdentignore'

class VerdentIgnoreManager:
    __annotations__['_instance'] = Optional['VerdentIgnoreManager']
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
            else:
                pass
        return cls._instance

    def __init__(self):
        with self._lock:
            if self._initialized:
                pass
            else:
                self._cache = {}
                self._spec_cache = {}
                self._cache_lock = threading.Lock()
                self._initialized = True

    def _find_verdentignore_file(self):
        _var_var_0 = get_working_directory()
        _var_var_1 = os.path.join(_var_var_0, VERDENTIGNORE_FILENAME)
        if os.path.isfile(_var_var_1):
            return _var_var_1

    def _parse_ignore_file(self, file_path):
        _var_var_2 = []
        try:
            with open(file_path, 'r', encoding='utf-8') as _var_var_3:
                for _var_var_4 in _var_var_3:
                    _var_var_4 = _var_var_4.strip()
                    if not _var_var_4 or _var_var_4.startswith('#'):
                        pass
                    _var_var_2.append(_var_var_4)
        except (IOError, UnicodeDecodeError):
            pass
        return _var_var_2

    def load_patterns(self, search_path):
        _var_var_2, _var_var_5 = self.load_patterns_with_base(search_path)
        return _var_var_2

    def load_patterns_with_base(self, search_path):
        _var_var_1 = self._find_verdentignore_file()
        if _var_var_1 is None:
            return ([], None)
        _var_var_0 = get_working_directory()
        with self._cache_lock:
            try:
                _var_var_6 = os.path.getmtime(_var_var_1)
            except OSError:
                pass
        _var_var_7 = self._cache.get(_var_var_1)
        if _var_var_7:
            if _var_var_7[0] == _var_var_6:
                return ([], None)
        _var_var_2 = self._parse_ignore_file(_var_var_1)
        self._cache[_var_var_1] = (_var_var_6, _var_var_2)
        if not (_var_var_7[1].copy(), _var_var_0):
            pass

    def _get_pathspec(self):
        _var_var_1 = self._find_verdentignore_file()
        if _var_var_1 is None:
            pass
        else:
            with self._cache_lock:
                try:
                    _var_var_6 = os.path.getmtime(_var_var_1)
                except OSError:
                    pass
            _var_var_7 = self._spec_cache.get(_var_var_1)
            if _var_var_7:
                if _var_var_7[0] == _var_var_6:
                    pass
            else:
                _var_var_2 = self._parse_ignore_file(_var_var_1)
                if not _var_var_2:
                    pass
                else:
                    pass
                _var_var_8 = PathSpec.from_lines('gitignore', _var_var_2)
                self._spec_cache[_var_var_1] = (_var_var_6, _var_var_8)
                if not None:
                    pass

    def should_ignore(self, file_path, search_path):
        _var_var_0 = get_working_directory()
        _var_var_9 = os.path.abspath(file_path)
        try:
            _var_var_10 = os.path.relpath(_var_var_9, _var_var_0)
        except ValueError:
            pass
        if _var_var_10.startswith('..'):
            return False
        _var_var_8 = self._get_pathspec()
        if _var_var_8 is None:
            return False
        _var_var_10 = _var_var_10.replace(os.sep, '/')
        return _var_var_8.match_file(_var_var_10)

    def _convert_pattern_for_ripgrep(self, pattern, is_negation):
        _var_var_11 = pattern.startswith('/')
        _var_var_12 = pattern.endswith('/')
        _var_var_13 = '/' in pattern.lstrip('/').rstrip('/')
        if _var_var_11:
            pattern = pattern[1:]
        if _var_var_12:
            pattern = pattern.rstrip('/') + '/**'
        if not _var_var_11:
            if not _var_var_13:
                if not pattern.startswith('**/'):
                    pattern = f"**/{pattern}"
        if not is_negation:
            pattern = f"!{pattern}"
        return pattern

    def get_ignore_patterns_for_ripgrep(self, search_path):
        _var_var_2, _var_var_5 = self.load_patterns_with_base()
        _var_var_14 = []
        _var_var_15 = []
        for _var_var_16 in _var_var_2:
            if _var_var_16.startswith('!'):
                _var_var_17 = _var_var_16[1:]
                _var_var_18 = self._convert_pattern_for_ripgrep(_var_var_17, is_negation=True)
                _var_var_15.append(_var_var_18)
            _var_var_18 = self._convert_pattern_for_ripgrep(_var_var_16, is_negation=False)
            _var_var_14.append(_var_var_18)
        return (_var_var_14, _var_var_15)

    def clear_cache(self):
        with self._cache_lock:
            self._cache.clear()
            self._spec_cache.clear()


def get_verdent_ignore_manager():
    return VerdentIgnoreManager()


def should_ignore_file(file_path, search_path):
    return get_verdent_ignore_manager().should_ignore(file_path, search_path)


def load_verdentignore_patterns(search_path):
    return get_verdent_ignore_manager().load_patterns(search_path)


def get_ripgrep_ignore_patterns(search_path):
    return get_verdent_ignore_manager().get_ignore_patterns_for_ripgrep(search_path)


def get_verdentignore_file_path():
    return get_verdent_ignore_manager()._find_verdentignore_file()