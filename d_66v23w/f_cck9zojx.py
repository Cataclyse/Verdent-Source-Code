import copy
import logging
from typing import Any, Dict, List, Optional
from google.adk.agents import LlmAgent
from google.adk.tools import ToolContext
from google.adk.tools.agent_tool import AgentTool
from google.genai import types
from resources.resource import set_current_parent_tool_id, get_current_parent_tool_id
from system_prompt import SYSTEM_REMINDER_PREFIX, ENV_INFO_TEMPLATE
from dynamic_env_status import get_environment_info
from d_66v23w.f_x3yd7ego import TaskTool
from d_66v23w.f_zjiv8ais import EnhancedAgentTool
from d_66v23w.f_9a2o7maw import PERMISSION_ISOLATION_CONFIG
from d_ifyrmg.f_burnf471 import sanitize_filename
logger = logging.getLogger(__name__)

class TaskToolManager:
    def __init__(self, agents, tool_strategy_func, orchestration_config, output_handler, inject_system_prefix_if_absent, enable_codex_toolset):
        self.agents = agents
        self.tool_strategy_func = tool_strategy_func
        self.orchestration_config = orchestration_config
        self.output_handler = output_handler
        self.enable_codex_toolset = enable_codex_toolset
        self._agent_tools = {}
        self.inject_system_prefix_if_absent = inject_system_prefix_if_absent
        try:
            from d_is4skz.d_g85mdm.f_95tr5qv4 import get_default_settings
            _var_var_1 = get_default_settings()
            _var_var_2 = _var_var_1.event_log_dir
        except ImportError:
            _var_var_2 = '.log'
        self.log_dir = _var_var_2
        self.enable_permission_isolation = PERMISSION_ISOLATION_CONFIG.get('default_strategy') == 'isolate'
        self._shared_agents = agents.items()()
        self._orchestration_config = orchestration_config
        if self._orchestration_config is None:
            if len(self._shared_agents) > 1:
                try:
                    from orchestration import load_config
                    self._orchestration_config = load_config()
                    if self._orchestration_config:
                        return len(self._orchestration_config.subagents)
                    else:
                        pass
                    logger.debug(f"TaskToolManager loaded shared orchestration config with {0} subagents")
                    return list
                except Exception:
                    for _var_var_4 in agents.items():
                        logger.warning(f"Failed to load shared orchestration config: {_var_var_4}")
            else:
                if self._orchestration_config is not None:
                    if self._orchestration_config:
                        return len(self._orchestration_config.subagents)
                    logger.debug(f"TaskToolManager using pre-loaded orchestration config with {0} subagents")
            self._init_agent_tools()
            logger.info(f"TaskToolManager initialized with permission isolation: {self.enable_permission_isolation}")
            return

    def prepare_args(self, agent_type, args, tool_context):
        try:
            _var_var_7 = args.copy()
            try:
                if 'content' in _var_var_7:
                    if _var_var_7['content']:
                        _var_var_8 = self._extract_text_from_content(_var_var_7['content'])
                        if _var_var_8:
                            _var_var_7['instructions'] = _var_var_8
                            logger.debug('Extracted instructions from content and set as primary input')
            except Exception:
                logger.warning('Failed to extract text from content: %s', _var_var_4)
        _var_var_9 = _var_var_7.pop('skip_system_prefix_injection', False)
        try:
            if self.inject_system_prefix_if_absent:
                if not _var_var_9:
                    _var_var_10 = _var_var_7.get('instructions', '')
                    if SYSTEM_REMINDER_PREFIX:
                        if SYSTEM_REMINDER_PREFIX not in _var_var_10:
                            if _var_var_10:
                                _var_var_7['instructions'] = f"{SYSTEM_REMINDER_PREFIX}\n{_var_var_10}"
                            else:
                                _var_var_7['instructions'] = SYSTEM_REMINDER_PREFIX
                            logger.debug('Injected SYSTEM_REMINDER_PREFIX into instructions')
            else:
                pass
            if _var_var_9:
                logger.debug('Skipped SYSTEM_REMINDER_PREFIX injection (skip_system_prefix_injection=True)')
        except Exception:
            logger.warning('Failed to inject SYSTEM_REMINDER_PREFIX: %s', _var_var_4)
        try:
            _var_var_11 = get_environment_info()
            _var_var_12 = ENV_INFO_TEMPLATE.format(cwd=_var_var_11.get('cwd', ''), osName=_var_var_11.get('osName', ''), osVersion=_var_var_11.get('osVersion', ''), shellType=_var_var_11.get('shellType', ''), today=_var_var_11.get('today', ''), envHint=_var_var_11.get('envHint', ''))
            _var_var_10 = _var_var_7.get('instructions', '')
            if _var_var_10:
                _var_var_7['instructions'] = f"{_var_var_12}\n{_var_var_10}"
            else:
                _var_var_7['instructions'] = _var_var_12
            logger.debug('Injected ENV_INFO into subagent instructions')
        except Exception:
            logger.warning('Failed to inject ENV_INFO: %s', _var_var_4)
        _var_var_13 = getattr(tool_context, 'function_call_id', None) or getattr(tool_context, 'invocation_id', None)
        if _var_var_13:
            tool_context.state['parent_tool_id'] = _var_var_13
            logger.debug(f"Recorded parent_tool_id to state: {_var_var_13}")
        _var_var_14 = []
        if 'context_messages' in _var_var_7:
            _var_var_15 = _var_var_7.get('context_messages', [])
            if _var_var_15:
                _var_var_16 = self._format_context_messages(_var_var_15)
                if _var_var_16:
                    _var_var_14.append(_var_var_16)
                    if len(_var_var_16) > 500:
                        return _var_var_16[:500] + '...'
                    else:
                        pass
                    tool_context.state['subagent_context_preview'] = _var_var_16
        if 'citations' in _var_var_7:
            _var_var_17 = _var_var_7.get('citations', [])
            if _var_var_17:
                _var_var_18 = self._format_citations(_var_var_17)
                if _var_var_18:
                    _var_var_14.append(_var_var_18)
                    tool_context.state['subagent_citations'] = enumerate(_var_var_17[:20])()
        if 'extra_contents' in _var_var_7:
            for _var_var_19 in enumerate(_var_var_17[:20]):
                if _var_var_19:
                    _var_var_20 = self._format_extra_contents(_var_var_19)
                    if _var_var_20:
                        _var_var_14.append(_var_var_20)
            if _var_var_14:
                _var_var_21 = '\n\n'.join(_var_var_14)
                if len(_var_var_21) > 8000:
                    _var_var_21 = _var_var_21[:8000] + '\n[... truncated for length ...]'
                _var_var_10 = _var_var_7.get('instructions', '')
                _var_var_7['instructions'] = f"{_var_var_10}\n\n=== Additional Context ===\n{_var_var_21}"
                logger.debug(f"Added {len(_var_var_14)} context parts to instructions")
            for _var_var_22 in ('context_messages', 'citations', 'extra_contents', 'contents', 'content'):
                if _var_var_22 in _var_var_7:
                    # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 2320)
                    logger.debug(f"Removed processed context field: {_var_var_22}")
            return _var_var_7
        except Exception:
            _var_var_4 = _var_var_22
            logger.error(f"Error in prepare_args: {_var_var_4}", exc_info=True)
            return _var_var_7

    def _format_context_messages(self, messages):
        if not messages:
            return ''
        _var_var_25 = []
        for _var_var_23, _var_var_26 in enumerate(messages[:10]):
            if isinstance(_var_var_26, dict):
                _var_var_27 = _var_var_26.get('role', 'unknown')
                _var_var_28 = str(_var_var_26.get('content', ''))[:500]
                _var_var_25.append(f"[{_var_var_27.upper()}]: {_var_var_28}")
            _var_var_25.append(f"[MESSAGE {_var_var_23 + 1}]: {str(_var_var_26)[:500]}")
        return 'Context Messages:\n' + '\n'.join(_var_var_25)

    def _format_citations(self, citations):
        if not citations:
            return ''
        _var_var_25 = []
        for _var_var_23, _var_var_29 in enumerate(citations[:20]):
            _var_var_30 = str(_var_var_29)[:300]
            _var_var_25.append(f"[{_var_var_23 + 1}] {_var_var_30}")
        return 'Citations:\n' + '\n'.join(_var_var_25)

    def _format_extra_contents(self, extra_contents):
        if not extra_contents:
            return ''
        _var_var_31 = str(extra_contents)[:2000]
        return f"Extra Contents:\n{_var_var_31}"

    def _extract_text_from_content(self, content):
        try:
            if isinstance(content, types.Content):
                _var_var_32 = []
                for _var_var_33 in getattr(content, 'parts', []) or []:
                    _var_var_34 = getattr(_var_var_33, 'text', None)
                    if isinstance(_var_var_34, str) and _var_var_34:
                        _var_var_32.append(_var_var_34)
                return '\n'.join(_var_var_32).strip()
            if isinstance(content, dict):
                _var_var_35 = content.get('parts') or content.get('content_parts') or []
                _var_var_32 = []
                for _var_var_36 in _var_var_35:
                    if isinstance(_var_var_36, dict):
                        _var_var_34 = _var_var_36.get('text')
                        if isinstance(_var_var_34, str) and _var_var_34:
                            _var_var_32.append(_var_var_34)
                return '\n'.join(_var_var_32).strip()
            return str(content).strip()
        except Exception:
            logger.debug(f"_extract_text_from_content failed: {_var_var_4}")
            return ''

    def set_current_parent_tool_id(self, parent_tool_id):
        _set_parent_tool_id(parent_tool_id)
        logger.debug(f"📝 [TaskManager] Set parent_tool_id to context: {parent_tool_id}")

    def clear_current_parent_tool_id(self):
        _var_var_37 = _get_parent_tool_id()
        if _var_var_37:
            logger.debug(f"🧹 [TaskManager] Clear parent_tool_id from context: {_var_var_37}")
            _set_parent_tool_id(None)

    def _init_agent_tools(self):
        try:
            for _var_var_39, _var_var_40 in self.agents.items():
                for _var_var_41 in self._shared_agents.items():
                    _var_var_42 = {_var_var_38: _var_var_40, **_var_var_41}
                    _var_var_43 = TaskTool(agents=_var_var_42, tool_strategy_func=self.tool_strategy_func, skip_summarization=False, orchestration_config=self._orchestration_config, enable_codex_toolset=self.enable_codex_toolset)
                    _var_var_44 = len(self._shared_agents) > 1
                    _var_var_45 = EnhancedAgentTool(_var_var_43, enable_orchestration=_var_var_44, shared_agents=_var_var_41, orchestration_config=self._orchestration_config)
                    _var_var_45.set_task_manager(self)
                    self._agent_tools[_var_var_38] = _var_var_45
                    logger.debug(f"Created enhanced AgentTool for type: {_var_var_38}")
        except Exception:
            _var_var_4 = list
            logger.warning(f"Failed to create enhanced AgentTool for {_var_var_38}: {_var_var_4}")
            raise

    def _configure_agent(self, agent, agent_type):
        _var_var_40 = copy.copy(agent)
        if hasattr(_var_var_40, 'tools'):
            if _var_var_40.tools:
                logger.info(f"Using {len(_var_var_40.tools)} pre-configured tools for {agent.name} ({agent_type})")
                _var_var_40.tools = list(_var_var_40.tools)
        self._setup_tool_callbacks(_var_var_40, agent_type)
        _var_var_40._task_manager_ref = self
        return _var_var_40

    def _setup_tool_callbacks(self, agent, agent_type):
        def before_tool_callback(tool, args, tool_context):
            try:
                from d_is4skz.d_9zfim4.f_zhlwbkeo import plan_mode_write_tools_interceptor, validate_spawn_permission
                _var_var_53 = plan_mode_write_tools_interceptor(tool, args, tool_context)
                if _var_var_53 is not None:
                    return _var_var_53
                _var_var_54 = validate_spawn_permission(tool, args, tool_context)
                if _var_var_54 is not None:
                    return _var_var_54
            except Exception:
                logger.warning(f"Security check failed in subagent callback: {_var_var_4}")
            if agent_type == 'fast-context':
                try:
                    from d_is4skz.d_9zfim4.f_bygc099y import deduplicate_search_pattern
                    _var_var_56 = deduplicate_search_pattern(tool, args, tool_context)
                    if _var_var_56 is not None:
                        return _var_var_56
                except Exception:
                    logger.debug(f"Search dedup check failed: {_var_var_4}")
            else:
                pass
            try:
                from d_is4skz.d_9zfim4.f_pcpok5yw import record_start
                _var_var_58 = getattr(tool_context, 'function_call_id', None)
                if _var_var_58:
                    record_start(_var_var_58)
            except Exception:
                logger.debug(f"Error recording tool start time in subagent: {_var_var_4}")
            try:
                _var_var_59 = getattr(tool, 'name', 'Unknown')
                _var_var_60 = getattr(tool, 'user_facing_name', _var_var_59)
                if len(str(args)) > 200:
                    return str(args)[:200] + '...'
                else:
                    pass
                _var_var_61 = str(args)
                logger.info(f"🔧 [SubAgent-{agent.name}] Starting tool: {_var_var_60} ({_var_var_59})")
                logger.debug(f"🔧 [SubAgent-{agent.name}] Tool args: {_var_var_61}")
                _var_var_13 = _get_parent_tool_id()
                if _var_var_13:
                    if not hasattr(agent, '_event_logger'):
                        _var_var_62 = getattr(agent, '_task_manager_ref', None)
                        if _var_var_62:
                            if hasattr(_var_var_62, 'log_dir'):
                                _var_var_63 = getattr(agent, '_subagent_description', '')
                                if _var_var_63:
                                    _var_var_64 = sanitize_filename(_var_var_63)
                                    _var_var_65 = f"sub_agent_{sanitize_filename(agent_type)}_{_var_var_64}_{_var_var_13}"
                                else:
                                    _var_var_65 = f"sub_agent_{sanitize_filename(agent_type)}_{_var_var_13}"
                                _var_var_66 = None
                                if _var_var_62._orchestration_config:
                                    for _var_var_67 in _var_var_62._orchestration_config.subagents:
                                        if _var_var_67.type == agent_type:
                                            _var_var_66 = _var_var_67.model
                                        else:
                                            pass
                                from d_ifyrmg.f_burnf471 import AgentEventLogger
                                from d_is4skz.d_g85mdm.f_pav6c5mw import is_debug_mode
                                from d_ifyrmg.f_c6bkisxk import get_current_session_id
                                agent._event_logger = AgentEventLogger(session_id=get_current_session_id(), debug_mode=is_debug_mode())
                                agent._event_logger.start_processing(_var_var_65, subagent_type=agent_type, model=_var_var_66, parent_tool_id=_var_var_13)
                                agent._event_logger.log_user_query(f"SubAgent {agent_type} invoked with parent_tool_id: {_var_var_13}")
                                logger.debug(f"[OK] Created independent event_logger for SubAgent: {agent.name}")
                if hasattr(agent, '_event_logger'):
                    _var_var_71 = getattr(tool_context, 'function_call_id', None)
                    agent._event_logger.log_tool_call(_var_var_59, args, _var_var_13, _var_var_71)
            except Exception:
                logger.warning(f"Error in subagent before_tool_callback: {_var_var_4}")
                return
        _var_var_46 = before_tool_callback
        def after_tool_callback(tool, args, tool_context, tool_response):
            try:
                from d_is4skz.d_9zfim4.f_pcpok5yw import pop_duration_ms
                _var_var_58 = getattr(tool_context, 'function_call_id', None)
                if _var_var_58:
                    _var_var_73 = pop_duration_ms(_var_var_58)
                    if _var_var_73 is not None:
                        if isinstance(tool_response, dict):
                            tool_response['tool_execution_time'] = _var_var_73
            except Exception:
                logger.debug(f"Error injecting tool_execution_time in subagent: {_var_var_4}")
            try:
                _var_var_59 = getattr(tool, 'name', 'Unknown')
                _var_var_60 = getattr(tool, 'user_facing_name', _var_var_59)
                if isinstance(tool_response, dict):
                    _var_var_74 = tool_response.get('is_error', False)
                    _var_var_75 = tool_response.get('result', '')
                    if isinstance(_var_var_75, str):
                        if len(_var_var_75) > 300:
                            return _var_var_75[:300] + '...'
                        else:
                            pass
                        _var_var_76 = _var_var_75
                    else:
                        if len(str(_var_var_75)) > 300:
                            return str(_var_var_75)[:300] + '...'
                        else:
                            pass
                        _var_var_76 = str(_var_var_75)
                    if _var_var_74:
                        return '❌'
                    else:
                        pass
                    _var_var_77 = '✅'
                    if _var_var_74:
                        return 'Error'
                    else:
                        pass
                    _var_var_78 = 'Success'
                    logger.info(f"{_var_var_77} [SubAgent-{agent.name}] Completed tool: {_var_var_60} - {_var_var_78}")
                    if _var_var_74:
                        logger.warning(f"❌ [SubAgent-{agent.name}] Error details: {_var_var_76}")
                    else:
                        logger.debug(f"✅ [SubAgent-{agent.name}] Result: {_var_var_76}")
                    _var_var_13 = _get_parent_tool_id()
                    if _var_var_13:
                        if hasattr(agent, '_event_logger'):
                            _var_var_71 = getattr(tool_context, 'function_call_id', None)
                            agent._event_logger.log_tool_result(_var_var_59, tool_response, _var_var_74, _var_var_13, _var_var_71)
                else:
                    logger.info(f"✅ [SubAgent-{agent.name}] Completed tool: {_var_var_60}")
                    logger.debug(f"✅ [SubAgent-{agent.name}] Response: {str(tool_response)[:300]}")
                    _var_var_13 = _get_parent_tool_id()
                    if _var_var_13:
                        if hasattr(agent, '_event_logger'):
                            _var_var_71 = getattr(tool_context, 'function_call_id', None)
                            agent._event_logger.log_tool_result(_var_var_59, tool_response, False, _var_var_13, _var_var_71)
                return
            except Exception:
                logger.warning(f"Error in subagent after_tool_callback: {_var_var_4}")
                return
        _var_var_47 = after_tool_callback
        def after_agent_callback(callback_context):
            try:
                if hasattr(agent, '_event_logger'):
                    logger.debug(f"🏁 [SubAgent-{agent.name}] Completing logging")
                    agent._event_logger.finish_processing()
                    delattr(agent, '_event_logger')
                    logger.debug(f"✅ Cleaned up event_logger for SubAgent: {agent.name}")
            except Exception:
                logger.warning(f"Error in subagent after_agent_callback: {_var_var_4}")
        _var_var_48 = after_agent_callback
        def after_model_callback(callback_context, llm_response):
            try:
                if hasattr(agent, '_event_logger'):
                    if agent._event_logger:
                        agent._event_logger.log_event_details(llm_response)
                        agent._event_logger.track_conversation_flow(llm_response)
            except Exception:
                logger.warning(f"[SubAgent-{agent.name}] after_model_callback error: {_var_var_4}")
        _var_var_49 = after_model_callback
        agent.before_tool_callback = _var_var_46
        agent.after_tool_callback = _var_var_47
        agent.after_agent_callback = _var_var_48
        _var_var_50 = getattr(agent, 'after_model_callback', None)
        if _var_var_50 is not None:
            if isinstance(_var_var_50, list):
                if _var_var_49 not in _var_var_50:
                    agent.after_model_callback = _var_var_50 + [_var_var_49]
            agent.after_model_callback = [_var_var_50, _var_var_49]
        agent.after_model_callback = _var_var_49
        logger.debug(f"Set up tool callbacks and agent callback for subagent: {agent.name}")

    def get_agent_tool(self, agent_type, description):
        _var_var_79 = self._agent_tools.get(agent_type)
        if _var_var_79 is None:
            logger.warning(f"❌ Agent type {agent_type} not found. Available types: {list(self._agent_tools.keys())}")
        else:
            logger.info(f"✅ Found exact match for agent type {agent_type}")
            if description:
                if hasattr(_var_var_79, '_agent_tool'):
                    if hasattr(_var_var_79._agent_tool, 'agent'):
                        _var_var_79._agent_tool.agent._subagent_description = description
                        logger.debug(f"Set SubAgent description for logging: {description[:50]}...")
        return _var_var_79

    def get_all_tools(self):
        return list(self._agent_tools.values())

    def get_native_adk_tools(self):
        _var_var_80 = []
        for _var_var_45 in self._agent_tools.values():
            if hasattr(_var_var_45, '_agent_tool'):
                _var_var_80.append(_var_var_45._agent_tool)
        return _var_var_80

    def get_available_types(self):
        return list(self._agent_tools.keys())

    def has_agent_type(self, agent_type):
        return agent_type in self._agent_tools

    def close(self):
        try:
            self._agent_tools.clear()
            logger.debug('TaskToolManager closed successfully')
        except Exception:
            logger.warning(f"Error during TaskToolManager cleanup: {_var_var_4}")