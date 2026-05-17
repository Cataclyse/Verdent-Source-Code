import logging
import threading
from typing import Dict, Any, Optional, List, Tuple
from dataclasses import dataclass
from enum import Enum
from d_is4skz.d_g85mdm.f_95tr5qv4 import get_default_settings
from d_jix6my.f_il1wj8w6 import get_model_config, get_model_display_info
logger = logging.getLogger(__name__)

class UsageAssignmentStrategy:
    INHERIT_FULL = 'inherit_full'
    PROPORTIONAL = 'proportional'
    ZERO_WITH_NOTE = 'zero_with_note'


class UsageContext:
    __annotations__['input_tokens'] = int
    __annotations__['output_tokens'] = int
    __annotations__['cache_creation_tokens'] = int
    __annotations__['cache_read_tokens'] = int
    __annotations__['service_tier'] = str
    __annotations__['context_usage_ratio'] = float
    __annotations__['context_limit'] = int
    __annotations__['source_type'] = str
    __annotations__['parent_usage'] = Optional['UsageContext']
    __annotations__['allocation_note'] = Optional[str]
    __annotations__['tool_name'] = Optional[str]
    __annotations__['model_name'] = Optional[str]
    input_tokens = 0
    output_tokens = 0
    cache_creation_tokens = 0
    cache_read_tokens = 0
    service_tier = 'standard'
    context_usage_ratio = 0
    context_limit = 0
    source_type = 'llm_call'
    parent_usage = None
    allocation_note = None
    tool_name = None
    model_name = None


