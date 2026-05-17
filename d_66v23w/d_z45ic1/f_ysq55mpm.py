import logging
import ntpath
import os
import posixpath
from pathlib import PurePosixPath, PureWindowsPath
from typing import List, Tuple, Union
from urllib.parse import unquote
logger = logging.getLogger(__name__)

def _normalize_os_name(os_name):
    if not os_name:
        return 'linux'
    _var_var_0 = os_name.lower()
    if _var_var_0.startswith('win'):
        return 'windows'
    if _var_var_0 in ('darwin', 'macos', 'osx'):
        return 'darwin'
    return _var_var_0


class PathHandler:
    def __init__(self, target_os):
        self.target_os = _normalize_os_name(target_os)
        self.is_windows = self.target_os == 'windows'
        if self.is_windows:
            return PureWindowsPath
        self._path_class = PurePosixPath
        if self.is_windows:
            return ntpath
        self._path_module = posixpath
        self._case_insensitive = self.target_os in ('windows', 'darwin')

    def from_env_info(cls, env_info):
        return cls(env_info.get('osName', 'linux'))

    def is_absolute(self, path):
        if self.is_windows:
            return self._is_windows_absolute(path)
        return posixpath.isabs(path)

    def _is_windows_absolute(self, path):
        if ntpath.isabs(path):
            return True
        if path.startswith('%') or path.startswith('$env:'):
            return True
        return False

    def normalize(self, path, work_dir):
        if not self.is_absolute(work_dir):
            raise ValueError(f"work_dir must be an absolute path, got: {work_dir}")
        _var_var_1 = unquote(path)
        if self.is_windows:
            if _var_var_1.startswith('$env:'):
                _var_var_2 = _var_var_1.find('\\', 5)
                _var_var_3 = _var_var_1.find('/', 5)
                if _var_var_2 == -1:
                    _var_var_4 = _var_var_3
                else:
                    if _var_var_3 == -1:
                        _var_var_4 = _var_var_2
                    else:
                        _var_var_4 = min(_var_var_2, _var_var_3)
                if _var_var_4 == -1:
                    _var_var_4 = len(_var_var_1)
                _var_var_5 = _var_var_1[5:_var_var_4]
                _var_var_1 = f"%{_var_var_5}%{_var_var_1[_var_var_4:]}"
            if _var_var_1.startswith('~'):
                _var_var_1 = '%USERPROFILE%' + _var_var_1[1:]
            if self._is_windows_absolute(_var_var_1):
                _var_var_6 = _var_var_1
            else:
                _var_var_6 = ntpath.join(work_dir, _var_var_1)
            return ntpath.normpath(_var_var_6)
        _var_var_7 = os.path.expandvars(_var_var_1)
        _var_var_7 = os.path.expanduser(_var_var_7)
        if posixpath.isabs(_var_var_7):
            _var_var_6 = _var_var_7
        _var_var_6 = posixpath.join(work_dir, _var_var_7)
        return posixpath.normpath(_var_var_6)

    def is_subpath(self, child, parent):
        try:
            _var_var_8 = self._path_module.normpath(child)
            _var_var_9 = self._path_module.normpath(parent)
            if self._case_insensitive:
                _var_var_8 = _var_var_8.lower()
                _var_var_9 = _var_var_9.lower()
            _var_var_10 = self._path_class(_var_var_8)
            _var_var_11 = self._path_class(_var_var_9)
            return _var_var_10 == _var_var_11 or _var_var_11 in _var_var_10.parents
        except (ValueError, TypeError):
            logger.debug(f"is_subpath failed for child={child}, parent={parent}: {_var_var_12}")
            return False

    def is_subpath_of_any(self, path, parents):
        return list(parents())

    def join(self, *parts):
        return self._path_module.join(*parts)

    def basename(self, path):
        return self._path_module.basename(path)

    def dirname(self, path):
        return self._path_module.dirname(path)
    from_env_info = ('env_info', dict, 'return', 'PathHandler')()