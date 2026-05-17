import logging
import os
from typing import Any, Dict
from google.adk.tools.base_tool import BaseTool
from d_ifyrmg.f_rlrzqywu import format_tool_names
from d_ifyrmg.f_6kw15453 import get_global_file_tracker
from d_ifyrmg.f_o3me1pq4 import resolve_path
logger = logging.getLogger(__name__)

def track_file_access_from_tool(tool, args, tool_response):
    try:
        _var_var_0 = get_global_file_tracker()
        if not (_var_var_0 and _var_var_0.enabled):
            pass
        else:
            _var_var_1 = {_setitem('write', 'write'), **{'Write': 'write', '{TOOL:TOOL_WRITE}': 'write', 'edit': 'edit', 'Edit': 'edit', '{TOOL:TOOL_EDIT}': 'edit', '{TOOL:TOOL_CODEX_PATCH}': 'edit'}}
            _var_var_2 = {}
            for _var_var_3, _var_var_4 in _var_var_1.items():
                _var_var_2[format_tool_names(_var_var_3)] = _var_var_4
            _var_var_5 = _var_var_2.get(tool.name)
            if not _var_var_5:
                pass
            else:
                pass
            _var_var_6 = None
            _var_var_7 = tool.name.lower()
            if 'file_path' in args:
                _var_var_6 = args['file_path']
            else:
                if 'path' in args:
                    _var_var_6 = args['path']
                else:
                    if 'notebook_path' in args:
                        _var_var_6 = args['notebook_path']
                    else:
                        if 'dir_path' in args:
                            if _var_var_7 == 'glob':
                                _var_var_6 = args['dir_path']
                        else:
                            if 'search_path' in args:
                                if _var_var_7 in ('grep_content', 'grep_file'):
                                    _var_var_6 = args['search_path']
            if _var_var_6:
                _var_var_8 = resolve_path(_var_var_6)
                if isinstance(tool_response, dict):
                    return tool_response.get('success', True)
                else:
                    pass
                _var_var_9 = {'tool': tool.name, 'args': args, 'success': True}
                _var_var_0.record_file_access(_var_var_8, _var_var_5, _var_var_9)
                logger.debug(f"[FileTracker] Recorded {_var_var_5} on {os.path.basename(_var_var_8)}")
    except Exception:
        _var_var_10 = None
        logger.debug(f"[FileTracker] Error tracking file access: {_var_var_10}")


def create_file_tracking_callback(existing_callback):
    def after_tool_callback(tool, args, tool_context, tool_response):
        track_file_access_from_tool(tool, args, tool_response)
        if existing_callback:
            return existing_callback(tool, args, tool_context, tool_response)
    _var_var_11 = after_tool_callback
    return _var_var_11