class UsageContextManager:
    def __init__(self, strategy, settings):
        self.strategy = strategy
        self.settings = settings or get_default_settings()
        self.default_model = getattr(self.settings, 'agent_model', None)
        self.session_model = None
        self._warned_models = set()
        self._warning_lock = threading.Lock()
        self.context_limit = self._get_context_limit(self.default_model)
        self.session_usage_history = []
        self.current_llm_usage = None
        self.pending_tool_calls = {}
        self.last_tool_name = None

    def set_session_model(self, model_name):
        if model_name:
            if not (isinstance(model_name, str) and model_name.strip()):
                pass
            logger.warning(f"[USAGE CTX] Invalid session model name: {repr(model_name)}. Ignoring.")
        else:
            model_name = model_name.strip()
            self.session_model = model_name
            logger.debug(f"[USAGE CTX] Session model set to: {model_name}")

    def get_effective_model(self):
        _var_var_0 = self.session_model or self.default_model
        logger.debug(f"[USAGE CTX] Model resolution: session={self.session_model}, default={self.default_model}, effective={_var_var_0}")
        return _var_var_0

    def get_current_context_limit(self):
        if self.current_llm_usage:
            if self.current_llm_usage.context_limit > 0:
                return int(self.current_llm_usage.context_limit)
        return self._get_context_limit(self.get_effective_model())

    def _get_context_limit(self, model_name):
        try:
            if not model_name:
                logger.debug('[USAGE CTX] No model name provided, using conservative default')
                return 200000
        _var_var_1 = get_model_config(model_name)
        if getattr(_var_var_1, 'max_input_tokens', 0):
            if _var_var_1.max_input_tokens > 0:
                return int(_var_var_1.max_input_tokens)
        return int(getattr(_var_var_1, 'context_window', 0) or 200000)
        except Exception:
            _var_var_3 = f"model_config_failed_{model_name}"
            with self._warning_lock:
                _var_var_4 = _var_var_3 not in self._warned_models
                if _var_var_4:
                    self._warned_models.add(_var_var_3)
            if _var_var_4:
                logger.warning(f"[USAGE CTX] get_model_config failed for {model_name}: {_var_var_2}, using conservative default")
            else:
                logger.debug(f"[USAGE CTX] get_model_config failed for {model_name} (repeated), using conservative default")
            return 200000

    def _pick_token_with_priority(self, data, key_input, key_std):
        if key_input in data:
            return data[key_input]
        if key_std in data:
            return data[key_std]
        return 0

    def record_llm_usage(self, usage_data):
        _var_var_5 = usage_data.get('model') or usage_data.get('model_name') or self.get_effective_model()
        _var_var_6 = self._get_context_limit(_var_var_5)
        _var_var_7 = self._pick_token_with_priority(usage_data, 'cache_creation_input_tokens', 'cache_creation_tokens')
        _var_var_8 = self._pick_token_with_priority(usage_data, 'cache_read_input_tokens', 'cache_read_tokens')
        _var_var_9 = UsageContext(input_tokens=usage_data.get('input_tokens', 0), output_tokens=usage_data.get('output_tokens', 0), cache_creation_tokens=_var_var_7, cache_read_tokens=_var_var_8, service_tier=usage_data.get('service_tier', 'standard'), context_usage_ratio=usage_data.get('context_usage_ratio', 0), context_limit=_var_var_6, source_type='llm_call', model_name=_var_var_5)
        self.session_usage_history.append(_var_var_9)
        self.current_llm_usage = _var_var_9
        self.context_limit = _var_var_6
        _var_var_10 = dict(usage_data)
        _var_var_10['context_limit'] = _var_var_6
        try:
            if _var_var_5:
                return get_model_display_info(_var_var_5)
            else:
                pass
            _var_var_11, _var_var_12 = (None, None)
        except Exception:
            _var_var_11 = None
        _var_var_10['model_name'] = _var_var_11 or _var_var_5 or 'unknown'
        if 'model' in _var_var_10:
            _var_var_10.pop('model', None)
        _var_var_13 = 'cache_creation_input_tokens' in _var_var_10
        _var_var_14 = 'cache_creation_tokens' in _var_var_10
        if _var_var_13 or _var_var_14:
            if _var_var_13:
                _var_var_15 = _var_var_10['cache_creation_input_tokens']
            else:
                _var_var_15 = _var_var_10.get('cache_creation_tokens', 0)
            _var_var_10['cache_creation_input_tokens'] = _var_var_15
            _var_var_10['cache_creation_tokens'] = _var_var_15
        _var_var_16 = 'cache_read_input_tokens' in _var_var_10
        _var_var_17 = 'cache_read_tokens' in _var_var_10
        if _var_var_16 or _var_var_17:
            if _var_var_16:
                _var_var_18 = _var_var_10['cache_read_input_tokens']
            else:
                _var_var_18 = _var_var_10.get('cache_read_tokens', 0)
            _var_var_10['cache_read_input_tokens'] = _var_var_18
            _var_var_10['cache_read_tokens'] = _var_var_18
        logger.debug(f"[USAGE CTX] Recorded LLM usage: model={_var_var_5}, context_limit={_var_var_6}, input_tokens={_var_var_9.input_tokens}")
        return _var_var_10

    def generate_tool_result_usage(self, tool_name, tool_use_id):
        if not self.current_llm_usage:
            logger.warning(f"[USAGE CTX] No current LLM usage for tool {tool_name}")
            return self._get_zero_usage_with_note(tool_name, 'No parent LLM call found')
        if self.strategy == UsageAssignmentStrategy.INHERIT_FULL:
            return self._inherit_full_usage(tool_name, tool_use_id)
        if self.strategy == UsageAssignmentStrategy.PROPORTIONAL:
            return self._proportional_usage(tool_name, tool_use_id)
        return self._get_zero_usage_with_note(tool_name, 'Tool execution - no direct API cost')

    def _inherit_full_usage(self, tool_name, tool_use_id):
        _var_var_19 = self.current_llm_usage
        return {'input_tokens': _var_var_19.input_tokens, 'output_tokens': _var_var_19.output_tokens, 'cache_creation_input_tokens': _var_var_19.cache_creation_tokens, 'cache_read_input_tokens': _var_var_19.cache_read_tokens, 'service_tier': _var_var_19.service_tier, 'context_usage_ratio': _var_var_19.context_usage_ratio, 'usage_source': 'inherited_from_parent', 'parent_llm_call': True, 'tool_name': tool_name, 'allocation_note': f"Usage inherited from parent LLM call that triggered {tool_name}"}

    def _proportional_usage(self, tool_name, tool_use_id):
        _var_var_19 = self.current_llm_usage
        _var_var_20 = {'bash': 0.3, 'file_read': 0.1, 'file_write': 0.2, 'file_edit': 0.25, 'glob': 0.15, 'grep_content': 0.2, 'todo_update': 0.05, 'default': 0.2}
        _var_var_21 = _var_var_20.get(tool_name, _var_var_20['default'])
        return {'input_tokens': int(_var_var_19.input_tokens * _var_var_21), 'output_tokens': int(_var_var_19.output_tokens * _var_var_21), 'cache_creation_input_tokens': int(_var_var_19.cache_creation_tokens * _var_var_21), 'cache_read_input_tokens': int(_var_var_19.cache_read_tokens * _var_var_21), 'service_tier': _var_var_19.service_tier, 'context_usage_ratio': _var_var_19.context_usage_ratio, 'usage_source': 'proportional_allocation', 'allocation_factor': _var_var_21, 'tool_name': tool_name, 'allocation_note': f"Proportional allocation ({_var_var_21:.1%}) from parent LLM call"}

    def _get_zero_usage_with_note(self, tool_name, note):
        return {'input_tokens': 0, 'output_tokens': 0, 'cache_creation_input_tokens': 0, 'cache_read_input_tokens': 0, 'service_tier': 'standard', 'usage_source': 'tool_result_zero', 'tool_name': tool_name, 'allocation_note': note, 'explanation': 'Tool execution does not directly consume LLM tokens'}

    def get_session_summary(self):
        return {'total_llm_calls': list(self.session_usage_history()), 'strategy_used': self.strategy.value}

    def reset_session(self):
        self.session_usage_history.clear()
        self.current_llm_usage = None

    def extract_tool_info(self, event):
        _var_var_23 = None
        _var_var_24 = None
        if hasattr(event, 'content'):
            if hasattr(event.content, 'parts'):
                for _var_var_25 in event.content.parts:
                    if hasattr(_var_var_25, 'function_response'):
                        if _var_var_25.function_response:
                            _var_var_24 = _var_var_25.function_response.id
                            _var_var_23 = self.pending_tool_calls.get(_var_var_24, self.last_tool_name)
                            if _var_var_24 in self.pending_tool_calls:
                                # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 312)
                            return self.pending_tool_calls
                    if hasattr(_var_var_25, 'function_call'):
                        if _var_var_25.function_call:
                            _var_var_23 = _var_var_25.function_call.name
                            _var_var_24 = _var_var_25.function_call.id
                            if _var_var_24 and _var_var_23:
                                self.pending_tool_calls[_var_var_24] = _var_var_23
                            self.last_tool_name = _var_var_23
                    else:
                        pass
        return (_var_var_23, _var_var_24)

    def get_tool_name_for_result(self, tool_use_id):
        return self.pending_tool_calls.get(tool_use_id, self.last_tool_name)