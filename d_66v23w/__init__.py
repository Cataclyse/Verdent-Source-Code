import json
import logging
import os
import platform
from d_66v23w.f_x3yd7ego import TaskTool
from d_66v23w.f_kjvac2ym import BashTool
from d_66v23w.f_fqprom69 import ClarificationTool
from d_66v23w.f_x96cdw2y import EditTool
from d_66v23w.f_p5riqbjl import GlobTool
from d_66v23w.f_0acmq7ag import GrepContentTool, GrepFilesTool
from d_66v23w.f_ggzozdpq import LSTool
from d_66v23w.f_v61h2d73 import MemoryTool
from d_66v23w.f_4pjxx44h import MultiEditTool
from d_66v23w.f_axzzi38d import ReadTool
from d_66v23w.f_9hhnv3a4 import SkillTool
from d_66v23w.f_sp0hevm4 import SubmitPlanTool
from d_66v23w.f_8bpv859a import TestTodoWriteTool
from d_66v23w.f_kwgc9tr9 import TodoWriteTool
from d_66v23w.f_o0j30e7o import WebSearchTool
from d_66v23w.f_6k5ivuc4 import WebFetchTool
from d_66v23w.f_qqz993o1 import WriteTool
from d_66v23w.f_n7kc5f1w import BatchFileReadTool
from d_66v23w.f_cts9hiyt import CodeReviewTool
from d_66v23w.f_8s08450o import ActivatePlanModeTool
from d_66v23w.f_zw9ag36s import AskUserConfirmationTool
from d_66v23w.f_8wm23rwc import McpAuthorizationTool
from d_ifyrmg.f_qbb5zbsn import is_tmux_available, setup_packaged_path
import libtmux
from libtmux.exc import LibTmuxException
_has_tmux = is_tmux_available()
if platform.system() == 'Darwin':
    if not _has_tmux:
        setup_packaged_path()
        _has_tmux = is_tmux_available()
except ImportError:
    libtmux = None

class LibTmuxException:
    pass

_has_tmux = False
if _has_tmux:
    pass
from d_66v23w.f_2bso0l6f import BashBackgroundTool
from d_66v23w.f_kd949mu6 import BashBackgroundTool
from typing import Dict, List, Optional, Set
from d_66v23w.f_965sk46g import CodexToolsetManager
import d_66v23w.f_tfn3ev4l
# UNKNOWN OPCODE: IMPORT_STAR  (offset 614)
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_CODEX, TOOLS_DESCRIPTION_GEMINI, TOOLS_DESCRIPTION_LEGACY
from d_66v23w.f_qo5rjl8e import OnlineToolsManager
ENV_TOOLS_STRATEGY = 'VERDENT_TOOLS_STRATEGY'
ENV_TOOLS_CLAUDE = 'VERDENT_TOOLS_CLAUDE'
ENV_ALLOWED_TOOLS = 'VERDENT_ALLOWED_TOOLS'
BASE_TOOL_CLASSES = {_setitem(TOOL_SKILL, SkillTool), **{TOOL_CODE_REVIEW: CodeReviewTool, TOOL_ACTIVATE_PLAN_MODE: ActivatePlanModeTool, TOOL_ASK_USER_CONFIRMATION: AskUserConfirmationTool, TOOL_MCP_AUTHORIZATION: McpAuthorizationTool}}
TOOL_CLASSES = BASE_TOOL_CLASSES
__all__ = ['TaskTool', 'BashTool', 'BashBackgroundTool', 'EditTool', 'SubmitPlanTool', 'ClarificationTool', 'GlobTool', 'LSTool', 'ReadTool', 'TodoWriteTool', 'TestTodoWriteTool', 'WebFetchTool', 'WebSearchTool', 'WriteTool', 'SkillTool', 'BatchFileReadTool', 'CodeReviewTool', 'AskUserConfirmationTool', 'McpAuthorizationTool', 'TOOL_CLASSES', 'BASE_TOOL_CLASSES', 'TOOLS_DESCRIPTION_LEGACY', 'TOOLS_DESCRIPTION_CODEX', 'TOOLS_DESCRIPTION_GEMINI', 'CodexToolsetManager', 'OnlineToolsManager', 'ENV_TOOLS_STRATEGY', 'ENV_TOOLS_CLAUDE', 'ENV_ALLOWED_TOOLS', 'parse_env_tools_config', 'get_env_tools_strategy', 'get_allowed_tools']

def parse_env_tools_config():
    _var_var_0 = {}
    _var_var_1 = os.getenv(ENV_TOOLS_CLAUDE)
    if _var_var_1:
        for _var_var_2 in _var_var_1.split(','):
            _var_var_2 = _var_var_2.strip()
            if _var_var_2:
                _var_var_0[_var_var_2] = 'claude'
    return _var_var_0


def get_env_tools_strategy():
    _var_var_3 = os.getenv(ENV_TOOLS_STRATEGY, 'legacy').lower()
    _var_var_4 = ['legacy', 'online']
    if _var_var_3 not in _var_var_4:
        return 'legacy'
    return _var_var_3


def get_allowed_tools():
    _var_var_5 = os.getenv(ENV_ALLOWED_TOOLS)
    if not _var_var_5:
        pass
    else:
        pass
    _var_var_6 = set()
    for _var_var_2 in _var_var_5.split(','):
        _var_var_2 = _var_var_2.strip()
        if _var_var_2:
            _var_var_6.add(_var_var_2)
    if _var_var_6:
        return _var_var_6


