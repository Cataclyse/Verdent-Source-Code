import asyncio
import logging
import time
import uuid
from typing import Any, Dict, Optional
from google.adk.agents import LlmAgent
from google.adk.tools import ToolContext
from google.adk.tools.agent_tool import AgentTool
from orchestration import AgentBuilder, load_config
from resources.resource import set_current_parent_tool_id, get_current_parent_tool_id
from d_66v23w.f_9a2o7maw import PERMISSION_ISOLATION_CONFIG, SAFE_STATE_KEYS, SENSITIVE_STATE_KEYS
from d_66v23w.f_8zu1qmdn import record_isolation_metrics
logger = logging.getLogger(__name__)

class EnhancedAgentTool:
    def __init__(self, agent_tool, enable_orchestration, session_state, shared_agents, orchestration_config):
        self._agent_tool = agent_tool
        self._logger = logging.getLogger(f"{__name__}.{self.__class__.__name__}")
        self._task_manager = None
        self._safe_state_keys = SAFE_STATE_KEYS
        self._sensitive_state_keys = SENSITIVE_STATE_KEYS
        self._isolation_config = PERMISSION_ISOLATION_CONFIG
        self.enable_orchestration = enable_orchestration
        self._orchestration_config = orchestration_config
        self._additional_agents = shared_agents or {}
        self._session_state = session_state
        if self.enable_orchestration:
            if orchestration_config is None:
                self._load_orchestration_config()
        else:
            if orchestration_config is not None:
                self._orchestration_config = orchestration_config

    def _load_orchestration_config(self):
        try:
            _var_var_0 = load_config()
            if _var_var_0:
                self._orchestration_config = _var_var_0
                self._logger.info(f"Loaded orchestration config with {len(_var_var_0.subagents)} subagent definitions")
                _var_var_1 = self._create_config_subagents(_var_var_0)
                self._additional_agents.update(_var_var_1)
                self._logger.info(f"Created {len(_var_var_1)} additional subagents from config")
            else:
                self._logger.warning('No orchestration config found, using default agent only')
        except Exception:
            self._logger.warning(f"Failed to load orchestration config: {_var_var_2}")

    def _create_config_subagents(self, config):
        try:
            _var_var_3 = AgentBuilder.create_all_agents(config, self._session_state)
            self._logger.debug(f"Successfully created {len(_var_var_3)} agents from config")
            return _var_var_3
        except Exception:
            self._logger.warning(f"Failed to create config subagents: {_var_var_2}")
            return {}

    def get_available_subagent_types(self):
        _var_var_4 = ['general']
        if self._additional_agents:
            _var_var_4.extend(list(self._additional_agents.keys()))
        if hasattr(self, '_orchestration_config'):
            if self._orchestration_config:
                if hasattr(self._orchestration_config, 'subagents'):
                    if self._orchestration_config.subagents:
                        for _var_var_5 in self._orchestration_config.subagents:
                            if hasattr(_var_var_5, 'type'):
                                _var_var_4.append(_var_var_5.type)
        return list(set(_var_var_4))

    def get_subagent_description(self, subagent_type):
        if self._orchestration_config:
            for _var_var_6 in self._orchestration_config.subagents:
                if _var_var_6.type == subagent_type:
                    return _var_var_6.description

    def get_agent_for_type(self, subagent_type):
        if self.enable_orchestration:
            if subagent_type in self._additional_agents:
                return self._additional_agents[subagent_type]
        if subagent_type == 'general':
            if hasattr(self._agent_tool, 'agent'):
                return self._agent_tool.agent

    async def run_async(self):
        _var_var_7 = get_current_parent_tool_id()
        _var_var_8 = getattr(tool_context, 'function_call_id', None) or getattr(tool_context, 'invocation_id', None)
        if _var_var_8:
            set_current_parent_tool_id(_var_var_8)
            self._logger.debug(f"📝 [EnhancedAgentTool] Set parent_tool_id to context: {_var_var_8} (old: {_var_var_7})")
        try:
            _var_var_9 = args.get('subagent_type', 'general')
            self._logger.info(f"EnhancedAgentTool: Starting execution for subagent: {_var_var_9}")
            _var_var_10 = self._capture_original_state(tool_context)
            self._logger.info(f"Original state keys: {list(_var_var_10.keys())}")
            if self.enable_orchestration:
                _var_var_11 = self.get_available_subagent_types()
                if _var_var_9 not in _var_var_11:
                    self._logger.warning(f"Subagent type {_var_var_9} not found in {_var_var_11}, TaskTool will fallback to 'general")
            self._configure_session_state(tool_context)
            self._set_subagent_type_to_session_state(_var_var_9)
            _var_var_12 = None
            self._logger.info(f"Enhanced agent tool execution completed for subagent: {_var_var_9}")
            if hasattr(self._agent_tool, 'agent'):
                if hasattr(self._agent_tool.agent, '_event_logger'):
                    try:
                        self._agent_tool.agent._event_logger.finish_processing()
                        self._logger.debug(f"✅ Finished event_logger for SubAgent: {_var_var_9}")
                        return await self._secure_state_sync(tool_context, _var_var_10, args)
                    except Exception:
                        _var_var_2 = await self._agent_tool.run_async(args=args, tool_context=tool_context)
                        self._logger.warning(f"⚠️ Failed to finish event_logger: {_var_var_2}")
            else:
                pass
            set_current_parent_tool_id(_var_var_7)
            self._logger.debug(f"🧹 [EnhancedAgentTool] Restored parent_tool_id to: {_var_var_7} (was: {_var_var_8})")
            return _var_var_12
        except asyncio.CancelledError:
            await self._secure_state_sync(tool_context, _var_var_10, args)
            raise
            except Exception:
                _var_var_2 = await self._secure_state_sync(tool_context, _var_var_10, args)
                self._logger.error(f"Enhanced AgentTool execution failed: {_var_var_2}", exc_info=True)
                raise
                try:
                    pass
                set_current_parent_tool_id(_var_var_7)
                self._logger.debug(f"🧹 [EnhancedAgentTool] Restored parent_tool_id to: {_var_var_7} (was: {_var_var_8})")

    def _capture_original_state(self, tool_context):
        try:
            if hasattr(tool_context.state, 'to_dict'):
                return tool_context.state.to_dict().copy()
            if isinstance(tool_context.state, dict):
                return tool_context.state.copy()
            self._logger.warning(f"⚠️ Unknown tool_context.state type: {type(tool_context.state)}")
            return {}
        except Exception:
            self._logger.warning(f"⚠️ Failed to capture original state: {_var_var_2}")
            return {}

    async def _secure_state_sync(self, tool_context, original_state, args):
        _var_var_13 = time.time()
        _var_var_14 = False
        _var_var_15 = self._generate_agent_id(args)
        try:
            if hasattr(tool_context.state, 'to_dict'):
                _var_var_16 = tool_context.state.to_dict()
            else:
                if isinstance(tool_context.state, dict):
                    _var_var_16 = tool_context.state.copy()
                else:
                    self._logger.warning(f"⚠️ Unknown tool_context.state type during sync: {type(tool_context.state)}")
                    _var_var_16 = {}
            _var_var_17 = self._detect_state_changes(original_state, _var_var_16)
            if not _var_var_17:
                self._logger.debug('No state changes detected')
                _var_var_18 = (time.time() - _var_var_13) * 1000
                if 'state_changes' in locals():
                    for _var_var_19 in _var_var_17.keys():
                        for _var_var_20 in _var_var_17.keys():
                            for _var_var_21 in _var_var_17.keys():
                                record_isolation_metrics(agent_id=_var_var_15, sensitive_keys=_var_var_19, safe_keys=_var_var_20, unknown_keys=_var_var_21, processing_time_ms=_var_var_18, rollback_occurred=_var_var_14)
                        else:
                            pass
                        _var_var_22 = self._filter_sensitive_state(_var_var_17, _var_var_15)
                        self._apply_safe_state_changes(tool_context, original_state, _var_var_22)
                        self._log_permission_isolation(_var_var_15, _var_var_17, _var_var_22)
                        try:
                            pass
                        except Exception:
                            _var_var_2 = None
                            self._logger.error(f"Secure state sync failed: {_var_var_2}", exc_info=True)
                            _var_var_14 = False
                        return list
                        _var_var_18 = (time.time() - _var_var_13) * 1000
                        if 'state_changes' in locals():
                            for _var_var_19 in _var_var_17.keys():
                                for _var_var_20 in _var_var_17.keys():
                                    for _var_var_21 in _var_var_17.keys():
                                        record_isolation_metrics(agent_id=_var_var_15, sensitive_keys=_var_var_19, safe_keys=_var_var_20, unknown_keys=_var_var_21, processing_time_ms=_var_var_18, rollback_occurred=_var_var_14)
                                    return list
        _var_var_18 = (time.time() - _var_var_13) * 1000
        if 'state_changes' in locals():
            for _var_var_19 in _var_var_17.keys():
                for _var_var_20 in _var_var_17.keys():
                    for _var_var_21 in _var_var_17.keys():
                        record_isolation_metrics(agent_id=_var_var_15, sensitive_keys=_var_var_19, safe_keys=_var_var_20, unknown_keys=_var_var_21, processing_time_ms=_var_var_18, rollback_occurred=_var_var_14)
                    return

    def _detect_state_changes(self, original, current):
        _var_var_24 = {}
        for _var_var_25, _var_var_26 in current.items():
            if _var_var_25 not in original or original[_var_var_25] != _var_var_26:
                _var_var_24[_var_var_25] = _var_var_26
        return _var_var_24

    def _filter_sensitive_state(self, state_changes, agent_id):
        _var_var_22 = {}
        for _var_var_25, _var_var_26 in state_changes.items():
            if _var_var_25 in self._safe_state_keys:
                _var_var_22[_var_var_25] = _var_var_26
            if _var_var_25 in self._sensitive_state_keys:
                self._handle_sensitive_state(_var_var_25, _var_var_26, agent_id)
            if self._isolation_config.get('allow_unknown_states', False):
                _var_var_22[_var_var_25] = _var_var_26
                self._logger.debug(f"Unknown state {_var_var_25} allowed for agent {agent_id}")
            self._logger.warning(f"Unknown state {_var_var_25} isolated for agent {agent_id}")
        return _var_var_22

    def _handle_sensitive_state(self, key, value, agent_id):
        if self._isolation_config.get('log_isolation_events', True):
            self._logger.info(f"Isolating sensitive state {key} from agent {agent_id}")

    def _generate_agent_id(self, args):
        _var_var_9 = args.get('subagent_type', 'general')
        return f"{_var_var_9}_{uuid.uuid4().hex[:8]}"

    def _apply_safe_state_changes(self, tool_context, original_state, safe_changes):
        if safe_changes:
            tool_context.state.update(safe_changes)
            self._logger.debug(f"Added {len(safe_changes)} safe state changes: {list(safe_changes.keys())}")
        else:
            self._logger.debug('No safe state changes to apply')

    def _rollback_to_original_state(self, tool_context, original_state):
        self._logger.debug('State rollback disabled - maintaining ADK state lifecycle compatibility')

    def _log_permission_isolation(self, agent_id, all_changes, safe_changes):
        _var_var_27 = set(all_changes.keys()) - set(safe_changes.keys())
        if _var_var_27:
            self._logger.info(f"Agent {agent_id} - Isolated sensitive states: {_var_var_27}")
        if safe_changes:
            self._logger.debug(f"Agent {agent_id} - Propagated safe states: {list(safe_changes.keys())}")
        _var_var_28 = len(all_changes)
        _var_var_29 = len(safe_changes)
        _var_var_30 = len(_var_var_27)
        if _var_var_28 > 0:
            self._logger.info(f"Agent {agent_id} - Permission isolation: {_var_var_29}/{_var_var_28} states propagated, {_var_var_30} isolated")

    def _configure_session_state(self, tool_context):
        try:
            _var_var_31 = None
            try:
                if hasattr(tool_context.state, 'get'):
                    _var_var_31 = tool_context.state.get('conversation_id')
                else:
                    if isinstance(tool_context.state, dict):
                        _var_var_31 = tool_context.state.get('conversation_id')
            except Exception:
                pass
        _var_var_32 = _var_var_31 or str(uuid.uuid4())
        _var_var_33 = tool_context.function_call_id or str(uuid.uuid4())
        _var_var_34 = self._get_agent_from_tool()
        if _var_var_34:
            if hasattr(_var_var_34, 'model'):
                if hasattr(_var_var_34.model, 'session_state'):
                    if _var_var_34.model.session_state is None:
                        _var_var_34.model.session_state = {}
                        self._logger.debug('Initialized empty session_state for agent')
                    _var_var_34.model.session_state.update({'conversation_id': _var_var_32, 'session_id': _var_var_33})
                    self._logger.debug(f"Configured session state - session_id: {_var_var_33}")
        else:
            self._logger.debug('Agent or session_state not available, skipping session config')
        except Exception:
            self._logger.warning(f"Session state configuration failed: {_var_var_2}")

    def _set_subagent_type_to_session_state(self, subagent_type):
        try:
            _var_var_34 = None
            if hasattr(self._agent_tool, 'agents'):
                if isinstance(self._agent_tool.agents, dict):
                    _var_var_34 = self._agent_tool.agents.get(subagent_type)
            if _var_var_34 is None:
                _var_var_34 = self._get_agent_from_tool()
            if _var_var_34:
                if hasattr(_var_var_34, 'model'):
                    if hasattr(_var_var_34.model, 'session_state'):
                        if _var_var_34.model.session_state is None:
                            _var_var_34.model.session_state = {}
                        _var_var_34.model.session_state['subagent_type'] = subagent_type or 'general'
        except Exception:
            self._logger.debug(f"set subagent_type to session_state failed: {_var_var_2}")

    def _get_agent_from_tool(self):
        try:
            if hasattr(self._agent_tool, 'agent'):
                return self._agent_tool.agent
        except Exception:
            self._logger.debug(f"Failed to get agent from tool: {_var_var_2}")
            return

    def set_task_manager(self, task_manager):
        self._task_manager = task_manager
        self._logger.debug('TaskManager引用已配置')

    def set_output_handler(self, output_handler):
        try:
            if hasattr(self, '_task_manager'):
                if self._task_manager is not None:
                    setattr(self._task_manager, 'output_handler', output_handler)
                    self._logger.info('OutputHandler configured on TaskManager for subagent events')
            else:
                self._logger.debug('TaskManager not available on EnhancedAgentTool; skip setting OutputHandler')
        except Exception:
            self._logger.warning(f"Failed to set OutputHandler on TaskManager: {_var_var_2}")

    def __getattr__(self, name):
        return getattr(self._agent_tool, name)


