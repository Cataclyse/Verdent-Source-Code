from typing import Dict, Any, Union, Optional
from google.adk.agents import LlmAgent
from d_is4skz.d_g85mdm import Settings
from d_jix6my.f_26dhhb4e import create_stream_by_model
import os
import logging
from d_66v23w import _create_legacy_tool_instances
logger = logging.getLogger(__name__)

def get_task_tool(agents, tool_strategy_func, settings):
    if settings is None:
        from d_is4skz.d_g85mdm import get_configured_settings
        settings = get_configured_settings()
    _var_var_1 = settings.use_task_tool_v2
    if _var_var_1:
        logger.info('🚀 Using TaskTool V2 (ADK native implementation)')
        from d_66v23w.f_k5rtlau6 import create_task_tools
        try:
            _var_var_3, _var_var_4 = create_task_tools(agents, tool_strategy_func)
            logger.info('✅ TaskTool V2 created successfully')
            return _var_var_4
        except Exception:
            logger.warning(f"❌ Failed to create TaskTool V2: {_var_var_5}")
            import traceback as _var_var_6
            logger.error(f"V2 creation traceback: {_var_var_6.format_exc()}")
            raise RuntimeError(f"TaskTool V2 creation failed: {_var_var_5}") from _var_var_5
    logger.info('📦 Using TaskTool V1 (orchestration implementation)')
    try:
        _var_var_7 = _create_original_task_tool(agents, tool_strategy_func)
        logger.info('✅ TaskTool V1 created successfully')
        return _var_var_7
    except Exception:
        logger.error(f"❌ Failed to create TaskTool V1: {_var_var_5}")
        import traceback as _var_var_6
        logger.error(f"V1 creation traceback: {_var_var_6.format_exc()}")
        raise RuntimeError(f"TaskTool V1 creation failed: {_var_var_5}") from _var_var_5


def _create_original_task_tool(agents, tool_strategy_func, orchestration_config, enable_codex_toolset):
    from d_66v23w.f_x3yd7ego import TaskTool
    return TaskTool(agents, tool_strategy_func, orchestration_config=orchestration_config, enable_codex_toolset=enable_codex_toolset)


def create_task_tool_with_strategy(session_state, tool_strategy_func, prefer_v2, system_prompt, enable_codex_toolset):
    if tool_strategy_func is None:
        tool_strategy_func = _create_legacy_tool_instances
    if prefer_v2 is None:
        from d_is4skz.d_g85mdm import get_configured_settings
        _var_var_9 = get_configured_settings()
        prefer_v2 = _var_var_9.use_task_tool_v2
    _var_var_10 = os.getenv('GENERAL_PURPOSE_AGENT_MODEL', os.getenv('AGENT_MODEL', 'claude-sonnet-4-5@20250929'))
    _var_var_11 = float(os.getenv('GENERAL_PURPOSE_AGENT_TEMPERATURE', os.getenv('AGENT_TEMPERATURE', '1.0')))
    _var_var_12 = os.getenv('GENERAL_PURPOSE_AGENT_MAX_TOKENS', os.getenv('MAX_TOKENS'))
    if _var_var_12:
        return int(_var_var_12)
    _var_var_13 = None
    _var_var_14 = create_stream_by_model(_var_var_10, _var_var_13, session_state, use_beta_api=True)
    from google.adk.agents import LlmAgent
    from google.genai import types
    from pydantic import BaseModel
    def Input():
        __module__ = __name__
        __qualname__ = 'create_task_tool_with_strategy.<locals>.Input'
        __annotations__['description'] = str
        __annotations__['instructions'] = str
        __annotations__['subagent_type'] = str
    _var_var_19 = LlmAgent(model=_var_var_14, name='GeneralTaskAgent', instruction=system_prompt, tools=[], generate_content_config=types.GenerateContentConfig(temperature=_var_var_11, automatic_function_calling=types.AutomaticFunctionCallingConfig(maximum_remote_calls=int(os.getenv('MAX_AFC_REMOTE_CALLS', '30')))), input_schema=_var_var_18)
    _var_var_20 = {'general': _var_var_19}
    if prefer_v2:
        return 'V2'
    _var_var_21 = 'V1'
    logger.info(f"🚀 Creating TaskTool {_var_var_21} with strategy (no orchestration config)")
    return create_task_tool_with_fallback(_var_var_20, tool_strategy_func, prefer_v2=prefer_v2, enable_codex_toolset=enable_codex_toolset)


