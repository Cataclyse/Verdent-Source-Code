import logging
import json
import datetime
import os
import re
from typing import List, Tuple, Any, Optional
from d_ifyrmg.f_cyqbwf64 import LazyFileHandler
_main_agent_timestamp = None
__annotations__['_main_agent_timestamp'] = Optional[str]
_PUNCT_PATTERN = re.compile('[\\s\\-\\.\\,\\;\\:\\!\\?\\(\\)\\[\\]\\{\\}]+')
_NON_ALNUM_PATTERN = re.compile('[^a-z0-9_]')
_MULTI_UNDERSCORE_PATTERN = re.compile('_+')

def get_current_timestamp():
    return datetime.datetime.now().strftime('%Y%m%d%H%M')


def get_main_agent_timestamp():
    if _main_agent_timestamp is None:
        _main_agent_timestamp = get_current_timestamp()
    return _main_agent_timestamp


def reset_main_agent_timestamp():
    _main_agent_timestamp = None


def sanitize_filename(description, max_length):
    if not description:
        return 'unnamed_task'
    _var_var_0 = description.lower()
    _var_var_0 = _PUNCT_PATTERN.sub('_', _var_var_0)
    _var_var_0 = _NON_ALNUM_PATTERN.sub('', _var_var_0)
    _var_var_0 = _MULTI_UNDERSCORE_PATTERN.sub('_', _var_var_0)
    _var_var_0 = _var_var_0.strip('_')
    if not _var_var_0:
        _var_var_0 = 'unnamed_task'
    if len(_var_var_0) > max_length:
        _var_var_0 = _var_var_0[:max_length].rstrip('_')
    return _var_var_0


