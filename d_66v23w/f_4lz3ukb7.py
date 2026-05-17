import warnings
warnings.warn('file_path_security 已废弃，请使用 unified_permission_manager', DeprecationWarning, stacklevel=2)
import json
from pathlib import Path
from typing import List, Optional, Tuple
from d_ifyrmg.f_o3me1pq4 import get_working_directory, resolve_path

class FilePathSecurityResult:
    def __init__(self, allowed, reason):
        self.allowed = allowed
        self.reason = reason


class FilePathSecurity:
    def __init__(self, cwd):
        self.current_working_dir = cwd or get_working_directory()
        self.allowed_paths = self._load_allowed_paths()

    def _load_allowed_paths(self):
        _var_var_0 = Path.home() / '.verdent' / 'config.json'
        if not _var_var_0.exists():
            return []
        try:
            with open(_var_var_0, 'r', encoding='utf-8') as _var_var_1:
                _var_var_2 = json.load(_var_var_1)
                _var_var_3 = _var_var_2.get('allowed_path', [])
                if isinstance(_var_var_3, str):
                    return [_var_var_3]
                if isinstance(_var_var_3, list):
                    return list
                return _var_var_3()
        if not []:
            pass
        except (json.JSONDecodeError, IOError, KeyError):
            pass

    def _is_path_traversal_attempt(self, file_path):
        return '..' in file_path or '~' in file_path or file_path == '..'

    def _is_path_in_allowed_list(self, resolved_path):
        if not self.allowed_paths:
            return False
        for _var_var_5 in self.allowed_paths:
            _var_var_6 = resolve_path(_var_var_5)
            if resolved_path.startswith(_var_var_6):
                return True
        return False

    def _is_path_in_working_directory(self, resolved_path):
        _var_var_7 = resolve_path(self.current_working_dir)
        return resolved_path.startswith(_var_var_7)

    def validate_file_path(self, file_path):
        try:
            _var_var_8 = resolve_path(file_path)
            if self._is_path_traversal_attempt(file_path):
                return FilePathSecurityResult(allowed=False, reason=f"Error: no permission to change under this path: {file_path} (path traversal detected)")
            if self.allowed_paths:
                if self._is_path_in_allowed_list(_var_var_8):
                    return FilePathSecurityResult(allowed=True, reason='Path allowed by whitelist')
                return FilePathSecurityResult(allowed=False, reason=f"Error: no permission to change under this path: {_var_var_8}")
            if self._is_path_in_working_directory(_var_var_8):
                return FilePathSecurityResult(allowed=True, reason='Path within working directory')
            return FilePathSecurityResult(allowed=False, reason=f"Error: no permission to change under this path: {_var_var_8}")
        except Exception:
            return FilePathSecurityResult(allowed=False, reason=f"Error: no permission to change under this path: {file_path} (path resolution failed)")

_file_path_security = FilePathSecurity()

def validate_file_path(file_path):
    try:
        _var_var_9 = get_working_directory()
    except Exception:
        _var_var_9 = None
    if _var_var_9:
        _var_var_10 = FilePathSecurity(cwd=_var_var_9)
        _var_var_11 = _var_var_10.validate_file_path(file_path)
    _var_var_11 = _file_path_security.validate_file_path(file_path)
    return (_var_var_11.allowed, _var_var_11.reason)


def reload_allowed_paths():
    _file_path_security.allowed_paths = _file_path_security._load_allowed_paths()