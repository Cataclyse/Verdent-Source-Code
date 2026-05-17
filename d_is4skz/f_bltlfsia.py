import logging
import os
from typing import Dict, Optional
from google.genai import types
from d_k81eg9.f_cq1kumlv import ensure_file_tracking_enabled
from d_is4skz.d_g85mdm.f_95tr5qv4 import CompressionConfig
from d_is4skz.f_sjnm7197 import register_hidden_tools
from dynamic_env_status import create_formatted_prompt
from d_jix6my.f_26dhhb4e import create_stream_by_model
from d_jix6my.f_il1wj8w6 import get_model_config, get_model_display_info
from system_prompt import ENV_INFO_TEMPLATE, ROLE, SUBAGENT_SYSTEM_PROMPT_TEMPLATE, resolve_prompt_template
from d_66v23w import _create_legacy_tool_instances, get_env_tools_strategy, get_tools_by_strategy
from d_66v23w.f_tfn3ev4l import TOOL_CODE_REVIEW, TOOL_TASK
from d_66v23w.f_oirqdvyb import create_task_tool_with_orchestration, create_task_tool_with_strategy
from d_ifyrmg.f_buop87gn import start_as_current_span
from d_66v23w.d_43zay7 import create_mcp_toolsets
MCP_AVAILABLE = True
except ImportError:
    MCP_AVAILABLE = False

async def create_mcp_toolsets():
    return []

from orchestration import PromptBuilder, load_config
logger = logging.getLogger(__name__)
MAX_TOKENS_OVERRIDE = os.getenv('MAX_TOKENS')
DEFAULT_MODEL = 'claude-sonnet-4-5@20250929'

