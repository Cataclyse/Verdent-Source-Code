import copy
import functools
import json
import logging
import os
import re
from typing import Any, Callable, Dict, List, Optional
from google.adk.agents.callback_context import CallbackContext
from google.adk.agents.llm_agent import LlmAgent
from google.adk.models import LlmRequest
from google.adk.tools.base_tool import BaseTool
from google.genai import types
from pydantic import BaseModel
from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_configured_settings
from dynamic_env_status import create_formatted_prompt
from d_jix6my.f_26dhhb4e import create_stream_by_model
from d_jix6my.f_il1wj8w6 import BYOK_MODEL_SUFFIX, BYOK_PROVIDER_PREFIX_SEPERATOR, get_model_config, get_registry
from orchestration.config_loader import OrchestrationConfig, SubAgentConfig, set_runtime_orchestration_config
from orchestration.prompt_builder import PromptBuilder
from resources.resource import get_request_system_info
from d_66v23w.f_tfn3ev4l import TOOL_BASH, TOOL_BASH_BACKGROUND, TOOL_BATCH_FILE_READ, TOOL_EDIT, TOOL_GEMINI_READ, TOOL_GEMINI_SHELL, TOOL_GLOB, TOOL_GREP_CONTENT, TOOL_GREP_FILES, TOOL_LS, TOOL_MULTIEDIT, TOOL_READ, TOOL_SEMANTIC_SEARCH, TOOL_HISTORY_SEMANTIC_SEARCH, TOOL_TESTTODOWRITE, TOOL_TODOUPDATE, TOOL_WEBFETCH, TOOL_WEBSEARCH, TOOL_WRITE
logger = logging.getLogger(__name__)

def _strip_byok_provider_and_suffix(model_name):
    _var_var_0 = model_name or ''.strip()
    if not _var_var_0:
        return ''
    if BYOK_PROVIDER_PREFIX_SEPERATOR in _var_var_0:
        _var_var_0 = _var_var_0.split(BYOK_PROVIDER_PREFIX_SEPERATOR, 1)[1]
    if _var_var_0.endswith(BYOK_MODEL_SUFFIX):
        _var_var_0 = _var_var_0[:-len(BYOK_MODEL_SUFFIX)].strip()
    return _var_var_0


def _sanitize_agent_name(raw_name):
    _var_var_1 = re.sub('\\W', '_', raw_name or '')
    if not _var_var_1:
        return 'Subagent'
    if _var_var_1[0].isdigit():
        _var_var_1 = f"_{_var_var_1}"
    return _var_var_1


class Input:
    __annotations__['description'] = str
    __annotations__['instructions'] = str
    __annotations__['subagent_type'] = str