def create_enhanced_agent_tool(agent, enable_orchestration, session_state):
    from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_configured_settings
    from d_66v23w.f_oirqdvyb import create_task_tool_with_fallback
    _var_var_37 = {'general': agent}
    if enable_orchestration:
        try:
            _var_var_0 = load_config()
            if _var_var_0:
                _var_var_1 = AgentBuilder.create_all_agents(_var_var_0, session_state)
                _var_var_37.update(_var_var_1)
        except Exception:
            logger.warning(f"Failed to load orchestration agents: {_var_var_2}")
    else:
        pass
    _var_var_38 = get_configured_settings()
    if _var_var_38.use_task_tool_v2:
        return 'V2'
    _var_var_39 = 'V1'
    logger.info(f"Creating TaskTool {_var_var_39} with {len(_var_var_37)} agents: {list(_var_var_37.keys())}")
    _var_var_40 = create_task_tool_with_fallback(agents=_var_var_37, tool_strategy_func=None, prefer_v2=_var_var_38.use_task_tool_v2)
    logger.info(f"Created TaskTool {_var_var_39} successfully")
    _var_var_41 = EnhancedAgentTool(agent_tool=_var_var_40, enable_orchestration=enable_orchestration, session_state=session_state)
    logger.info(f"Created enhanced AgentTool with {len(_var_var_37)} agents (TaskTool {_var_var_39})")
    return _var_var_41


