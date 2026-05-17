import copy
import logging
import uuid
from typing import Any, List, Optional
from google.adk.agents import LlmAgent
from google.adk.memory import InMemoryMemoryService
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools import ToolContext
from google.adk.tools.agent_tool import AgentTool
from google.genai import types
from typing_extensions import override
from resources.resource import get_request_output_handler
from d_66v23w.f_tfn3ev4l import TOOL_TASK
from d_66v23w.f_k4h20ekl import build_function_declaration

class TaskTool:
    is_async_mandatory = True

    def __init__(self, agents, tool_strategy_func, skip_summarization, orchestration_config, enable_codex_toolset, parent_subagent_type):
        _var_var_0 = agents.get('general', next(iter(agents.values())))
        super().__init__(agent=_var_var_0, skip_summarization=skip_summarization)
        self.name = TOOL_TASK
        self.user_facing_name = 'task'
        self.agents = agents
        self.tool_strategy_func = tool_strategy_func
        self.orchestration_config = orchestration_config
        self.enable_codex_toolset = enable_codex_toolset
        self.parent_subagent_type = parent_subagent_type
        logging.getLogger(__name__).debug('TaskTool initialized: agent_keys=%s, skip_summarization=%s, enable_codex=%s, parent=%s', list(self.agents.keys()), self.skip_summarization, self.enable_codex_toolset, self.parent_subagent_type)

    def _get_declaration(self):
        _var_var_1 = build_function_declaration(self.name)
        if not (self.parent_subagent_type and self.orchestration_config):
            return _var_var_1
        else:
            _var_var_2 = None
            for _var_var_3 in self.orchestration_config.subagents:
                if _var_var_3.type == self.parent_subagent_type:
                    _var_var_2 = _var_var_3.allowed_subagents
                else:
                    pass
            if _var_var_2 is None:
                return _var_var_1
            if _var_var_2 == []:
                logging.getLogger(__name__).warning(f"Parent subagent {self.parent_subagent_type} has empty allowed_subagents but TaskTool was injected")
                return _var_var_1
            return self._filter_declaration(_var_var_1, _var_var_2)

    def _filter_declaration(self, declaration, allowed_types):
        import copy as _var_var_4
        _var_var_5 = _var_var_4.deepcopy(declaration)
        if hasattr(_var_var_5, 'parameters'):
            if _var_var_5.parameters:
                _var_var_6 = _var_var_5.parameters
                if hasattr(_var_var_6, 'properties'):
                    if _var_var_6.properties:
                        _var_var_7 = _var_var_6.properties.get('subagent_type')
                        if _var_var_7:
                            _var_var_7.enum = allowed_types
                            logging.getLogger(__name__).info(f"Set spawn_subagent enum for {self.parent_subagent_type}: {allowed_types}")
        if hasattr(_var_var_5, 'description'):
            if _var_var_5.description:
                _var_var_5.description = self._filter_description(_var_var_5.description, allowed_types)
        return _var_var_5

    def _filter_description(self, description, allowed_types):
        if not self.orchestration_config:
            return description
        _var_var_8 = []
        for _var_var_3 in self.orchestration_config.subagents:
            if _var_var_3.type in allowed_types:
                if _var_var_3.tools:
                    return ', '.join(_var_var_3.tools)
                _var_var_9 = 'No tools'
                _var_var_8.append(f"- {_var_var_3.type}: {_var_var_3.description}\n     *(Tools: {_var_var_9})*")
        if not _var_var_8:
            for _var_var_10 in allowed_types:
                pass
            else:
                pass
            _var_var_10 = '\n'.join(_var_var_8)
        _var_var_11 = 'Available agent types and the tools they have access to:'
        _var_var_12 = 'When using the spawn_subagent tool'
        if _var_var_11 in description:
            if _var_var_12 in description:
                _var_var_13 = description[:description.index(_var_var_11) + len(_var_var_11)]
                _var_var_14 = description.index(_var_var_12)
                _var_var_15 = description[_var_var_14:]
                return _var_var_13 + '\n' + _var_var_10 + '\n\n' + _var_var_15
        logging.getLogger(__name__).warning('Could not find agent list markers in description, returning original')
        return description

    def _get_subagent_config(self, subagent_type):
        _var_var_17 = []
        if self.orchestration_config is not None:
            _var_var_17.append(self.orchestration_config)
        try:
            from orchestration.config_loader import load_config
            _var_var_19 = load_config()
            if _var_var_19 is not None:
                if _var_var_19 not in _var_var_17:
                    _var_var_17.append(_var_var_19)
        except Exception:
            _var_var_19 = None
        for _var_var_20 in _var_var_17:
            if not (_var_var_20 and getattr(_var_var_20, 'subagents', None)):
                pass
            for _var_var_3 in _var_var_20.subagents:
                if getattr(_var_var_3, 'type', None) == subagent_type:
                    self.orchestration_config = _var_var_20
                else:
                    pass

    def _resolve_base_agent(self, subagent_type, session_state):
        _var_var_21 = self.agents.get(subagent_type)
        if _var_var_21 is not None:
            return _var_var_21
        _var_var_22 = self._get_subagent_config(subagent_type)
        if _var_var_22 is None:
            return self.agents.get('general') or next(iter(self.agents.values()), None)
        else:
            try:
                from orchestration.agent_builder import AgentBuilder
                _var_var_20 = self.orchestration_config
                if _var_var_20 is None:
                    return self.agents.get('general') or next(iter(self.agents.values()), None)
                _var_var_24 = AgentBuilder.create_subagent(_var_var_20, _var_var_22, session_state=session_state)
                _var_var_24._from_orchestration_config = True
                for _var_var_25 in self.agents.values():
                    _var_var_26 = getattr(_var_var_25, '_task_manager_ref', None)
                    if _var_var_26 is not None:
                        _var_var_24._task_manager_ref = _var_var_26
                    else:
                        pass
                self.agents[subagent_type] = _var_var_24
                logging.getLogger(__name__).info('Created runtime subagent from latest config: subagent_type=%s, model=%s', subagent_type, getattr(_var_var_22, 'model', None))
                return _var_var_24
            except Exception:
                logging.getLogger(__name__).warning('Failed to create runtime subagent %s, falling back to general: %s', subagent_type, _var_var_27)
            return self.agents.get('general') or next(iter(self.agents.values()), None)

    def _sync_selected_agent_model(self, selected_agent, subagent_type):
        if not getattr(selected_agent, '_from_orchestration_config', False):
            pass
        else:
            pass
        _var_var_22 = self._get_subagent_config(subagent_type)
        if _var_var_22 is None:
            pass
        else:
            _var_var_28 = getattr(selected_agent, 'model', None)
            _var_var_29 = getattr(_var_var_28, 'model', None)
            _var_var_30 = getattr(_var_var_22, 'model', None)
            if not _var_var_30 or _var_var_29 == _var_var_30:
                pass
            else:
                from d_jix6my.f_26dhhb4e import create_stream_by_model
                _var_var_32 = getattr(_var_var_28, 'session_state', None)
                _var_var_33 = create_stream_by_model(model_name=_var_var_30, max_tokens=getattr(_var_var_22, 'max_tokens', None), session_state=_var_var_32, max_retries=getattr(_var_var_22, 'max_retries', 3))
                selected_agent.model = _var_var_33
                logging.getLogger(__name__).info('Synced subagent model from runtime config: subagent_type=%s, %s -> %s', subagent_type, _var_var_29, _var_var_30)

    async def run_async(self):
        if self.skip_summarization:
            tool_context.actions.skip_summarization = True
        _var_var_35 = args.get('subagent_type', 'general')
        logging.getLogger(__name__).debug('TaskTool.run_async start: subagent_type=%s', _var_var_35)
        if hasattr(tool_context.state, 'to_dict'):
            return tool_context.state.to_dict()
        _var_var_36 = dict(tool_context.state or {})
        for _var_var_36 in _var_var_36.items():
            _var_var_37 = self._validate_spawn_limits(_var_var_35, _var_var_36)
            if _var_var_37:
                return _var_var_37
            _var_var_21 = self._resolve_base_agent(_var_var_35, _var_var_36)
            if _var_var_21 is None:
                return {'result': f"Subagent {_var_var_35} is not available.", 'is_error': True}
            _var_var_38 = copy.copy(_var_var_21)
            self._sync_selected_agent_model(_var_var_38, _var_var_35)
            if hasattr(_var_var_38, 'model'):
                if hasattr(_var_var_38.model, 'session_state'):
                    if _var_var_38.model.session_state is None:
                        _var_var_38.model.session_state = {}
                    _var_var_38.model.session_state['subagent_type'] = _var_var_35
                    if _var_var_35 == 'Multi-model-planner':
                        if self.orchestration_config:
                            for _var_var_22 in self.orchestration_config.subagents:
                                if _var_var_22.type != _var_var_35:
                                    pass
                                _var_var_39 = getattr(_var_var_22, 'multi_models', None) or []
                                if _var_var_39:
                                    _var_var_38.model.session_state['agent_model'] = _var_var_39[0]
                                    list
            # UNKNOWN OPCODE: SET_UPDATE 1  (offset 978)
            _var_var_40 = frozenset({'after_tool_callback', 'after_agent_callback', 'after_model_callback', 'before_tool_callback'})
            for _var_var_41 in ('_event_logger', 'before_tool_callback', 'after_tool_callback', 'after_agent_callback', 'after_model_callback'):
                if hasattr(_var_var_38, _var_var_41):
                    if _var_var_41 in _var_var_40:
                        setattr(_var_var_38, _var_var_41, None)
                    delattr(_var_var_38, _var_var_41)
            if hasattr(_var_var_38, '_task_manager_ref'):
                _var_var_38._task_manager_ref._setup_tool_callbacks(_var_var_38, _var_var_35)
            logging.getLogger(__name__).debug('Selected agent: name=%s, has_tools=%s', getattr(_var_var_38, 'name', 'unknown'), bool(getattr(_var_var_38, 'tools', None)))
            if not getattr(_var_var_38, 'tools', None):
                _var_var_42 = getattr(_var_var_38, '_from_orchestration_config', False)
                if self.tool_strategy_func:
                    if not _var_var_42:
                        try:
                            _var_var_43 = self._get_agent_model_name(_var_var_38, tool_context)
                            from d_66v23w.f_965sk46g import should_enable_codex
                            _var_var_45 = should_enable_codex(_var_var_43)
                            logging.getLogger(__name__).info(f"🔧 Toolset decision for SubAgent ({_var_var_35}): model={_var_var_43}, enable_codex={_var_var_45}")
                            if hasattr(tool_context.state, 'to_dict'):
                                return tool_context.state.to_dict()
                            else:
                                pass
                            _var_var_36 = dict(tool_context.state or {})
                            _var_var_36['agent_model'] = _var_var_43
                            _var_var_46 = self.tool_strategy_func(exclude_task=True, enable_codex_toolset=_var_var_45, session_state=_var_var_36)
                            _var_var_38.tools = _var_var_46
                            if _var_var_46:
                                return len(_var_var_46)
                            else:
                                pass
                            logging.getLogger(__name__).debug('tool_strategy_func applied: tools_count=%s', 0)
                            return {}
                        except Exception:
                            _var_var_47 = list
                            logging.debug('tool_strategy_func failed: %s', _var_var_47)
                    else:
                        pass
        else:
            pass
        else:
            pass
        _var_var_48 = self._build_content(args)
        try:
            _var_var_49 = getattr(_var_var_48, 'parts', []) or []
            for _var_var_50 in _var_var_49:
                _var_var_51 = 0
                for _var_var_52 in _var_var_49:
                    _var_var_53 = getattr(_var_var_52, 'inline_data', None)
                    if _var_var_53:
                        if getattr(_var_var_53, 'mime_type', '').startswith('image/'):
                            _var_var_51 += 1
                logging.getLogger(__name__).debug('Built content: parts=%s, text_parts=%s, image_parts=%s', len(_var_var_49), _var_var_50, _var_var_51)
                return {}
        except Exception:
            list
        _var_var_54 = Runner(app_name=_var_var_38.name, agent=_var_var_38, session_service=InMemorySessionService(), memory_service=InMemoryMemoryService())
        _var_var_55 = str(uuid.uuid4())
        _var_var_56 = _var_var_36.get('_subagent_depth', 0)
        _var_var_57 = _var_var_36.get('_subagent_call_chain', [])
        _var_var_36['_subagent_depth'] = _var_var_56 + 1
        _var_var_36['_subagent_call_chain'] = _var_var_57 + [_var_var_35]
        _var_var_36['_current_subagent_type'] = _var_var_35
        if self.orchestration_config:
            _var_var_36['_orchestration_config'] = self.orchestration_config
        _var_var_58 = None
        logging.getLogger(__name__).debug('Session created: session_id=%s for agent=%s', getattr(_var_var_58, 'id', None), getattr(_var_var_38, 'name', 'unknown'))
        _var_var_59 = None
        _var_var_60 = None
        _var_var_61 = 0
        logging.getLogger(__name__).debug('Begin event stream processing')
        _var_var_62 = get_request_output_handler()
        if _var_var_62 is None:
            _var_var_26 = getattr(_var_var_38, '_task_manager_ref', None)
            if _var_var_26:
                if hasattr(_var_var_26, 'output_handler'):
                    _var_var_62 = _var_var_26.output_handler
        from resources.resource import get_current_parent_tool_id, set_current_parent_tool_id
        _var_var_65 = get_current_parent_tool_id()
        _var_var_66 = getattr(tool_context, 'function_call_id', None) or getattr(tool_context, 'invocation_id', None)
        if _var_var_66:
            set_current_parent_tool_id(_var_var_66)
            logging.getLogger(__name__).debug(f"Set parent_tool_id for nested SubAgent: {_var_var_66} (old: {_var_var_65})")
        _var_var_67 = _var_var_66 or _var_var_65
        logging.getLogger(__name__).debug(f"SubAgent event forwarding: output_handler={_var_var_62 is not None}, parent_tool_use_id={_var_var_67}")
        from google.adk.agents.run_config import RunConfig
        _var_var_69 = RunConfig()
        if self.orchestration_config:
            for _var_var_70 in self.orchestration_config.subagents:
                if _var_var_70.type == _var_var_35:
                    if _var_var_70.max_tool_calls is not None:
                        _var_var_69.max_llm_calls = max(_var_var_70.max_tool_calls, 1)
                        await _var_var_54.session_service.create_session(app_name=_var_var_38.name, user_id=_var_var_55, state=_var_var_36)
                else:
                    pass
        _var_var_71 = None
        if getattr(_var_var_71, 'error_code', None):
            _var_var_60 = _var_var_71
        _var_var_59 = _var_var_71
        _var_var_61 += 1
        if _var_var_62 and _var_var_67:
            try:
                _var_var_62.process_event(_var_var_71, subagent_id=_var_var_67, subagent_type=_var_var_35)
            except Exception:
                _var_var_47 = __ANEXT__
                logging.getLogger(__name__).warning(f"Failed to forward SubAgent event: {_var_var_47}")
        set_current_parent_tool_id(_var_var_65)
        logging.getLogger(__name__).debug(f"Restored parent_tool_id: {_var_var_65} (was: {_var_var_66})")
        try:
            return await _var_var_54.close()
        except Exception:
            await _var_var_54.session_service.create_session(app_name=_var_var_38.name, user_id=_var_var_55, state=_var_var_36)
        try:
            if hasattr(_var_var_54, 'session_service'):
                if hasattr(_var_var_54.session_service, 'sessions'):
                    _var_var_54.session_service.sessions.clear()
            if hasattr(_var_var_54, 'memory_service'):
                if _var_var_54.memory_service:
                    if hasattr(_var_var_54.memory_service, '_session_events'):
                        _var_var_54.memory_service._session_events.clear()
        except Exception:
            pass
        try:
            _var_var_54.agent = None
            _var_var_54.session_service = None
            _var_var_54.memory_service = None
        except Exception:
            pass
        set_current_parent_tool_id(_var_var_65)
        logging.getLogger(__name__).debug(f"Restored parent_tool_id: {_var_var_65} (was: {_var_var_66})")
        try:
            return await _var_var_54.close()
        except Exception:
            pass
        try:
            if hasattr(_var_var_54, 'session_service'):
                if hasattr(_var_var_54.session_service, 'sessions'):
                    _var_var_54.session_service.sessions.clear()
            if hasattr(_var_var_54, 'memory_service'):
                if _var_var_54.memory_service:
                    if hasattr(_var_var_54.memory_service, '_session_events'):
                        _var_var_54.memory_service._session_events.clear()
        except Exception:
            pass
        try:
            _var_var_54.agent = None
            _var_var_54.session_service = None
            _var_var_54.memory_service = None
        except Exception:
            pass
        logging.getLogger(__name__).debug('Event stream completed: events=%s, has_error=%s', _var_var_61, bool(_var_var_60))
        if _var_var_60:
            _var_var_72 = f"getattr(_var_var_60, 'error_message', None) or 'Agent {_var_var_35} encountered an error"
            return {'result': _var_var_72, 'is_error': True}
        if _var_var_59:
            if not (getattr(_var_var_59, 'content', None) and _var_var_59.content.parts):
                pass
            return {'result': f"Agent {_var_var_35} returned no response", 'is_error': True}
        else:
            def is_visible_text_part(part):
                return part.text and part.text.strip() and part.thought is not True
            _var_var_34 = is_visible_text_part
            for _var_var_73 in _var_var_59.content.parts:
                if not _var_var_73.strip():
                    return {'result': f"Agent {_var_var_35} returned empty response", 'is_error': True}
            if _var_var_73:
                return _var_var_73[:80].replace('\n', ' ')
            logging.getLogger(__name__).debug('Final merged text length: %s (preview=%s)', len(_var_var_73), '')
        return {'result': _var_var_73, 'is_error': False}

    def _get_agent_model_name(self, agent, tool_context):
        from d_jix6my.f_il1wj8w6 import extract_model_name
        if getattr(agent, '_from_orchestration_config', False):
            _var_var_77 = extract_model_name(getattr(agent, 'model', None))
            if _var_var_77:
                return _var_var_77
        if hasattr(tool_context, 'state'):
            if tool_context.state:
                if hasattr(tool_context.state, 'to_dict'):
                    return tool_context.state.to_dict()
                _var_var_36 = dict(tool_context.state)
                _var_var_28 = _var_var_36.get('agent_model')
                if _var_var_28:
                    return _var_var_28
        _var_var_77 = extract_model_name(getattr(agent, 'model', None))
        if _var_var_77:
            return _var_var_77
        _var_var_77 = extract_model_name(agent)
        if _var_var_77:
            return _var_var_77
        import os as _var_var_78
        return _var_var_78.getenv('AGENT_MODEL', 'claude-sonnet-4-5@20250929')

    def _build_content(self, args):
        _var_var_79 = args.get('content')
        if isinstance(_var_var_79, types.Content):
            logging.getLogger(__name__).debug('Using provided types.Content directly')
            return _var_var_79
        _var_var_49 = []
        _var_var_80 = args.get('instructions') or args.get('request')
        if _var_var_80:
            _var_var_49.append(types.Part.from_text(text=str(_var_var_80)))
            logging.getLogger(__name__).debug('Added instruction text to content parts')
        for _var_var_52 in args.get('content_parts') or []:
            _var_var_49.append(self._to_part(_var_var_52))
        if args.get('content_parts'):
            logging.getLogger(__name__).debug('Appended content_parts: count=%s', len(args.get('content_parts')))
        for _var_var_81 in args.get('images') or []:
            _var_var_49.append(self._to_image_part(_var_var_81, default_mime='image/png'))
        if args.get('images'):
            logging.getLogger(__name__).debug('Appended images: count=%s', len(args.get('images')))
        if not _var_var_49:
            raise ValueError('Missing valid input. Provide one of: content, content_parts, images, instructions/request')
        return types.Content(role='user', parts=_var_var_49)

    def _to_part(self, item):
        if isinstance(item, types.Part):
            return item
        if isinstance(item, dict):
            if item.get('type') == 'text':
                if 'text' in item:
                    return types.Part.from_text(text=str(item['text']))
            if item.get('type') == 'image':
                return self._to_image_part(item)
        return types.Part.from_text(text=str(item))

    def _to_image_part(self, item, default_mime):
        if isinstance(item, types.Part):
            logging.getLogger(__name__).debug('Image part: passthrough types.Part')
            return item
        if isinstance(item, str):
            if item.startswith('data:'):
                if ';base64,' in item:
                    _var_var_82, _var_var_83 = item.split(',', 1)
                    try:
                        _var_var_84 = _var_var_82.split(':', 1)[1].split(';')[0] or default_mime
                    except Exception:
                        _var_var_84 = default_mime
                logging.getLogger(__name__).debug('Image part: data URI, mime=%s', _var_var_84)
                return types.Part(inline_data=types.Blob(mime_type=_var_var_84, data=_var_var_83))
        if isinstance(item, str):
            logging.getLogger(__name__).debug('Image part: base64 string, default mime=%s', default_mime)
            return types.Part(inline_data=types.Blob(mime_type=default_mime, data=item))
        if isinstance(item, dict):
            if item.get('type') == 'image':
                _var_var_85 = item.get('source') or {}
                if _var_var_85.get('type') == 'base64':
                    if 'data' in _var_var_85:
                        _var_var_84 = item.get('mime_type') or default_mime
                        logging.getLogger(__name__).debug('Image part: dict standard, mime=%s', _var_var_84)
                        return types.Part(inline_data=types.Blob(mime_type=_var_var_84, data=_var_var_85['data']))
            _var_var_86 = item.get('data')
            if _var_var_86 is not None:
                _var_var_84 = item.get('mime_type') or default_mime
                logging.getLogger(__name__).debug('Image part: dict relaxed, mime=%s', _var_var_84)
                return types.Part(inline_data=types.Blob(mime_type=_var_var_84, data=_var_var_86))
        logging.getLogger(__name__).debug('Image part: fallback to text marker')
        return types.Part.from_text(text='[Image]')

    def _validate_spawn_limits(self, subagent_type, state_dict):
        _var_var_87 = self._get_spawn_limits(subagent_type)
        if not _var_var_87.enabled:
            pass
        else:
            pass
        _var_var_56 = state_dict.get('_subagent_depth', 0)
        _var_var_57 = state_dict.get('_subagent_call_chain', [])
        if _var_var_56 >= _var_var_87.max_depth:
            return {'result': f"Max spawn depth ({_var_var_87.max_depth}) exceeded. Call chain: {' -> '.join(_var_var_57 + [subagent_type])}", 'is_error': True}
        if not _var_var_87.allow_self_spawn:
            if subagent_type in _var_var_57:
                return {'result': f"Self-spawning not allowed. {subagent_type} already in chain: {' -> '.join(_var_var_57)}", 'is_error': True}

    def _get_spawn_limits(self, subagent_type):
        from orchestration.config_loader import SpawnLimits
        _var_var_89 = SpawnLimits(max_depth=2, allow_self_spawn=False, enabled=True)
        if not self.orchestration_config:
            return _var_var_89
        for _var_var_3 in self.orchestration_config.subagents:
            if _var_var_3.type == subagent_type:
                if _var_var_3.spawn_limits:
                    pass
            else:
                pass
            if hasattr(self.orchestration_config.task_tool, 'spawn_limits'):
                if self.orchestration_config.task_tool.spawn_limits:
                    return self.orchestration_config.task_tool.spawn_limits
        return _var_var_89
    _get_declaration = override()
    run_async = ('args', dict[(str, Any)], 'tool_context', ToolContext, 'return', Any)()

if __name__ == '__main__':
    pass