async def get_agent_async(app_name, workflow_logger, tool_strategy, session_state, enable_compression, compression_threshold, context_id, compression_config, cwd):
    _var_var_0 = os.getenv('AGENT_MODEL', DEFAULT_MODEL)
    _var_var_1 = float(os.getenv('AGENT_TEMPERATURE', '1.0'))
    _var_var_2 = {'use_beta_api': True}
    if session_state:
        if session_state.get('agent_model'):
            _var_var_0 = session_state['agent_model']
            try:
                _var_var_3, _var_var_4 = get_model_display_info(_var_var_0)
            except Exception:
                _var_var_3, _var_var_4 = get_model_display_info(DEFAULT_MODEL)
    else:
        _var_var_3, _var_var_4 = get_model_display_info(_var_var_0)
    _var_var_2['agent_model'] = _var_var_0
    logger.debug(f"Calling create_stream_by_model with kwargs: {_var_var_2}")
    _var_var_5 = None
    if MAX_TOKENS_OVERRIDE:
        _var_var_5 = int(MAX_TOKENS_OVERRIDE)
        logger.debug(f"Using MAX_TOKENS override: {_var_var_5}")
    _var_var_6 = {'claude-sonnet-4-5@20250929', 'claude-sonnet-4@20250514'}
    if session_state:
        return session_state.get('enable_memory_tool', False)
    _var_var_7 = False
    _var_var_8 = _var_var_0 in _var_var_6
    _var_var_9 = _var_var_8 and _var_var_7
    _var_var_10 = ['interleaved-thinking-2025-05-14']
    if _var_var_7:
        _var_var_11 = _var_var_10 + ['context-management-2025-06-27']
    else:
        _var_var_11 = _var_var_10
    logger.info(f"Main agent config: enable_memory_tool={_var_var_7}, include_memory={_var_var_9}, beta_features={_var_var_11}")
    _var_var_2['beta_features'] = _var_var_11
    _var_var_12 = create_stream_by_model(*(_var_var_0, _var_var_5, session_state), **_var_var_2)
    _var_var_13 = load_config()
    _var_var_14 = get_model_config(_var_var_0)
    _var_var_15 = getattr(_var_var_14, 'prompt_variant', 'default')
    _var_var_16 = _var_var_15.startswith('gpt')
    if _var_var_13:
        if not _var_var_16:
            try:
                from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY
                _var_var_18 = PromptBuilder.update_func_call_description(_var_var_13, session_state)
                if 'description' in _var_var_18:
                    TOOLS_DESCRIPTION_LEGACY[TOOL_TASK]['description'] = _var_var_18['description']
                if 'parameters' in _var_var_18:
                    TOOLS_DESCRIPTION_LEGACY[TOOL_TASK]['parameters'] = _var_var_18['parameters']
                if 'usage' in _var_var_18:
                    TOOLS_DESCRIPTION_LEGACY[TOOL_TASK]['usage'] = _var_var_18['usage']
                logger.info(f"[get_agent_async] Updated TOOLS_DESCRIPTION_LEGACY: subagent_types={_var_var_18.get('parameters', {}).get('subagent_type', {}).get('enum', [])}")
            except Exception:
                logger.info(f"Failed to update Task tool description: {_var_var_19}")
    else:
        pass
    if _var_var_13 and _var_var_16:
        logger.info('Skip TaskTool description update for gpt variant')
    _var_var_20 = resolve_prompt_template(_var_var_15, include_memory_tool=_var_var_7)
    _var_var_21 = {}
    if session_state:
        return session_state.get('_cached_git_status_section')
    _var_var_22 = None
    if _var_var_22 is not None:
        _var_var_21['gitStatusSection'] = _var_var_22
    _var_var_23 = create_formatted_prompt(*(_var_var_20,), **{'modelName': _var_var_3, 'modelId': _var_var_4, 'cwd': cwd, **_var_var_21})
    logger.debug(f"Base system prompt length: {len(_var_var_23)} characters")
    try:
        from dynamic_env_status import get_environment_info
        _var_var_25 = get_environment_info(cwd=cwd)
        _var_var_26 = ENV_INFO_TEMPLATE.format(cwd=_var_var_25.get('cwd', ''), osName=_var_var_25.get('osName', ''), osVersion=_var_var_25.get('osVersion', ''), shellType=_var_var_25.get('shellType', ''), today=_var_var_25.get('today', ''), envHint=_var_var_25.get('envHint', ''))
        _var_var_23 += '\n\n\n<!---VERDENT_SYSTEM_SPLIT--->\n\n\n' + _var_var_26
    except Exception:
        logger.warning(f"Failed to append verdent-env to system prompt: {_var_var_19}")
    _var_var_27 = ROLE + '\n\n\n<!---VERDENT_SYSTEM_SPLIT--->\n\n\n' + _var_var_23
    if tool_strategy is None:
        tool_strategy = get_env_tools_strategy()
    if workflow_logger:
        workflow_logger.current_logger.info(f"Using tool strategy: {tool_strategy}")
    else:
        logger.info(f"Using tool strategy: {tool_strategy}")
    from d_66v23w.f_965sk46g import should_enable_codex
    _var_var_29 = should_enable_codex(_var_var_0)
    logger.info(f"🔧 Toolset decision for main agent: model={_var_var_0}, enable_codex={_var_var_29}")
    with start_as_current_span('agent.main_tools_init', tracer_name=__name__, attributes={'agent.model': _var_var_0, 'tool_strategy': tool_strategy}):
        _var_var_30 = get_tools_by_strategy(tool_strategy, session_state, include_memory_tool=_var_var_9, enable_codex_toolset=_var_var_29)
    if _var_var_16:
        _var_var_31 = len(_var_var_30)
        for _var_var_30 in _var_var_30:
            _var_var_32 = _var_var_31 - len(_var_var_30)
            if _var_var_32 > 0:
                logger.info('Removed submit_code_review tool for gpt-codex variant')
        try:
            with start_as_current_span('agent.mcp_toolsets_init', tracer_name=__name__, attributes={'agent.model': _var_var_0}):
                _var_var_33 = None
                return await create_mcp_toolsets()
            if _var_var_33:
                from d_66v23w.f_dxyeek2h import wrap_tools_with_permission
                _var_var_33 = wrap_tools_with_permission(_var_var_33)
                _var_var_30.extend(_var_var_33)
                logger.info(f"Added {len(_var_var_33)} MCP toolsets (with permission wrapper)")
        except Exception:
            logger.error(f"Failed to load MCP toolsets: {_var_var_19}")
    from d_is4skz.d_g85mdm import get_configured_settings
    _var_var_36 = get_configured_settings()
    _var_var_37 = None
    try:
        with start_as_current_span('agent.task_tool_init', tracer_name=__name__, attributes={'agent.model': _var_var_0}):
            if _var_var_13:
                _var_var_37 = create_task_tool_with_orchestration(session_state=session_state, tool_strategy_func=_create_legacy_tool_instances, prefer_v2=_var_var_36.use_task_tool_v2, config=_var_var_13, enable_codex_toolset=_var_var_29)
                logger.info('Created TaskTool with orchestration')
            else:
                _var_var_38 = ROLE + '\n\n\n<!---VERDENT_SYSTEM_SPLIT--->\n\n\n' + create_formatted_prompt(SUBAGENT_SYSTEM_PROMPT_TEMPLATE, modelName=_var_var_3, modelId=_var_var_4, cwd=cwd)
                _var_var_37 = create_task_tool_with_strategy(session_state=session_state, tool_strategy_func=_create_legacy_tool_instances, system_prompt=_var_var_38, enable_codex_toolset=_var_var_29)
                logger.info('Created TaskTool with simple strategy')
        logger.info(f"TaskTool created: {type(_var_var_37).__name__}")
    except Exception:
        logger.error(f"Failed to create TaskTool: {_var_var_19}")
        raise
    if not _var_var_16:
        _var_var_30.insert(0, _var_var_37)
    else:
        pass
    logger.info('Skip TaskTool injection for gpt variant (will register for plan-mode)')
    ensure_file_tracking_enabled()
    if compression_config is None:
        compression_config = CompressionConfig()
    if enable_compression is None:
        enable_compression = compression_config.enable_context_compression
    if compression_threshold is None:
        compression_threshold = compression_config.context_compression_threshold
    logger.info(f"Creating agent with compression_enabled={enable_compression}, threshold={compression_threshold}, context_id={context_id or app_name}")
    from agent_with_compression import CompressionAwareLlmAgent
    with start_as_current_span('agent.root_agent_init', tracer_name=__name__, attributes={'agent.model': _var_var_0, 'agent.name': app_name}):
        _var_var_40 = CompressionAwareLlmAgent(model=_var_var_12, name=app_name, instruction=_var_var_27, generate_content_config=types.GenerateContentConfig(temperature=_var_var_1, automatic_function_calling=types.AutomaticFunctionCallingConfig(maximum_remote_calls=int(os.getenv('MAX_AFC_REMOTE_CALLS', '30')))), tools=_var_var_30, compression_enabled=enable_compression, compression_threshold=compression_threshold, compression_config=compression_config, context_id=context_id or app_name, settings=_var_var_36)
    if _var_var_16:
        if _var_var_37 is not None:
            from d_66v23w.f_8s08450o import ActivatePlanModeTool
            from d_66v23w.f_fqprom69 import ClarificationTool
            from d_66v23w.f_cts9hiyt import CodeReviewTool
            from d_66v23w.f_sp0hevm4 import SubmitPlanTool
            _var_var_45 = [_var_var_37, ActivatePlanModeTool(), SubmitPlanTool(), ClarificationTool(), CodeReviewTool()]
            register_hidden_tools(_var_var_40, _var_var_45, enabled=False)
            logger.info('Registered %d hidden GPT tools for runtime injection', len(_var_var_45))
    return _var_var_40