def create_enhanced_agent_tool_from_config(session_state):
    try:
        from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_configured_settings
        from d_66v23w.f_oirqdvyb import create_task_tool_with_orchestration
        _var_var_38 = get_configured_settings()
        if _var_var_38.use_task_tool_v2:
            return 'V2'
        else:
            pass
        _var_var_39 = 'V1'
        logger.info(f"Creating TaskTool {_var_var_39} with orchestration (ideal architecture)")
        _var_var_40 = create_task_tool_with_orchestration(session_state=session_state, tool_strategy_func=None, prefer_v2=_var_var_38.use_task_tool_v2)
        logger.info(f"TaskTool {_var_var_39} with orchestration created successfully")
        _var_var_41 = EnhancedAgentTool(agent_tool=_var_var_40, enable_orchestration=True, session_state=session_state)
        if hasattr(_var_var_40, 'agents'):
            return len(_var_var_40.agents)
        else:
            pass
        _var_var_43 = 1
        logger.info(f"Created enhanced AgentTool with {_var_var_43} agents (TaskTool {_var_var_39}, ideal architecture)")
        return _var_var_41
    except Exception:
        logger.warning(f"Failed to create enhanced AgentTool from config: {_var_var_2}")
        return


def create_orchestration_agent_tool(session_state):
    _var_var_41 = create_enhanced_agent_tool_from_config(session_state)
    if _var_var_41:
        return _var_var_41
    from google.adk.agents import LlmAgent
    from pydantic import BaseModel
    def DefaultInput():
        __module__ = __name__
        __qualname__ = 'create_orchestration_agent_tool.<locals>.DefaultInput'
        __annotations__['description'] = str
        __annotations__['instructions'] = str
        subagent_type = 'general'
        __annotations__['subagent_type'] = str
    _var_var_47 = LlmAgent(name='DefaultAgent', description='Default agent for enhanced tool', instruction='You are a helpful assistant', input_schema=_var_var_46)
    return create_enhanced_agent_tool(agent=_var_var_47, enable_orchestration=False, session_state=session_state)