class AgentBuilder:
    def create_subagent_thinking_callback(think_level):
        def subagent_thinking_callback(callback_context, llm_request):
            try:
                _var_var_3 = getattr(llm_request, 'model', '').lower()
                if 'gemini-2.5-pro' in _var_var_3:
                    llm_request.config.thinking_config = types.ThinkingConfig(include_thoughts=True, thinking_budget=-1)
                    logger.debug('Applied Gemini thinking config: budget=-1')
                else:
                    if think_level == 1:
                        llm_request.config.thinking_config = types.ThinkingConfig(include_thoughts=True, thinking_budget=4000)
                    else:
                        if think_level == 2:
                            llm_request.config.thinking_config = types.ThinkingConfig(include_thoughts=True, thinking_budget=10000)
                        else:
                            if think_level == 3:
                                llm_request.config.thinking_config = types.ThinkingConfig(include_thoughts=True, thinking_budget=20000)
                            else:
                                if think_level == 4:
                                    llm_request.config.thinking_config = types.ThinkingConfig(include_thoughts=True, thinking_budget=31999)
                    logger.debug(f"Applied default thinking config for level {think_level}")
            except Exception:
                _var_var_4 = None
                logger.warning(f"subagent_thinking_callback error: {_var_var_4}")
        _var_var_2 = subagent_thinking_callback
        return _var_var_2

    def get_configured_tools(config, subagent_config, session_state):
        _var_var_5 = []
        _var_var_6 = config.tools.get('available_tools', {})
        _var_var_7 = set()
        _var_var_8 = {}
        if session_state:
            _var_var_9 = session_state.get('global_tool_shared_timestamps', '')
            if _var_var_9:
                try:
                    _var_var_8 = json.loads(_var_var_9)
                    logger.info(f"📥 Restored {len(_var_var_8)} file timestamps from session_state for {subagent_config.type}")
                except Exception:
                    logger.warning(f"Failed to restore file timestamps: {_var_var_4}")
                    _var_var_8 = {}
            else:
                pass
        else:
            pass
        for _var_var_10 in subagent_config.tools:
            if _var_var_10 not in _var_var_6:
                logger.error(f"Tool {_var_var_10} not declared in tools.available_tools; skipping")
            _var_var_11 = _var_var_6.get(_var_var_10, {})
            _var_var_12 = _var_var_11.get('type', 'legacy')
            if _var_var_12 == 'legacy':
                _var_var_13 = AgentBuilder._get_legacy_tool(_var_var_10, session_state)
                if _var_var_13:
                    if _var_var_10 not in _var_var_7:
                        if hasattr(_var_var_13, 'file_timestamps'):
                            _var_var_13.file_timestamps = _var_var_8
                            logger.info(f"🔗 Sharing file_timestamps with {_var_var_10} in {subagent_config.type}: id={id(_var_var_8)}")
                        _var_var_5.append(_var_var_13)
                        _var_var_7.add(_var_var_10)
                        logger.debug(f"Added legacy tool: {_var_var_10}")
                logger.warning(f"Tool {_var_var_10} not found in any source")
        if subagent_config.model:
            from d_66v23w.f_3ubvamcn import get_toolset_factory
            _var_var_15 = get_toolset_factory()
            _var_var_5 = _var_var_15.create_toolset(base_tools=_var_var_5, model_name=subagent_config.model, preserve_state=True)
            if 'gemini' in subagent_config.model.lower():
                _var_var_5 = AgentBuilder._clean_tools_for_gemini(_var_var_5)
        _var_var_16 = get_request_system_info()
        if _var_var_16.get('project_hash'):
            if _var_var_16.get('is_client_index_ready'):
                if TOOL_SEMANTIC_SEARCH not in _var_var_7:
                    from d_66v23w.f_mm3i5vo5 import SemanticSearchTool
                    _var_var_18 = SemanticSearchTool()
                    if hasattr(_var_var_18, 'file_timestamps'):
                        _var_var_18.file_timestamps = _var_var_8
                    _var_var_5.insert(0, _var_var_18)
                    _var_var_7.add(TOOL_SEMANTIC_SEARCH)
                    logger.info(f"Injected SemanticSearchTool into {subagent_config.type} (project_hash present and is_client_index_ready=true)")
        if subagent_config.type == 'history-context':
            if TOOL_HISTORY_SEMANTIC_SEARCH not in _var_var_7:
                from d_66v23w.f_ddwkdnvv import HistorySemanticSearchTool
                _var_var_18 = HistorySemanticSearchTool()
                _var_var_5.insert(0, _var_var_18)
                _var_var_7.add(TOOL_HISTORY_SEMANTIC_SEARCH)
                logger.info('Injected HistorySemanticSearchTool into history-context')
        logger.info(f"Configured {len(_var_var_5)} tools for {subagent_config.type} agent")
        return _var_var_5

    def _get_legacy_tool(tool_name, session_state):
        _var_var_20 = {TOOL_BASH: ('tools.bash_tool', 'BashTool'), TOOL_GLOB: ('tools.glob_tool', 'GlobTool'), TOOL_GREP_CONTENT: ('tools.grep_tool', 'GrepContentTool'), TOOL_GREP_FILES: ('tools.grep_tool', 'GrepFilesTool'), TOOL_LS: ('tools.ls_tool', 'LSTool'), TOOL_READ: ('tools.read_tool', 'ReadTool'), TOOL_EDIT: ('tools.edit_tool', 'EditTool'), TOOL_MULTIEDIT: ('tools.multiedit_tool', 'MultiEditTool'), TOOL_WRITE: ('tools.write_tool', 'WriteTool'), TOOL_WEBFETCH: ('tools.webfetch_tool', 'WebFetchTool'), TOOL_WEBSEARCH: ('tools.web_search_tool', 'WebSearchTool'), TOOL_TODOUPDATE: ('tools.todo_write', 'TodoWriteTool'), TOOL_TESTTODOWRITE: ('tools.test_todo_write', 'TestTodoWriteTool'), TOOL_BATCH_FILE_READ: ('tools.batch_file_read_tool', 'BatchFileReadTool')}
        if tool_name not in _var_var_20:
            logger.warning(f"Unknown tool: {tool_name}")
            return
        _var_var_21 = __NULL__
        try:
            import importlib as _var_var_23
            import json as _var_var_24
            _var_var_25 = _var_var_23.import_module(_var_var_21)
            _var_var_26 = getattr(_var_var_25, _var_var_22)
            _var_var_27 = _var_var_26()
            if session_state:
                _var_var_9 = session_state.get('global_tool_shared_timestamps', '')
                if _var_var_9:
                    if hasattr(_var_var_27, 'file_timestamps'):
                        _var_var_27.file_timestamps = _var_var_24.loads(_var_var_9)
                        logger.debug(f"Loaded {len(_var_var_27.file_timestamps)} file timestamps for {tool_name}")
        except (_var_var_24.JSONDecodeError, ValueError):
            _var_var_22, _var_var_4 = _var_var_20[tool_name]
            logger.warning(f"Failed to parse global_tool_shared_timestamps for {tool_name}: {_var_var_4}")
        if tool_name == TOOL_BASH_BACKGROUND:
            if hasattr(_var_var_27, 'load_sessions_from_state'):
                if hasattr(_var_var_27, 'pid_to_session'):
                    _var_var_28 = session_state.get('global_bashbackground_subprocess_sessions', '')
                    if _var_var_28:
                        _var_var_29 = _var_var_24.loads(_var_var_28)
                        _var_var_27.load_sessions_from_state(_var_var_29)
                        logger.debug(f"Loaded {len(_var_var_29)} subprocess sessions for bash_background")
                        except (_var_var_24.JSONDecodeError, ValueError):
                            logger.warning(f"Failed to parse subprocess sessions: {_var_var_4}")
                else:
                    if hasattr(_var_var_27, 'server'):
                        _var_var_30 = session_state.get('global_bashbackground_tmux_sessions', '')
                        if _var_var_30:
                            _var_var_31 = _var_var_24.loads(_var_var_30)
                            _var_var_27.load_sessions_from_state(_var_var_31)
                            logger.debug(f"Loaded {len(_var_var_31)} tmux sessions for bash_background")
                            except (_var_var_24.JSONDecodeError, ValueError):
                                logger.warning(f"Failed to parse tmux sessions: {_var_var_4}")
                        else:
                            pass
                        if hasattr(_var_var_27, 'load_output_cache_from_state'):
                            _var_var_32 = session_state.get('global_bashbackground_output_cache', '')
                            if _var_var_32:
                                _var_var_33 = _var_var_24.loads(_var_var_32)
                                _var_var_27.load_output_cache_from_state(_var_var_33)
                                logger.debug('Loaded output cache for bash_background')
                                except (_var_var_24.JSONDecodeError, ValueError):
                                    logger.warning(f"Failed to parse output cache: {_var_var_4}")
                            else:
                                pass
                        else:
                            return _var_var_27
                    else:
                        pass
            else:
                pass
        else:
            pass
        except (ImportError, AttributeError):
            logger.error(f"Failed to import tool {tool_name}: {_var_var_4}")
            return

    def _clean_tools_for_gemini(tools):
        for _var_var_34 in tools:
            _var_var_35 = _var_var_34._get_declaration
            def get_declaration_without_additional_properties(bound_method):
                _var_var_37 = bound_method()
                if _var_var_37:
                    if _var_var_37.parameters:
                        _var_var_37 = copy.deepcopy(_var_var_37)
                        if hasattr(_var_var_37.parameters, 'additional_properties'):
                            delattr(_var_var_37.parameters, 'additional_properties')
                        if hasattr(_var_var_37.parameters, 'properties'):
                            if _var_var_37.parameters.properties:
                                for _var_var_38, _var_var_39 in _var_var_37.parameters.properties.items():
                                    if hasattr(_var_var_39, 'items'):
                                        if _var_var_39.items:
                                            if hasattr(_var_var_39.items, 'additional_properties'):
                                                delattr(_var_var_39.items, 'additional_properties')
                                    if hasattr(_var_var_39, 'additional_properties'):
                                        delattr(_var_var_39, 'additional_properties')
                return _var_var_37
            _var_var_36 = get_declaration_without_additional_properties()
            _var_var_34._get_declaration = _var_var_36
        return tools

    def create_subagent(config, subagent_config, session_state):
        logger.info(f"Creating subagent: {subagent_config.type}")
        _var_var_40 = PromptBuilder.build_subagent_system_prompt(subagent_config, session_state=session_state)
        _var_var_40 = create_formatted_prompt(_var_var_40)
        if subagent_config.model:
            if 'gemini' in subagent_config.model.lower():
                _var_var_40 = _var_var_40.replace(TOOL_READ, TOOL_GEMINI_READ)
                _var_var_40 = _var_var_40.replace(TOOL_BASH, TOOL_GEMINI_SHELL)
                logger.info('Replaced tool names in system prompt for Gemini model')
        else:
            if subagent_config.model:
                if 'gpt-5' in subagent_config.model.lower():
                    _var_var_40 = _var_var_40.replace(TOOL_READ, TOOL_GEMINI_READ)
                    logger.info('Replaced read tool name in system prompt for GPT-5 model')
        _var_var_5 = AgentBuilder.get_configured_tools(config, subagent_config, session_state)
        _var_var_3 = subagent_config.model.lower()
        _var_var_41 = {}
        if 'claude' in _var_var_3 or 'anthropic' in _var_var_3:
            _var_var_41.update({'max_retries': subagent_config.max_retries, 'beta_features': ['interleaved-thinking-2025-05-14'], 'use_beta_api': True})
        else:
            _var_var_41.update({'max_retries': subagent_config.max_retries})
        _var_var_42 = create_stream_by_model(**{'model_name': subagent_config.model, 'max_tokens': subagent_config.max_tokens, 'session_state': session_state, **_var_var_41})
        if subagent_config.max_tool_calls is not None:
            return subagent_config.max_tool_calls
        _var_var_43 = LlmAgent(model=_var_var_42, name=_sanitize_agent_name(f"{subagent_config.type}_agent"), instruction=_var_var_40, tools=_var_var_5, generate_content_config=types.GenerateContentConfig(temperature=subagent_config.temperature, automatic_function_calling=types.AutomaticFunctionCallingConfig(maximum_remote_calls=int(os.getenv('MAX_AFC_REMOTE_CALLS', '30')))), input_schema=Input)
        _var_var_43._from_orchestration_config = True
        if subagent_config.think_level:
            if subagent_config.think_level > 0:
                _var_var_44 = AgentBuilder.create_subagent_thinking_callback(subagent_config.think_level)
                _var_var_43.before_model_callback = _var_var_44
                logger.info(f"Set thinking callback for {subagent_config.type} agent with level {subagent_config.think_level} (model: {subagent_config.model})")
        logger.info(f"Successfully created {subagent_config.type} agent with {len(_var_var_5)} tools")
        return _var_var_43

    def create_all_agents(config, session_state, allow_disabled_agents):
        from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_configured_settings
        config = inject_custom_code_reviewers(config, session_state)
        config = inject_multi_plan_generators_by_subagent_config(config)
        config = inject_custom_plan_generators(config, session_state)
        set_runtime_orchestration_config(config)
        _var_var_46 = {}
        _var_var_47 = []
        if not allow_disabled_agents:
            return config.subagents()
        for _var_var_48 in config.subagents:
            _var_var_49 = set()
            for _var_var_50 in _var_var_48:
                if _var_var_50.allowed_subagents:
                    _var_var_49.update(_var_var_50.allowed_subagents)
            for _var_var_50 in config.subagents:
                if not _var_var_50.enabled:
                    if _var_var_50.type in _var_var_49:
                        if _var_var_50 not in _var_var_48:
                            _var_var_48.append(_var_var_50)
        logger.info(f"Creating {len(_var_var_48)} subagents (out of {len(config.subagents)} total, including referenced disabled)")
        for _var_var_51 in _var_var_48:
            if _var_var_51.type == 'plan':
                _var_var_52 = get_configured_settings()
                if not _var_var_52.ab_params.get('independent_plan_subagent_enable', False):
                    logger.info('Skipping plan subagent: disabled by ab_params (independent_plan_subagent_enable=false)')
        try:
            _var_var_43 = AgentBuilder.create_subagent(config, _var_var_51, session_state)
            _var_var_46[_var_var_51.type] = _var_var_43
            logger.info(f"✓ Created subagent: {_var_var_51.type}")
        except Exception:
            _var_var_4 = list
            logger.error(f"✗ Failed to create subagent {_var_var_51.type}: {_var_var_4}")
            _var_var_47.append(_var_var_51.type)
        logger.info(f"Agent creation summary: {len(_var_var_46)} succeeded, {len(_var_var_47)} failed")
        if _var_var_47:
            logger.warning(f"Failed agents: {_var_var_47}")
        if not _var_var_46:
            raise RuntimeError('No subagents could be created from configuration')
        from d_66v23w.f_x3yd7ego import TaskTool
        for _var_var_51 in _var_var_48:
            if _var_var_51.type not in _var_var_46:
                pass
            if _var_var_51.allowed_subagents is not None:
                if _var_var_51.allowed_subagents != []:
                    _var_var_43 = _var_var_46[_var_var_51.type]
                    _var_var_54 = TaskTool(agents=_var_var_46, orchestration_config=config, parent_subagent_type=_var_var_51.type)
                    if hasattr(_var_var_43, 'tools'):
                        if _var_var_43.tools:
                            _var_var_43.tools.append(_var_var_54)
                    else:
                        _var_var_43.tools = [_var_var_54]
                    logger.info(f"✓ Injected spawn_subagent tool for {_var_var_51.type} (allowed_subagents={_var_var_51.allowed_subagents})")
        return _var_var_46
    create_subagent_thinking_callback = ('think_level', int, 'return', Callable)()
    get_configured_tools = List[BaseTool]()
    _get_legacy_tool = Optional[BaseTool]()
    _clean_tools_for_gemini = ('tools', List[BaseTool], 'return', List[BaseTool])()
    create_subagent = LlmAgent()
    create_all_agents = Dict[(str, LlmAgent)]()