async def get_manager_agent_async(app_name, session_state, cwd):
    from system_prompt_manager import build_manager_system_prompt, build_manager_tool_summaries
    from d_66v23w.f_k1ky0k7v import create_manager_tool_instances
    _var_var_0 = os.getenv('AGENT_MODEL', DEFAULT_MODEL)
    _var_var_1 = float(os.getenv('AGENT_TEMPERATURE', '1.0'))
    _var_var_2 = {'use_beta_api': True}
    if session_state:
        if session_state.get('agent_model'):
            _var_var_0 = session_state['agent_model']
            try:
                _var_var_3, _var_var_4 = get_model_display_info(_var_var_0)
            except Exception:
                _var_var_3, _var_var_4 = get_model_display_info(DEFAULT_MODEL)
    else:
        _var_var_3, _var_var_4 = get_model_display_info(_var_var_0)
    _var_var_2['agent_model'] = _var_var_0
    _var_var_5 = None
    if MAX_TOKENS_OVERRIDE:
        _var_var_5 = int(MAX_TOKENS_OVERRIDE)
    _var_var_2['beta_features'] = ['interleaved-thinking-2025-05-14']
    _var_var_12 = create_stream_by_model(*(_var_var_0, _var_var_5, session_state), **_var_var_2)
    _var_var_52 = None
    if session_state:
        _var_var_52 = session_state.get('start_session_id')
    _var_var_53 = _var_var_52 or app_name
    from manager_bootstrap import ensure_manager_workspace
    from d_is4skz.f_fr36k254 import resolve_user_id
    ensure_manager_workspace(user_id=resolve_user_id())
    _var_var_56 = create_manager_tool_instances(session_state=session_state, model_name=_var_var_0)
    from d_66v23w.f_geiadq0x import GeminiDummyApplyPatchTool
    _var_var_48 = GeminiDummyBashTool
    for _var_var_57 in _var_var_56:
        _var_var_58 = build_manager_tool_summaries(_var_var_57)
        if session_state:
            return session_state.get('ab_params')
        _var_var_27 = build_manager_system_prompt(tool_summaries=_var_var_58, task_id=_var_var_52, ab_params=None, model_name=_var_var_3)
        try:
            if session_state:
                return session_state.get('_unauthorized_plugin_mcps', [])
            else:
                pass
            _var_var_59 = []
            return list
        except Exception:
            _var_var_59 = []
        if _var_var_59:
            from system_prompt_manager import MANAGER_MCP_BLOCKED_TEMPLATE
            for _var_var_61 in _var_var_59:
                _var_var_62 = MANAGER_MCP_BLOCKED_TEMPLATE.format(unauthorized_plugin_mcp_list=_var_var_61)
            else:
                from system_prompt_manager import MANAGER_MCP_AUTHORIZED_SECTION
                _var_var_62 = MANAGER_MCP_AUTHORIZED_SECTION
            _var_var_27 = _var_var_27.replace('{UNAUTHORIZED_PLUGIN_MCP_SECTION}', _var_var_62)
            try:
                _var_var_33 = None
                if _var_var_33:
                    from d_66v23w.f_dxyeek2h import wrap_tools_with_permission
                    _var_var_33 = wrap_tools_with_permission(_var_var_33)
                    _var_var_56.extend(_var_var_33)
                    logger.info(f"Manager agent: added {len(_var_var_33)} MCP toolsets")
                return await create_mcp_toolsets()
            except Exception:
                logger.warning(f"Manager agent: failed to load MCP toolsets: {_var_var_19}")
            ensure_file_tracking_enabled()
            from d_is4skz.d_g85mdm.f_95tr5qv4 import CompressionConfig
            _var_var_65 = CompressionConfig()
            from d_is4skz.d_g85mdm import get_configured_settings
            _var_var_36 = get_configured_settings()
            from agent_with_compression import CompressionAwareLlmAgent
            _var_var_66 = CompressionAwareLlmAgent(model=_var_var_12, name=app_name, instruction=_var_var_27, generate_content_config=types.GenerateContentConfig(temperature=_var_var_1, automatic_function_calling=types.AutomaticFunctionCallingConfig(maximum_remote_calls=int(os.getenv('MAX_AFC_REMOTE_CALLS', '30')))), tools=_var_var_56, compression_enabled=_var_var_65.enable_context_compression, compression_threshold=_var_var_65.context_compression_threshold, compression_config=_var_var_65, context_id=f"manager_{_var_var_53}", settings=_var_var_36)
            logger.info(f"Manager agent created: model={_var_var_0}, tools={len(_var_var_56)}")
            return _var_var_66