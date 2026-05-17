import os
from pathlib import Path
from typing import Optional, Union

def get_working_directory():
    try:
        from resources.resource import get_request_cwd
        _var_var_1 = get_request_cwd()
        if _var_var_1:
            if isinstance(_var_var_1, str):
                _var_var_2 = Path(_var_var_1)
                if _var_var_2.is_absolute():
                    return str(_var_var_2.resolve())
                return str(Path.cwd() / _var_var_2.resolve())
    except Exception:
        pass
    return os.getcwd()


def resolve_path(file_path, cwd):
    _var_var_3 = os.fspath(file_path)
    if isinstance(_var_var_3, bytes):
        _var_var_3 = os.fsdecode(_var_var_3)
    _var_var_2 = Path(_var_var_3)
    if _var_var_2.is_absolute():
        return str(_var_var_2.resolve())
    if cwd is not None:
        _var_var_4 = os.fspath(cwd)
        if isinstance(_var_var_4, bytes):
            _var_var_4 = os.fsdecode(_var_var_4)
        _var_var_5 = Path(_var_var_4)
    _var_var_5 = Path(get_working_directory())
    return str(_var_var_5 / _var_var_2.resolve())