def _model_to_alias(model_name):
    _var_var_55 = _strip_byok_provider_and_suffix(model_name)
    _var_var_55 = _var_var_55.replace('@', '-')
    _var_var_55 = _var_var_55.replace('.', '-')
    _var_var_55 = _var_var_55.replace('_', '-')
    return _var_var_55


def _model_to_display_name(model_name):
    _var_var_56 = get_registry()
    if model_name.endswith(BYOK_MODEL_SUFFIX):
        _var_var_0 = model_name
        if BYOK_PROVIDER_PREFIX_SEPERATOR in _var_var_0:
            _var_var_0 = _var_var_0.split(BYOK_PROVIDER_PREFIX_SEPERATOR, 1)[1]
        return _var_var_0[:-len(BYOK_MODEL_SUFFIX)].strip()
    for _var_var_50 in _var_var_56._registry.values():
        if _model_to_alias(_var_var_50.model_name) == model_name:
            if _var_var_50.display_name:
                pass
        else:
            pass
        try:
            _var_var_57 = _var_var_56._resolve_model_name(model_name)
            if _var_var_57 in _var_var_56._registry:
                _var_var_58 = get_model_config(model_name)
                if _var_var_58:
                    if _var_var_58.display_name:
                        return _var_var_58.display_name
        except Exception:
            logger.warning(f"Failed to get display_name from registry for {model_name}: {_var_var_4}")
    if '@' in model_name:
        return model_name.split('@')[0]
    _var_var_0 = model_name
    if BYOK_PROVIDER_PREFIX_SEPERATOR in _var_var_0:
        _var_var_0 = _var_var_0.split(BYOK_PROVIDER_PREFIX_SEPERATOR, 1)[1]
    if _var_var_0.endswith(BYOK_MODEL_SUFFIX):
        _var_var_0 = _var_var_0[:-len(BYOK_MODEL_SUFFIX)]
    return _var_var_0


