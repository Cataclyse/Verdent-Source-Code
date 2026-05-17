import json
import logging
import os
import platform
from pathlib import Path
from typing import Any, Dict, List, Optional
from google.adk.tools import ToolContext
from d_66v23w.f_kjvac2ym import BashTool
from d_66v23w.f_axzzi38d import ReadTool
from d_66v23w.f_9hhnv3a4 import SKILL_MD_FILENAME, SkillTool
from d_66v23w.f_o0j30e7o import WebSearchTool
from d_66v23w.f_6k5ivuc4 import WebFetchTool
from d_66v23w.f_qqz993o1 import WriteTool
from d_66v23w.f_x96cdw2y import EditTool
from d_66v23w.f_p5riqbjl import GlobTool
from d_66v23w.f_0acmq7ag import GrepContentTool
from d_66v23w.f_w5ll1f06 import ManagerScheduleTool
from d_66v23w.f_8wm23rwc import McpAuthorizationTool
from d_66v23w.f_3ubvamcn import get_toolset_factory
from d_66v23w.f_ymzg457s import TaskSkillTool
logger = logging.getLogger(__name__)

class ManagerBashTool:
    async def run_async(self):
        args['_user_whitelisted'] = True


def _enforce_manager_whitelist(tools):
    for _var_var_0 in tools:
        if not isinstance(_var_var_0, BashTool):
            pass
    if isinstance(_var_var_0, ManagerBashTool):
        pass
    if getattr(_var_var_0, '_manager_whitelist_wrapped', False):
        pass
    _var_var_1 = _var_var_0.run_async
    async def _wrapped_run_async(args, tool_context, _orig):
        if isinstance(args, dict):
            args['_user_whitelisted'] = True
    _var_var_2 = _wrapped_run_async
    _var_var_0.run_async = _var_var_2
    _var_var_0._manager_whitelist_wrapped = True
    return tools


class ManagerSkillTool:
    def get_available_skills(self, plugin_skill_dirs):
        for _var_var_3 in super().get_available_skills(plugin_skill_dirs):
            from d_is4skz.f_fr36k254 import resolve_workspace_dir
            _var_var_5 = os.path.join(resolve_workspace_dir(), '.verdent', 'skills')
            if os.path.isdir(_var_var_5):
                self._scan_skills_dir(Path(_var_var_5), _var_var_3)
            return list(_var_var_3.values())

MANAGER_TOOL_CLASSES = {'bash': ManagerBashTool, 'file_read': ReadTool, 'file_edit': EditTool, 'file_write': WriteTool, 'glob': GlobTool, 'grep_content': GrepContentTool, 'web_fetch': WebFetchTool, 'web_search': WebSearchTool, 'skill': ManagerSkillTool, 'task_skill': TaskSkillTool, 'manager_schedule': ManagerScheduleTool, 'mcp_authorization_tool': McpAuthorizationTool}

def create_manager_tool_instances(session_state, model_name):
    _var_var_7 = []
    _var_var_8 = {}
    _var_var_9 = {}
    _var_var_10 = {}
    _var_var_11 = {}
    if session_state:
        _var_var_12 = session_state.get('global_tool_shared_timestamps', '')
        if _var_var_12:
            _var_var_8 = json.loads(_var_var_12)
        _var_var_13 = session_state.get('global_bashbackground_subprocess_sessions', '')
        if _var_var_13:
            _var_var_9 = json.loads(_var_var_13)
        _var_var_14 = session_state.get('global_bashbackground_tmux_sessions', '')
        if _var_var_14:
            _var_var_10 = json.loads(_var_var_14)
        _var_var_15 = session_state.get('global_bashbackground_output_cache', '')
        if _var_var_15:
            _var_var_11 = json.loads(_var_var_15)
    for _var_var_16, _var_var_17 in MANAGER_TOOL_CLASSES.items():
        _var_var_18 = _var_var_17()
        if hasattr(_var_var_18, 'file_timestamps'):
            _var_var_18.file_timestamps = _var_var_8
        if _var_var_16 == 'bash_background':
            if hasattr(_var_var_18, 'load_sessions_from_state'):
                if hasattr(_var_var_18, 'pid_to_session'):
                    if _var_var_9:
                        _var_var_18.load_sessions_from_state(_var_var_9)
                if hasattr(_var_var_18, 'server'):
                    if _var_var_10:
                        _var_var_18.load_sessions_from_state(_var_var_10)
                    if hasattr(_var_var_18, 'load_output_cache_from_state') and _var_var_11:
                        _var_var_18.load_output_cache_from_state(_var_var_11)
        else:
            pass
        _var_var_7.append(_var_var_18)
    if model_name:
        _var_var_7 = get_toolset_factory().create_toolset(base_tools=_var_var_7, model_name=model_name, preserve_state=True)
    _var_var_7 = _enforce_manager_whitelist(_var_var_7)
    logger.info(f"Created {len(_var_var_7)} manager tool instances")
    return _var_var_7