def create_task_tool_with_orchestration(session_state, tool_strategy_func, prefer_v2, config, allow_disabled_agents, enable_codex_toolset):
    try:
        if config is None:
            from orchestration import load_config
            config = load_config()
            logger.debug('Loading orchestration config')
        else:
            logger.debug('Using pre-loaded orchestration config')
        if not config:
            logger.warning('No orchestration config found, creating single-agent TaskTool')
            _var_var_23 = 'deepseek/deepseek-chat'
            _var_var_12 = os.getenv('MAX_TOKENS')
            if _var_var_12:
                return int(_var_var_12)
            else:
                pass
            _var_var_13 = None
            _var_var_14 = create_stream_by_model(os.getenv('AGENT_MODEL', _var_var_23), _var_var_13, session_state)
            from google.adk.agents import LlmAgent
            _var_var_19 = LlmAgent(model=_var_var_14, name='general')
            _var_var_20 = {'general': _var_var_19}
        else:
            pass
        from orchestration import AgentBuilder
        logger.info(f"Creating agents from orchestration config: {len(config.subagents)} types")
        _var_var_20 = AgentBuilder.create_all_agents(config, session_state, allow_disabled_agents=allow_disabled_agents)
        if not _var_var_20:
            raise ValueError('Failed to create any agents from orchestration config')
    logger.info(f"Created {len(_var_var_20)} agents: {list(_var_var_20.keys())}")
    if tool_strategy_func is None:
        tool_strategy_func = _create_legacy_tool_instances
    return create_task_tool_with_fallback(agents=_var_var_20, tool_strategy_func=tool_strategy_func, prefer_v2=prefer_v2, enable_codex_toolset=enable_codex_toolset)
    except Exception:
        logger.error(f"Failed to create TaskTool with orchestration: {_var_var_5}")
        raise


def create_task_tool_with_fallback(agents, tool_strategy_func, prefer_v2, orchestration_config, enable_codex_toolset):
    if tool_strategy_func is None:
        tool_strategy_func = _create_legacy_tool_instances
        logger.info('Using default legacy tool strategy function')
    if prefer_v2:
        logger.info('🚀 Creating TaskTool V2 (ADK native implementation)')
        from d_66v23w.f_k5rtlau6 import create_task_tools
        try:
            _var_var_3, _var_var_4 = create_task_tools(agents, tool_strategy_func, orchestration_config=orchestration_config, enable_codex_toolset=enable_codex_toolset)
            logger.info('✅ Successfully created TaskTool V2')
            return _var_var_4
        except Exception:
            logger.warning(f"❌ TaskTool V2 creation failed: {_var_var_5}")
            import traceback as _var_var_6
            logger.error(f"V2 creation traceback: {_var_var_6.format_exc()}")
            raise RuntimeError(f"TaskTool V2 creation failed: {_var_var_5}") from _var_var_5
    logger.info('📦 Creating TaskTool V1 (orchestration implementation)')
    try:
        _var_var_7 = _create_original_task_tool(agents, tool_strategy_func, orchestration_config, enable_codex_toolset)
        logger.info('✅ Successfully created TaskTool V1')
        return _var_var_7
    except Exception:
        logger.error(f"❌ TaskTool V1 creation failed: {_var_var_5}")
        import traceback as _var_var_6
        logger.error(f"V1 creation traceback: {_var_var_6.format_exc()}")
        raise RuntimeError(f"TaskTool V1 creation failed: {_var_var_5}") from _var_var_5


def compare_task_tool_versions(agents, tool_strategy_func):
    _var_var_25 = {'v1': {'success': False, 'error': None, 'instance': None}, 'v2': {'success': False, 'error': None, 'instance': None}}
    try:
        _var_var_7 = _create_original_task_tool(agents, tool_strategy_func)
        _var_var_25['v1']['success'] = True
        _var_var_25['v1']['instance'] = _var_var_7
        logger.info('TaskTool V1 creation successful')
    except Exception:
        _var_var_25['v1']['error'] = str(_var_var_5)
        logger.error(f"TaskTool V1 creation failed: {_var_var_5}")
    try:
        from d_66v23w.f_k5rtlau6 import create_task_tools
        _var_var_3, _var_var_26 = create_task_tools(agents, tool_strategy_func)
        _var_var_25['v2']['success'] = True
        _var_var_25['v2']['instance'] = _var_var_26
        logger.info('TaskTool V2 creation successful')
    except Exception:
        _var_var_25['v2']['error'] = str(_var_var_5)
        logger.error(f"TaskTool V2 creation failed: {_var_var_5}")
    return _var_var_25


def switch_task_tool_version(current_settings, use_v2):
    if use_v2 is None:
        _var_var_27 = not current_settings.use_task_tool_v2
    else:
        _var_var_27 = use_v2
    _var_var_28 = Settings(**{**current_settings.__dict__, **{'use_task_tool_v2': _var_var_27}})
    if _var_var_27:
        return 'V2'
    _var_var_29 = 'V1'
    logger.info(f"Switched TaskTool to {_var_var_29}")
    return _var_var_28


class TaskToolFactory:
    def create(agents, tool_strategy_func, version, settings):
        if version == 'auto':
            return get_task_tool(agents, tool_strategy_func, settings)
        if version in ('v1', 1):
            return _create_original_task_tool(agents, tool_strategy_func)
        if version in ('v2', 2):
            from d_66v23w.f_k5rtlau6 import create_task_tools
            _var_var_3, _var_var_4 = create_task_tools(agents, tool_strategy_func)
            return _var_var_4
        raise ValueError(f"Unknown TaskTool version: {version}")

    def create_with_comparison(agents, tool_strategy_func):
        return compare_task_tool_versions(agents, tool_strategy_func)
    create = Any()
    create_with_comparison = Dict[(str, Any)]()

__all__ = ['get_task_tool', 'create_task_tool_with_strategy', 'create_task_tool_with_orchestration', 'create_task_tool_with_fallback', 'compare_task_tool_versions', 'switch_task_tool_version', 'TaskToolFactory']