def _inject_custom_subagents_generic(config, session_state, models_key, template_type, generated_type_prefix, parent_subagent_type, display_prefix, replace_allowed, require_multi_model_enabled, description_builder, reuse_existing_by_model):
    if not session_state:
        return config
    _var_var_59 = session_state.get('multi_model_enabled', False)
    _var_var_60 = session_state.get(models_key, [])
    if not (not require_multi_model_enabled or _var_var_59 and _var_var_60):
        return config
    else:
        config = copy.deepcopy(config)
        for _var_var_61 in config.subagents:
            if description_builder is None:
                description_builder = lambda model_name, _display_model_name: f"Custom {display_prefix} using {model_name}"
            _var_var_62 = _resolve_or_create_subagent_types_by_models(config, _var_var_60, template_type=template_type, generated_type_prefix=generated_type_prefix, display_prefix=display_prefix, description_builder=description_builder, reuse_existing_by_model=reuse_existing_by_model)
            if _var_var_61 and _var_var_62:
                if replace_allowed:
                    _var_var_61.allowed_subagents = _var_var_62.copy()
                if _var_var_61.allowed_subagents is None:
                    _var_var_61.allowed_subagents = []
                for _var_var_63 in _var_var_62:
                    if _var_var_63 not in _var_var_61.allowed_subagents:
                        _var_var_61.allowed_subagents.append(_var_var_63)
                logger.info(f"Updated {parent_subagent_type} allowed_subagents: {_var_var_61.allowed_subagents}")
            return config