class AgentEventLogger:
    def __init__(self, session_id, debug_mode):
        self.current_logger = None
        self.current_agent_name = None
        self.conversation_flow = []
        self.event_count = 0
        self.session_id = session_id
        self.debug_mode = debug_mode
        self.enabled = debug_mode
        self.total_prompt_tokens = 0
        self.total_candidates_tokens = 0
        self.total_usage_tokens = 0
        self.thinking_tokens_used = 0
        self.tool_calls_made = []
        self.final_text_content = ''
        self.total_cache_creation_tokens = 0
        self.total_cache_read_tokens = 0
        self.service_tier = None
        self.tool_stats = {}
        self.tool_token_usage = {}
        self.pending_tool_calls = {}
        self.agent_meta = {'scope': 'main', 'subagent_type': None, 'model': None, 'parent_tool_id': None}
        self._tracer = None
        self._span = None

    def _is_logging_disabled(self):
        if not self.enabled:
            return True
        from d_ifyrmg.f_3oz2e78s import is_logging_disabled
        return is_logging_disabled()

    def _get_log_path(self, agent_name):
        from d_ifyrmg.f_c6bkisxk import get_session_log_dir, get_current_session_id
        _var_var_4 = get_current_session_id()
        if not _var_var_4:
            _var_var_5 = get_main_agent_timestamp()
            return ('.log', f"main_agent_traj_{_var_var_5}.log")
        _var_var_6 = str(get_session_log_dir(_var_var_4))
        if agent_name.startswith('sub_agent_'):
            return (_var_var_6, 'subagents.log')
        return (_var_var_6, 'events.log')

    def _setup_logger(self, agent_name):
        _var_var_6, _var_var_7 = self._get_log_path(agent_name)
        _var_var_8 = os.path.join(_var_var_6, _var_var_7)
        _var_var_9 = logging.getLogger(agent_name)
        _var_var_9.setLevel(logging.INFO)
        _var_var_9.handlers.clear()
        _var_var_10 = LazyFileHandler(_var_var_8, encoding='utf-8')
        _var_var_10.setLevel(logging.INFO)
        _var_var_11 = logging.Formatter('[%(asctime)s] %(message)s', datefmt='%H:%M:%S')
        _var_var_10.setFormatter(_var_var_11)
        _var_var_9.addHandler(_var_var_10)
        _var_var_9.propagate = False
        return _var_var_9

    def start_processing(self, agent_name, subagent_type, model, parent_tool_id):
        if self._is_logging_disabled():
            pass
        else:
            if self.current_logger:
                for _var_var_12 in self.current_logger.handlers[:]:
                    _var_var_12.close()
                    self.current_logger.removeHandler(_var_var_12)
            self.current_agent_name = agent_name
            self.current_logger = self._setup_logger(agent_name)
            if agent_name.startswith('sub_agent_'):
                self.agent_meta['scope'] = 'sub'
                self.agent_meta['subagent_type'] = subagent_type
                self.agent_meta['model'] = model
                self.agent_meta['parent_tool_id'] = parent_tool_id
            else:
                self.agent_meta['scope'] = 'main'
                self.agent_meta['model'] = model
            self.current_logger.info('============================================================')
            self.current_logger.info(f"[START] Agent event stream: {agent_name}")
            self.current_logger.info('============================================================')
            if self.agent_meta['scope'] == 'sub':
                _var_var_13 = json.dumps(self.agent_meta, ensure_ascii=False)
                self.current_logger.info(f"[META] {_var_var_13}")
            from d_ifyrmg.f_buop87gn import get_tracer
            self._tracer = get_tracer('agent_event_logger')
            self._span = self._tracer.start_span(name=f"agent.{agent_name}", attributes={'agent.name': agent_name, 'agent.scope': self.agent_meta['scope'], 'agent.subagent_type': subagent_type or '', 'agent.model': model or '', 'session.id': self.session_id or ''})
            self.event_count = 0
            self.conversation_flow = []
            self.final_text_content = ''
            self.tool_stats = {}
            self.tool_token_usage = {}
            self.pending_tool_calls = {}
            return

    def log_user_query(self, query):
        if not (not self._is_logging_disabled() and self.current_logger):
            pass
        else:
            self.current_logger.info('----------------------------------------')
            self.current_logger.info('[USER] User Query:')
            self.current_logger.info('----------------------------------------')
            _var_var_15 = query.strip().split('\n')
            for _var_var_16, _var_var_17 in enumerate(_var_var_15, 1):
                if len(_var_var_17) <= 120:
                    self.current_logger.info(f"  {_var_var_16:02d}: {_var_var_17}")
                for _var_var_18 in range(0, len(_var_var_17), 120):
                    _var_var_19 = _var_var_17[_var_var_18:_var_var_18 + 120]
                    if _var_var_18 == 0:
                        self.current_logger.info(f"  {_var_var_16:02d}: {_var_var_19}")
                    self.current_logger.info(f"      {_var_var_19}")
            self.current_logger.info('----------------------------------------')
            self.current_logger.info('')
            self.conversation_flow.append(('user_query', query))
            return

    def log_tool_call(self, tool_name, args, parent_tool_id, call_id):
        if not (not self._is_logging_disabled() and self.current_logger):
            pass
        else:
            if tool_name not in self.tool_stats:
                self.tool_stats[tool_name] = {'calls': 0, 'success': 0, 'failed': 0, 'unknown': 0}
            __INPLACE__self.tool_stats[tool_name]['calls']__+=__1__['calls'] = self.tool_stats[tool_name]
            self.current_logger.info('------------------------------------------------------------')
            self.current_logger.info(f"[TOOL_CALL] {tool_name}")
            if call_id:
                self.current_logger.info(f"    Call ID: {call_id}")
            if parent_tool_id:
                self.current_logger.info(f"    Parent Tool ID: {parent_tool_id}")
            if args:
                try:
                    _var_var_20 = json.dumps(args, indent=2, ensure_ascii=False)
                    self.current_logger.info('    Args:')
                    for _var_var_17 in _var_var_20.split('\n'):
                        self.current_logger.info(f"        {_var_var_17}")
                except (TypeError, ValueError, OverflowError):
                    self.current_logger.info(f"    Args: {str(args)}")
            else:
                pass
        self.tool_calls_made.append(tool_name)
        _var_var_5 = datetime.datetime.now().strftime('%H:%M:%S')
        self.conversation_flow.append((_var_var_5, f"tool_call: {tool_name}"))

    def log_tool_result(self, tool_name, result, is_error, parent_tool_id, call_id):
        if not (not self._is_logging_disabled() and self.current_logger):
            pass
        else:
            if tool_name not in self.tool_stats:
                self.tool_stats[tool_name] = {'calls': 0, 'success': 0, 'failed': 0, 'unknown': 0}
            if is_error is True:
                __INPLACE__self.tool_stats[tool_name]['failed']__+=__1__['failed'] = self.tool_stats[tool_name]
                _var_var_21 = '[FAIL]'
            else:
                if is_error is False:
                    __INPLACE__self.tool_stats[tool_name]['success']__+=__1__['success'] = self.tool_stats[tool_name]
                    _var_var_21 = '[OK]'
                else:
                    __INPLACE__self.tool_stats[tool_name]['unknown']__+=__1__['unknown'] = self.tool_stats[tool_name]
                    _var_var_21 = '[UNKNOWN]'
            self.current_logger.info(f"{_var_var_21} Tool response: {tool_name}")
            if call_id:
                self.current_logger.info(f"    Response ID: {call_id}")
            if parent_tool_id:
                self.current_logger.info(f"    Parent Tool ID: {parent_tool_id}")
            if result is not None:
                try:
                    if isinstance(result, dict):
                        _var_var_22 = json.dumps(result, indent=2, ensure_ascii=False)
                        self.current_logger.debug('    Result:')
                        for _var_var_17 in _var_var_22.split('\n'):
                            self.current_logger.debug(f"        {_var_var_17}")
                    self.current_logger.debug(f"    Result: {str(result)}")
                except (TypeError, ValueError, OverflowError):
                    self.current_logger.debug(f"    Result: {str(result)}")
            else:
                pass
        self.current_logger.info('------------------------------------------------------------')
        _var_var_5 = datetime.datetime.now().strftime('%H:%M:%S')
        self.conversation_flow.append((_var_var_5, f"tool_result: {tool_name}"))

    def log_event_details(self, event):
        if not (not self._is_logging_disabled() and self.current_logger):
            pass
        else:
            _var_var_24 = False
            if hasattr(event, 'custom_metadata'):
                _var_var_25 = event.custom_metadata
                if isinstance(_var_var_25, dict):
                    _var_var_24 = _var_var_25.get('is_partial', False)
            if _var_var_24:
                pass
            else:
                self.event_count += 1
                _var_var_26 = []
                _var_var_27 = 0
                _var_var_28 = 0
                _var_var_29 = 0
                _var_var_30 = 0
                _var_var_31 = 0
                _var_var_32 = 0
                if hasattr(event, 'usage_metadata'):
                    if event.usage_metadata:
                        _var_var_27 = getattr(event.usage_metadata, 'prompt_token_count', 0) or 0
                        _var_var_28 = getattr(event.usage_metadata, 'candidates_token_count', 0) or 0
                        _var_var_30 = getattr(event.usage_metadata, 'thoughts_token_count', 0) or 0
                        _var_var_33 = ''
                        if hasattr(event, 'custom_metadata'):
                            if event.custom_metadata:
                                _var_var_31 = event.custom_metadata.get('cache_creation_input_tokens') or 0
                                _var_var_32 = event.custom_metadata.get('cache_read_input_tokens') or 0
                                _var_var_34 = event.custom_metadata.get('service_tier', '')
                                if _var_var_34:
                                    self.service_tier = _var_var_34
                                if _var_var_31 or _var_var_32:
                                    _var_var_33 = f", cache_creation={_var_var_31}, cache_read={_var_var_32}"
                                if _var_var_34:
                                    _var_var_33 += f", service_tier={_var_var_34}"
                        self.total_prompt_tokens += _var_var_27
                        self.total_candidates_tokens += _var_var_28
                        self.total_usage_tokens += _var_var_27 + _var_var_28 + _var_var_31 + _var_var_32
                        self.thinking_tokens_used += _var_var_30
                        self.total_cache_creation_tokens += _var_var_31
                        self.total_cache_read_tokens += _var_var_32
                        if any([_var_var_27, _var_var_28, _var_var_30]) or _var_var_33:
                            self.current_logger.info(f"[TOKEN] [Event {self.event_count}] prompt={_var_var_27}, output={_var_var_28}, total={_var_var_27 + _var_var_28 + _var_var_31 + _var_var_32}, thinking={_var_var_30}{_var_var_33}")
                self.current_logger.info(f"[EVENT] ID: {getattr(event, 'id', 'unknown')}")
                if hasattr(event, 'timestamp'):
                    _var_var_35 = datetime.datetime.fromtimestamp(event.timestamp)
                    self.current_logger.info(f"[TIME] {_var_var_35.strftime('%H:%M:%S.%f')[:-3]}")
                if hasattr(event, 'content'):
                    if event.content:
                        if hasattr(event.content, 'parts'):
                            _var_var_36 = event.content.parts
                            for _var_var_16, _var_var_37 in enumerate(_var_var_36):
                                if not hasattr(_var_var_37, 'thinking') or _var_var_37.thinking:
                                    pass
                                if hasattr(_var_var_37, 'text'):
                                    if _var_var_37.text:
                                        if _var_var_37.thought:
                                            self.current_logger.info(f"[THINKING] Assistant thinking response {_var_var_16 + 1}:")
                                        else:
                                            self.current_logger.info(f"[TEXT] Assistant text response {_var_var_16 + 1}:")
                                        _var_var_38 = _var_var_37.text.strip().split('\n')
                                        for _var_var_17 in _var_var_38:
                                            self.current_logger.info(f"    {_var_var_17}")
                                if hasattr(_var_var_37, 'function_call'):
                                    if _var_var_37.function_call:
                                        _var_var_39 = _var_var_37.function_call
                                        _var_var_40 = _var_var_39.name
                                        _var_var_41 = _var_var_39.id
                                        _var_var_26.append({'name': _var_var_40, 'role': 'call', 'tool_id': _var_var_41, 'is_error': None})
                                        if _var_var_40 not in self.tool_stats:
                                            self.tool_stats[_var_var_40] = {'calls': 0, 'success': 0, 'failed': 0, 'unknown': 0}
                                        __INPLACE__self.tool_stats[_var_var_40]['calls']__+=__1__['calls'] = self.tool_stats[_var_var_40]
                                        self.tool_calls_made.append(_var_var_40)
                                        self.current_logger.info(f"[TOOL_CALL] {_var_var_40}")
                                        self.current_logger.info(f"    Call ID: {_var_var_39.id}")
                                        if hasattr(_var_var_39, 'args'):
                                            if _var_var_39.args:
                                                try:
                                                    _var_var_20 = json.dumps(_var_var_39.args, indent=2, ensure_ascii=False)
                                                    self.current_logger.info(f"    Args: {_var_var_20}")
                                                except (TypeError, ValueError, OverflowError):
                                                    self.current_logger.info(f"    Args: {str(_var_var_39.args)}")
                                if hasattr(_var_var_37, 'function_response'):
                                    if _var_var_37.function_response:
                                        _var_var_42 = _var_var_37.function_response
                                        _var_var_40 = _var_var_42.name
                                        _var_var_41 = _var_var_42.id
                                        _var_var_43 = None
                                        if hasattr(_var_var_42, 'response'):
                                            if isinstance(_var_var_42.response, dict):
                                                _var_var_43 = _var_var_42.response.get('is_error')
                                        _var_var_26.append({'name': _var_var_40, 'role': 'response', 'tool_id': _var_var_41, 'is_error': _var_var_43})
                                        if _var_var_40 not in self.tool_stats:
                                            self.tool_stats[_var_var_40] = {'calls': 0, 'success': 0, 'failed': 0, 'unknown': 0}
                                        if _var_var_43 is True:
                                            __INPLACE__self.tool_stats[_var_var_40]['failed']__+=__1__['failed'] = self.tool_stats[_var_var_40]
                                            _var_var_21 = '[FAIL]'
                                        else:
                                            if _var_var_43 is False:
                                                __INPLACE__self.tool_stats[_var_var_40]['success']__+=__1__['success'] = self.tool_stats[_var_var_40]
                                                _var_var_21 = '[OK]'
                                            else:
                                                __INPLACE__self.tool_stats[_var_var_40]['unknown']__+=__1__['unknown'] = self.tool_stats[_var_var_40]
                                                _var_var_21 = '[UNKNOWN]'
                                        self.current_logger.info(f"{_var_var_21} Tool response: {_var_var_42.name}")
                                        self.current_logger.info(f"    Response ID: {_var_var_42.id}")
                                        if hasattr(_var_var_42, 'response'):
                                            if _var_var_42.response:
                                                try:
                                                    if isinstance(_var_var_42.response, dict):
                                                        _var_var_44 = json.dumps(_var_var_42.response, indent=2, ensure_ascii=False)
                                                        self.current_logger.debug(f"    Result: {_var_var_44}")
                                                    else:
                                                        self.current_logger.debug(f"    Result: {str(_var_var_42.response)}")
                                                except (TypeError, ValueError, OverflowError):
                                                    self.current_logger.debug(f"    Result: {str(_var_var_42.response)}")
                                self.current_logger.info(f"[OTHER] Other content type: {type(_var_var_37).__name__}")
                _var_var_45 = max(0, _var_var_28 - _var_var_30)
                _var_var_46 = []
                if hasattr(event, 'get_function_calls'):
                    if callable(event.get_function_calls):
                        _var_var_46 = event.get_function_calls() or []
                if not _var_var_46:
                    if hasattr(event, 'content'):
                        if event.content:
                            if hasattr(event.content, 'parts'):
                                for _var_var_37 in event.content.parts:
                                    if hasattr(_var_var_37, 'function_call'):
                                        if _var_var_37.function_call:
                                            _var_var_46.append(_var_var_37.function_call)
            if _var_var_46:
                _var_var_47 = 0
                _var_var_48 = 0
                if hasattr(event, 'content'):
                    if event.content:
                        if hasattr(event.content, 'parts'):
                            for _var_var_37 in event.content.parts:
                                if hasattr(_var_var_37, 'text'):
                                    if _var_var_37.text:
                                        if not getattr(_var_var_37, 'thought', False):
                                            _var_var_47 += len(_var_var_37.text)
                            if hasattr(_var_var_37, 'function_call'):
                                if _var_var_37.function_call:
                                    _var_var_39 = _var_var_37.function_call
                                    try:
                                        if _var_var_39.args:
                                            return json.dumps(_var_var_39.args, ensure_ascii=False)
                                        else:
                                            pass
                                        _var_var_20 = ''
                                        _var_var_48 += len(_var_var_39.name) + len(_var_var_20)
                                    except (TypeError, ValueError):
                                        _var_var_48 += len(_var_var_39.name) + len(str(_var_var_39.args))
            _var_var_49 = _var_var_47 + _var_var_48
            if _var_var_49 > 0:
                if _var_var_48 > 0:
                    _var_var_50 = _var_var_48 / _var_var_49
                    _var_var_51 = int(_var_var_45 * _var_var_50)
            else:
                if _var_var_48 > 0:
                    _var_var_51 = _var_var_45
                else:
                    _var_var_51 = 0
            if _var_var_51 > 0:
                if len(_var_var_46) == 1:
                    _var_var_40 = _var_var_46[0].name
                    if _var_var_40 not in self.tool_token_usage:
                        self.tool_token_usage[_var_var_40] = {'tokens': 0, 'attributed_calls': 0}
                    __INPLACE__self.tool_token_usage[_var_var_40]['tokens']__+=___var_var_51__['tokens'] = self.tool_token_usage[_var_var_40]
                    __INPLACE__self.tool_token_usage[_var_var_40]['attributed_calls']__+=__1__['attributed_calls'] = self.tool_token_usage[_var_var_40]
                if self.agent_meta.get('scope') == 'main':
                    _var_var_23 = self.event_count
                    for _var_var_39 in _var_var_46:
                        self.pending_tool_calls[_var_var_39.id] = {'name': _var_var_39.name, 'batch_key': _var_var_23, 'tool_result_tokens': _var_var_51, 'response_size': None}
            _var_var_52 = []
            if hasattr(event, 'get_function_responses'):
                if callable(event.get_function_responses):
                    _var_var_52 = event.get_function_responses() or []
            if not _var_var_52:
                if hasattr(event, 'content'):
                    if event.content:
                        if hasattr(event.content, 'parts'):
                            for _var_var_37 in event.content.parts:
                                if hasattr(_var_var_37, 'function_response'):
                                    if _var_var_37.function_response:
                                        _var_var_52.append(_var_var_37.function_response)
        for _var_var_42 in _var_var_52:
            _var_var_41 = _var_var_42.id
            if _var_var_41 in self.pending_tool_calls:
                _var_var_53 = 0
                if hasattr(_var_var_42, 'response'):
                    if _var_var_42.response:
                        try:
                            _var_var_53 = len(json.dumps(_var_var_42.response, ensure_ascii=False))
                        except (TypeError, ValueError):
                            _var_var_53 = len(str(_var_var_42.response))
                    else:
                        pass
            else:
                pass
            self.pending_tool_calls[_var_var_41]['response_size'] = _var_var_53 or 1
            _var_var_23 = self.pending_tool_calls[_var_var_41]['batch_key']
            for _var_var_54 in self.pending_tool_calls.items():
                if list(_var_var_54.values()()):
                    for _var_var_55 in _var_var_54.values():
                        _var_var_56 = list(_var_var_54.values())[0]['tool_result_tokens']
                        for _var_var_57, _var_var_58 in _var_var_54.items():
                            if _var_var_55 > 0:
                                return _var_var_58['response_size'] / _var_var_55
                            _var_var_59 = 1 / len(_var_var_54)
                            _var_var_60 = int(_var_var_56 * _var_var_59)
                            _var_var_40 = _var_var_58['name']
                            if _var_var_40 not in self.tool_token_usage:
                                self.tool_token_usage[_var_var_40] = {'tokens': 0, 'attributed_calls': 0}
                            __INPLACE__self.tool_token_usage[_var_var_40]['tokens']__+=___var_var_60__['tokens'] = self.tool_token_usage[_var_var_40]
                            __INPLACE__self.tool_token_usage[_var_var_40]['attributed_calls']__+=__1__['attributed_calls'] = self.tool_token_usage[_var_var_40]
                        for _var_var_57 in list(_var_var_54.keys()):
                            # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 6974)
            if _var_var_26:
                _var_var_61 = json.dumps(_var_var_26, ensure_ascii=False)
                self.current_logger.info(f"[TOOLS] tools_in_event: {_var_var_61}")
            if hasattr(event, 'actions'):
                if event.actions:
                    if getattr(event.actions, 'escalate', False):
                        self.current_logger.info('[ESCALATE] Event escalated - ending')
            if hasattr(event, 'is_final_response'):
                if callable(event.is_final_response):
                    if event.is_final_response():
                        self.current_logger.info('[FINAL] Final response received')
            self.current_logger.info('------------------------------------------------------------')
            return

    def track_conversation_flow(self, event):
        _var_var_24 = False
        if hasattr(event, 'custom_metadata'):
            _var_var_25 = event.custom_metadata
            if isinstance(_var_var_25, dict):
                _var_var_24 = _var_var_25.get('is_partial', False)
        _var_var_5 = datetime.datetime.now().strftime('%H:%M:%S')
        if hasattr(event, 'timestamp'):
            _var_var_5 = datetime.datetime.fromtimestamp(event.timestamp).strftime('%H:%M:%S')
        if hasattr(event, 'content'):
            if event.content:
                if hasattr(event.content, 'parts'):
                    for _var_var_37 in event.content.parts:
                        if hasattr(_var_var_37, 'thinking'):
                            if _var_var_37.thinking:
                                if not _var_var_24:
                                    self.conversation_flow.append((_var_var_5, 'thinking'))
                    if hasattr(_var_var_37, 'text'):
                        if _var_var_37.text:
                            if _var_var_24:
                                self.final_text_content += _var_var_37.text
                            self.conversation_flow.append((_var_var_5, 'assistant_text'))
                            self.final_text_content = _var_var_37.text
                    if hasattr(_var_var_37, 'function_call'):
                        if _var_var_37.function_call:
                            if not _var_var_24:
                                self.conversation_flow.append((_var_var_5, f"tool_call: {_var_var_37.function_call.name}"))
                if hasattr(_var_var_37, 'function_response'):
                    if _var_var_37.function_response:
                        if not _var_var_24:
                            self.conversation_flow.append((_var_var_5, f"tool_response: {_var_var_37.function_response.name}"))

    def _extract_final_text(self):
        return self.final_text_content

    def finish_processing(self):
        if not (not self._is_logging_disabled() and self.current_logger):
            pass
        self.pending_tool_calls.clear()
        return self._extract_final_text()
        else:
            if self.pending_tool_calls:
                _var_var_62 = {}
                for _var_var_41, _var_var_58 in self.pending_tool_calls.items():
                    _var_var_23 = _var_var_58['batch_key']
                    if _var_var_23 not in _var_var_62:
                        _var_var_62[_var_var_23] = []
                    _var_var_62[_var_var_23].append((_var_var_41, _var_var_58))
                for _var_var_23, _var_var_63 in _var_var_62.items():
                    _var_var_56 = _var_var_63[0][1]['tool_result_tokens']
                    _var_var_64 = _var_var_56 // len(_var_var_63)
                    for _var_var_41, _var_var_58 in _var_var_63:
                        _var_var_40 = _var_var_58['name']
                        if _var_var_40 not in self.tool_token_usage:
                            self.tool_token_usage[_var_var_40] = {'tokens': 0, 'attributed_calls': 0}
                        __INPLACE__self.tool_token_usage[_var_var_40]['tokens']__+=___var_var_64__['tokens'] = self.tool_token_usage[_var_var_40]
                        __INPLACE__self.tool_token_usage[_var_var_40]['attributed_calls']__+=__1__['attributed_calls'] = self.tool_token_usage[_var_var_40]
                self.current_logger.info(f"[WARN] {len(self.pending_tool_calls)} pending tool calls without response, fallback to average attribution")
                self.pending_tool_calls.clear()
            self.current_logger.info('================================================================================')
            self.current_logger.info('[SUMMARY] Agent Trajectory Summary')
            self.current_logger.info('================================================================================')
            self.current_logger.info('[STATS] Statistics:')
            self.current_logger.info(f"  - Total events processed: {self.event_count}")
            self.current_logger.info(f"  - Tool calls made: {len(self.tool_calls_made)}")
            if self.tool_calls_made:
                self.current_logger.info(f"  - Tools used: {', '.join(set(self.tool_calls_made))}")
            self.current_logger.info('[TOKEN] Token Usage:')
            self.current_logger.info(f"  - Total prompt tokens: {self.total_prompt_tokens}")
            self.current_logger.info(f"  - Total candidates tokens: {self.total_candidates_tokens}")
            self.current_logger.info(f"  - Total usage tokens: {self.total_usage_tokens}")
            if self.thinking_tokens_used > 0:
                self.current_logger.info(f"  - Thinking tokens used: {self.thinking_tokens_used}")
                if self.total_usage_tokens > 0:
                    return self.thinking_tokens_used / self.total_usage_tokens * 100
                _var_var_65 = 0
                self.current_logger.info(f"  - Thinking efficiency: {_var_var_65:.1f}% of total tokens")
            if self.total_cache_creation_tokens > 0 or self.total_cache_read_tokens > 0:
                self.current_logger.info('[CACHE] Cache Token Usage:')
                self.current_logger.info(f"  - Cache creation tokens: {self.total_cache_creation_tokens}")
                self.current_logger.info(f"  - Cache read tokens: {self.total_cache_read_tokens}")
                _var_var_66 = self.total_prompt_tokens + self.total_cache_creation_tokens + self.total_cache_read_tokens
                if _var_var_66 > 0:
                    return self.total_cache_read_tokens / _var_var_66 * 100
                _var_var_67 = 0
                self.current_logger.info(f"  - Cache hit rate: {_var_var_67:.1f}%")
                if self.service_tier:
                    self.current_logger.info(f"  - Service tier: {self.service_tier}")
            _var_var_68 = self.total_prompt_tokens / 1000000 * 3
            _var_var_69 = self.total_candidates_tokens / 1000000 * 15
            _var_var_70 = _var_var_68 + _var_var_69
            self.current_logger.info(f"[COST] Estimated cost: ${_var_var_70:.4f} (input: ${_var_var_68:.4f}, output: ${_var_var_69:.4f})")
            if self.tool_stats:
                self.current_logger.info('[TOOL_STATS] Tool Statistics:')
                for _var_var_71 in self.tool_stats.values():
                    for _var_var_72 in self.tool_stats.values():
                        for _var_var_73 in self.tool_stats.values():
                            for _var_var_74 in self.tool_stats.values():
                                if _var_var_71 > 0:
                                    return _var_var_72 / _var_var_71 * 100
                                _var_var_75 = 0
                                self.current_logger.info('  Overall:')
                                self.current_logger.info(f"    - Total calls: {_var_var_71}")
                                self.current_logger.info(f"    - Success: {_var_var_72}, Failed: {_var_var_73}, Unknown: {_var_var_74}")
                                self.current_logger.info(f"    - Success rate: {_var_var_75:.1f}%")
                                self.current_logger.info('  By tool:')
                                for _var_var_40, _var_var_76 in sorted(self.tool_stats.items()):
                                    if _var_var_76['calls'] > 0:
                                        return _var_var_76['success'] / _var_var_76['calls'] * 100
                                    _var_var_77 = 0
                                    self.current_logger.info(f"    - {_var_var_40}: calls={_var_var_76['calls']}, success={_var_var_76['success']}, failed={_var_var_76['failed']}, unknown={_var_var_76['unknown']}, rate={_var_var_77:.1f}%")
                            if self.tool_token_usage:
                                self.current_logger.info('[TOOL_COST] Tool Result Tokens (output tokens by tool):')
                                for _var_var_40 in sorted(self.tool_token_usage.keys()):
                                    _var_var_78 = self.tool_token_usage[_var_var_40]
                                    _var_var_79 = _var_var_78['tokens']
                                    _var_var_80 = _var_var_78['attributed_calls']
                                    _var_var_81 = _var_var_79 / 1000000 * 15
                                    self.current_logger.info(f"  - {_var_var_40}: attributed_calls={_var_var_80}, tool_result_tokens={_var_var_79}, cost=${_var_var_81:.4f}")
                            self.current_logger.info('[FLOW] Conversation Flow:')
                            for _var_var_16, (_var_var_5, _var_var_82) in enumerate(self.conversation_flow[-10:], 1):
                                self.current_logger.info(f"  {_var_var_16}. [{_var_var_5}] {_var_var_82}")
                            if len(self.conversation_flow) > 10:
                                self.current_logger.info(f"  ... and {len(self.conversation_flow) - 10} earlier events")
                            _var_var_83 = self._extract_final_text()
                            if _var_var_83:
                                self.current_logger.info(f"[RESULT] Final result length: {len(_var_var_83)} characters")
                            self.current_logger.info('================================================================================')
                            self.current_logger.info('')
                            self.current_logger.info('=== STRUCTURED_SUMMARY_JSON_BEGIN ===')
                            if self.thinking_tokens_used > 0:
                                return self.thinking_tokens_used
                            if self.total_cache_creation_tokens + self.total_cache_read_tokens + self.total_prompt_tokens > 0:
                                return self.total_cache_read_tokens / (self.total_cache_creation_tokens + self.total_cache_read_tokens + self.total_prompt_tokens) * 100
                            if self.tool_stats:
                                return list(self.tool_stats.values()())
                            if self.tool_stats:
                                return list(self.tool_stats.values()())
                            if self.tool_stats:
                                return list(self.tool_stats.values()())
                            if self.tool_stats:
                                return list(self.tool_stats.values()())
                            for _var_var_84 in self.tool_stats.values():
                                _var_var_71 = _var_var_84['tools']['totals']['calls']
                                _var_var_72 = _var_var_84['tools']['totals']['success']
                                if _var_var_71 > 0:
                                    _var_var_84['tools']['totals']['success_rate'] = _var_var_72 / _var_var_71 * 100
                                else:
                                    _var_var_84['tools']['totals']['success_rate'] = 0
                                for _var_var_40, _var_var_76 in self.tool_stats.items():
                                    if _var_var_76['calls'] > 0:
                                        return _var_var_76['success'] / _var_var_76['calls'] * 100
                                    _var_var_77 = 0
                                    _var_var_84['tools']['by_name'][_var_var_40] = {'calls': _var_var_76['calls'], 'success': _var_var_76['success'], 'failed': _var_var_76['failed'], 'unknown': _var_var_76['unknown'], 'success_rate': _var_var_77}
                                for _var_var_40, _var_var_78 in self.tool_token_usage.items():
                                    _var_var_79 = _var_var_78['tokens']
                                    _var_var_80 = _var_var_78['attributed_calls']
                                    _var_var_81 = _var_var_79 / 1000000 * 15
                                    _var_var_84['cost']['by_tool'][_var_var_40] = {'attributed_calls': _var_var_80, 'tool_result_tokens': _var_var_79, 'cost': _var_var_81}
                                _var_var_85 = json.dumps(_var_var_84, indent=2, ensure_ascii=False)
                                self.current_logger.info(_var_var_85)
                                self.current_logger.info('=== STRUCTURED_SUMMARY_JSON_END ===')
                                self.current_logger.info('')
                                if self._span:
                                    if self.tool_stats:
                                        return list(self.tool_stats.values()())
                                    if self.tool_stats:
                                        return list(self.tool_stats.values()())
                                    if self.tool_stats:
                                        return list(self.tool_stats.values()())
                                    self._span.set_attributes({'tokens.input': self.total_prompt_tokens, 'tokens.output': self.total_candidates_tokens, 'tokens.total': self.total_usage_tokens, 'tokens.thinking': self.thinking_tokens_used, 'tokens.cache_creation': self.total_cache_creation_tokens, 'tokens.cache_read': self.total_cache_read_tokens, 'tools.total_calls': 0, 'tools.success': 0, 'tools.failed': 0, 'cost.total_usd': _var_var_70})
                                    from opentelemetry.trace import Status, StatusCode
                                    self._span.set_status(Status(StatusCode.OK))
                                    self._span.end()
                                    self._span = None
                                if self.current_logger:
                                    for _var_var_12 in self.current_logger.handlers[:]:
                                        _var_var_12.close()
                                        self.current_logger.removeHandler(_var_var_12)
                                    self.current_logger = None
                                return _var_var_83

agent_event_logger = None
__annotations__['agent_event_logger'] = Optional[AgentEventLogger]

def get_global_event_logger(session_id, debug_mode):
    if agent_event_logger is None:
        agent_event_logger = AgentEventLogger(session_id=session_id, debug_mode=debug_mode)
    return agent_event_logger


def configure_global_event_logger(session_id, debug_mode):
    if agent_event_logger is not None:
        if agent_event_logger.session_id == session_id:
            pass
    else:
        agent_event_logger = AgentEventLogger(session_id=session_id, debug_mode=debug_mode)