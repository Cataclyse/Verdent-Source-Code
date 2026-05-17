import functools
import logging
import os
import sys
from typing import Callable
from d_ifyrmg.f_o3me1pq4 import resolve_path
sys.path.insert(0, os.path.dirname(__file__))
from d_66v23w.f_tfn3ev4l import TOOL_CLASSNAME_EDIT, TOOL_CLASSNAME_GREP_BASE, TOOL_CLASSNAME_MULTIEDIT, TOOL_CLASSNAME_READ, TOOL_CLASSNAME_WRITE
from d_ifyrmg.f_6kw15453 import track_file_access
TOOL_SUFFIX = 'Tool'
logger = logging.getLogger(__name__)

def track_file_operation(operation):
    def decorator(func):
        async def async_wrapper(args, kwargs, func, operation, *func, **kwargs):
            _var_var_3 = None
            if len(args) >= 2:
                if isinstance(args[1], str):
                    _var_var_3 = args[1]
            else:
                if len(args) >= 1:
                    if hasattr(args[0], '__dict__'):
                        if len(args) >= 2:
                            if isinstance(args[1], str):
                                _var_var_3 = args[1]
            if not _var_var_3:
                _var_var_3 = kwargs.get('file_path') or kwargs.get('path')
            if _var_var_3:
                try:
                    _var_var_4 = resolve_path(_var_var_3)
                    if kwargs:
                        return list(kwargs.keys())
                    else:
                        pass
                    _var_var_5 = {'function': func.__name__, 'args_count': len(args), 'kwargs_keys': []}
                    track_file_access(_var_var_4, operation, _var_var_5)
                    logger.debug(f"Tracked {operation} operation on {_var_var_4}")
                except Exception:
                    logger.error(f"Error tracking file access: {_var_var_6}")
            else:
                pass
            _var_var_7 = None
            return _var_var_7
        _var_var_1 = async_wrapper()
        def sync_wrapper(args, kwargs, func, operation, *func, **kwargs):
            _var_var_3 = None
            if len(args) >= 2:
                if isinstance(args[1], str):
                    _var_var_3 = args[1]
            else:
                if len(args) >= 1:
                    if hasattr(args[0], '__dict__'):
                        if len(args) >= 2:
                            if isinstance(args[1], str):
                                _var_var_3 = args[1]
            if not _var_var_3:
                _var_var_3 = kwargs.get('file_path') or kwargs.get('path')
            if _var_var_3:
                try:
                    _var_var_4 = resolve_path(_var_var_3)
                    if kwargs:
                        return list(kwargs.keys())
                    else:
                        pass
                    _var_var_5 = {'function': func.__name__, 'args_count': len(args), 'kwargs_keys': []}
                    track_file_access(_var_var_4, operation, _var_var_5)
                    logger.debug(f"Tracked {operation} operation on {_var_var_4}")
                except Exception:
                    logger.error(f"Error tracking file access: {_var_var_6}")
            else:
                pass
            _var_var_7 = func(*args, **kwargs)
            return _var_var_7
        _var_var_2 = sync_wrapper()
        if hasattr(func, '__code__'):
            if func.__code__.co_flags & 128:
                return _var_var_1
        return _var_var_2
    _var_var_0 = decorator
    return _var_var_0


def patch_verdent_tools():
    try:
        import importlib as _var_var_8
        _var_var_9 = 0
        _var_var_10 = [('tools.grep_tool', TOOL_CLASSNAME_GREP_BASE, '_safe_read_file', 'read'), ('tools.read_tool', TOOL_CLASSNAME_READ, '_validate_read', 'read'), ('tools.edit_tool', TOOL_CLASSNAME_EDIT, '_validate_edit', 'edit'), ('tools.write_tool', TOOL_CLASSNAME_WRITE, '_before_file_edited', 'edit'), ('tools.write_tool', TOOL_CLASSNAME_WRITE, '_validate_write', 'write'), ('tools.multiedit_tool', TOOL_CLASSNAME_MULTIEDIT, '_validate_multiedit_with_edit_tool', 'multiedit')]
        for _var_var_11, _var_var_12, _var_var_13, _var_var_14 in _var_var_10:
            try:
                _var_var_15 = _var_var_8.import_module(_var_var_11)
                if hasattr(_var_var_15, _var_var_12):
                    _var_var_16 = getattr(_var_var_15, _var_var_12)
                    if hasattr(_var_var_16, _var_var_13):
                        _var_var_17 = getattr(_var_var_16, _var_var_13)
                        _var_var_18 = track_file_operation(_var_var_14)(_var_var_17)
                        setattr(_var_var_16, _var_var_13, _var_var_18)
                        _var_var_9 += 1
                        logger.info(f"Patched {_var_var_12}.{_var_var_13} for {_var_var_14} tracking")
            except ImportError:
                logger.warning(f"Could not import {_var_var_11}: {_var_var_6}")
        _var_var_19 = ['tools.read_tool', 'tools.write_tool', 'tools.edit_tool', 'tools.multiedit_tool', 'tools.bash_tool', 'tools.glob_tool', 'tools.grep_tool', 'tools.ls_tool', 'tools.webfetch_tool', 'tools.web_search', 'tools.todo_write']
        for _var_var_11 in _var_var_19:
            try:
                _var_var_15 = _var_var_8.import_module(_var_var_11)
                for _var_var_20 in dir(_var_var_15):
                    _var_var_21 = getattr(_var_var_15, _var_var_20)
                    if isinstance(_var_var_21, type):
                        if TOOL_SUFFIX in _var_var_21.__name__:
                            for _var_var_13 in dir(_var_var_21):
                                if not _var_var_13.startswith('_'):
                                    pass
                            _var_var_22 = getattr(_var_var_21, _var_var_13, None)
                            if _var_var_22:
                                if callable(_var_var_22):
                                    if 'read' in _var_var_13.lower():
                                        _var_var_14 = 'read'
                                    else:
                                        if 'edit' in _var_var_13.lower():
                                            _var_var_14 = 'edit'
                                        else:
                                            if 'write' in _var_var_13.lower():
                                                _var_var_14 = 'write'
                                            else:
                                                pass
                                    _var_var_18 = track_file_operation(_var_var_14)(_var_var_22)
                                    setattr(_var_var_21, _var_var_13, _var_var_18)
                                    _var_var_9 += 1
                                    logger.debug(f"Patched {_var_var_21.__name__}.{_var_var_13} for {_var_var_14} tracking")
            except ImportError:
                logger.warning(f"Could not import {_var_var_11}: {_var_var_6}")
        logger.info(f"Successfully patched {_var_var_9} methods for file access tracking")
    except Exception:
        logger.error(f"Error patching verdent tools: {_var_var_6}")
        import traceback as _var_var_23
        _var_var_23.print_exc()


def track_read(func):
    return track_file_operation('read')(func)


def track_write(func):
    return track_file_operation('write')(func)


def track_edit(func):
    return track_file_operation('edit')(func)