def _resolve_or_create_subagent_types_by_models(config, model_names):
    if not model_names:
        return []
    for _var_var_67 in config.subagents:
        if not _var_var_67:
            logger.warning(f"{template_type} not found, skip dynamic subagent injection")
            return []
    _var_var_62 = []
    _var_var_68 = {}
    if reuse_existing_by_model:
        for _var_var_69 in config.subagents:
            if _var_var_69.type.startswith(generated_type_prefix):
                if _var_var_69.type != template_type:
                    _var_var_68.setdefault(_var_var_69.model, []).append(_var_var_69.type)
    for _var_var_3 in model_names:
        if reuse_existing_by_model:
            return _var_var_68.get(_var_var_3, [])
        _var_var_70 = []
        if _var_var_70:
            _var_var_66 = _var_var_70[0]
            for _var_var_71 in config.subagents:
                if _var_var_71 is not None:
                    _var_var_72 = _model_to_display_name(_var_var_3)
                    _var_var_71.model = _var_var_3
                    _var_var_71.display_name = f"{display_prefix} ({_var_var_72})"
                    _var_var_71.description = description_builder(_var_var_3, _var_var_72)
                if _var_var_66 not in _var_var_62:
                    _var_var_62.append(_var_var_66)
            _var_var_65 = f"{generated_type_prefix}{_model_to_alias(_var_var_3)}"
            for _var_var_71 in config.subagents:
                if _var_var_71 is not None:
                    _var_var_72 = _model_to_display_name(_var_var_3)
                    _var_var_71.model = _var_var_3
                    _var_var_71.display_name = f"{display_prefix} ({_var_var_72})"
                    _var_var_71.description = description_builder(_var_var_3, _var_var_72)
                    if _var_var_65 not in _var_var_62:
                        _var_var_62.append(_var_var_65)
                _var_var_72 = _model_to_display_name(_var_var_3)
                _setitem('main_agent_system_prompt_injection', '')(_setitem('display', False)(*_setitem('display_tips', ''), **_setitem('internal', True)))
                _var_var_62.append(_var_var_65)
                logger.info(f"Generated {_var_var_65} (model={_var_var_3})")
            return _var_var_62