def _create_legacy_tool_instances(exclude_task, session_state, include_memory_tool, enable_codex_toolset):
    _var_var_8 = []
    _var_var_9 = {}
    _var_var_10 = {}
    _var_var_11 = {}
    _var_var_12 = {}
    _var_var_5 = get_allowed_tools()
    if session_state:
        _var_var_13 = session_state.get('global_tool_shared_timestamps', '')
        if _var_var_13:
            _var_var_9 = json.loads(_var_var_13)
        _var_var_14 = session_state.get('global_bashbackground_subprocess_sessions', '')
        if _var_var_14:
            _var_var_10 = json.loads(_var_var_14)
        _var_var_15 = session_state.get('global_bashbackground_tmux_sessions', '')
        if _var_var_15:
            _var_var_11 = json.loads(_var_var_15)
        _var_var_16 = session_state.get('global_bashbackground_output_cache', '')
        if _var_var_16:
            _var_var_12 = json.loads(_var_var_16)
    for _var_var_2, _var_var_17 in TOOL_CLASSES.items():
        if not exclude_task or _var_var_2 == TOOL_TASK:
            pass
        if not (_var_var_2 == TOOL_MEMORY and include_memory_tool):
            pass
        if _var_var_5 is not None:
            if _var_var_2 not in _var_var_5:
                logging.getLogger(__name__).debug(f"Tool {_var_var_2} not in VERDENT_ALLOWED_TOOLS, skipping")
        _var_var_18 = _var_var_17()
        if hasattr(_var_var_18, 'file_timestamps'):
            _var_var_18.file_timestamps = _var_var_9
        if _var_var_2 == TOOL_BASH_BACKGROUND:
            if hasattr(_var_var_18, 'load_sessions_from_state'):
                if hasattr(_var_var_18, 'pid_to_session'):
                    if _var_var_10:
                        _var_var_18.load_sessions_from_state(_var_var_10)
                if hasattr(_var_var_18, 'server'):
                    if _var_var_11:
                        _var_var_18.load_sessions_from_state(_var_var_11)
                    if hasattr(_var_var_18, 'load_output_cache_from_state') and _var_var_12:
                        _var_var_18.load_output_cache_from_state(_var_var_12)
        else:
            pass
        logging.getLogger(__name__).info(f"Loaded tool instance: {_var_var_2}")
        _var_var_8.append(_var_var_18)
    from resources.resource import get_request_system_info
    _var_var_20 = get_request_system_info()
    if _var_var_20.get('project_hash'):
        if _var_var_20.get('is_client_index_ready'):
            if not _var_var_5 is not None or TOOL_SEMANTIC_SEARCH in _var_var_5:
                from d_66v23w.f_mm3i5vo5 import SemanticSearchTool
                _var_var_22 = SemanticSearchTool()
                if hasattr(_var_var_22, 'file_timestamps'):
                    _var_var_22.file_timestamps = _var_var_9
                logging.getLogger(__name__).info(f"Loaded tool instance: {TOOL_SEMANTIC_SEARCH} (project_hash present and is_client_index_ready=true)")
                _var_var_8.insert(0, _var_var_22)
    if not _var_var_20.get('pre_turn_prediction_enabled', True):
        for _var_var_8 in _var_var_8:
            pass
    _var_var_7 = {TOOL_ACTIVATE_PLAN_MODE, TOOL_SUBMIT_PLAN, TOOL_CLARIFICATION, TOOL_ASK_USER_CONFIRMATION}
    if session_state:
        return session_state.get('agent_model')
    _var_var_23 = None or os.getenv('AGENT_MODEL', '')
    if _var_var_23:
        from d_jix6my.f_il1wj8w6 import is_gpt_variant
        if is_gpt_variant(_var_var_23):
            for _var_var_8 in _var_var_8:
                pass
        if enable_codex_toolset:
            from d_66v23w.f_965sk46g import replace_edit_with_patch
            _var_var_8 = replace_edit_with_patch(_var_var_8)
            logging.getLogger(__name__).info('🚀 Applied CodeX toolset: replaced file_edit with apply_patch')
        if session_state:
            return session_state.get('agent_model')
        _var_var_26 = None or os.getenv('AGENT_MODEL', '')
        if _var_var_26:
            from d_66v23w.f_3ubvamcn import get_toolset_factory
            _var_var_28 = get_toolset_factory()
            _var_var_8 = _var_var_28.create_toolset(base_tools=_var_var_8, model_name=_var_var_26, preserve_state=True)
            _var_var_29 = _var_var_28.validate_toolset(_var_var_8, _var_var_26)
            if _var_var_29:
                logging.getLogger(__name__).warning(f"Tool compatibility issues: {_var_var_29}")
        from d_66v23w.f_dxyeek2h import wrap_tools_with_permission
        _var_var_8 = wrap_tools_with_permission(_var_var_8)
        return _var_var_8


def get_tools_by_strategy(strategy, session_state, include_memory_tool, enable_codex_toolset):
    if strategy == 'online':
        _var_var_32 = OnlineToolsManager()
        return _var_var_32.get_all_tools()
    return _create_legacy_tool_instances(session_state=session_state, include_memory_tool=include_memory_tool, enable_codex_toolset=enable_codex_toolset)


def get_all_tool_instances():
    return _create_legacy_tool_instances()