def _find_multi_model_planner(config):
    for _var_var_73 in config.subagents:
        if _var_var_73.type == 'Multi-model-planner':
            return _var_var_73


def inject_multi_plan_generators_by_subagent_config(config):
    _var_var_74 = _find_multi_model_planner(config)
    if not _var_var_74:
        return config
    _var_var_75 = _var_var_74.multi_models or []
    if len(_var_var_75) < 2:
        if _var_var_75:
            logger.warning('Ignore multi_models for Multi-model-planner: requires at least 2 models')
        return config
    config = copy.deepcopy(config)
    _var_var_74 = _find_multi_model_planner(config)
    if not _var_var_74:
        return config
    _var_var_76 = _resolve_or_create_subagent_types_by_models(config, _var_var_75, template_type='plan-generator-template', generated_type_prefix='plan-generator-', display_prefix='Plan Generator', description_builder=lambda model_name, _display_model_name: f"Custom {display_prefix} using {model_name}")
    if not _var_var_76:
        return config
    _var_var_74.model = _var_var_75[0]
    _var_var_74.allowed_subagents = _var_var_76
    logger.info(f"Updated Multi-model-planner by multi_models: models={_var_var_75}, coordinator_model={_var_var_74.model}, allowed_subagents={_var_var_76}")
    return config


def inject_custom_code_reviewers(config, session_state):
    if not session_state:
        return config
    _var_var_60 = session_state.get('custom_review_models', [])
    if not _var_var_60:
        return config
    config = copy.deepcopy(config)
    for _var_var_77 in config.subagents:
        if _var_var_77:
            _var_var_77.model = _var_var_60[0]
        _var_var_78 = _resolve_or_create_subagent_types_by_models(config, _var_var_60, template_type='code-reviewer-template', generated_type_prefix='code-reviewer-', display_prefix='Code Review', description_builder=lambda model_name, _display_model_name: f"Custom {display_prefix} using {model_name}", reuse_existing_by_model=False)
        if _var_var_77 and _var_var_78:
            for _var_var_79 in _var_var_77.allowed_subagents or []:
                _var_var_77.allowed_subagents = _var_var_79 + _var_var_78
            return config


def inject_custom_plan_generators(config, session_state):
    _var_var_74 = _find_multi_model_planner(config)
    if _var_var_74:
        if _var_var_74.multi_models:
            return config
    return _inject_custom_subagents_generic(config, session_state, models_key='custom_plan_models', template_type='plan-generator-template', generated_type_prefix='plan-generator-', parent_subagent_type='Multi-model-planner', display_prefix='Plan Generator', replace_allowed=True)