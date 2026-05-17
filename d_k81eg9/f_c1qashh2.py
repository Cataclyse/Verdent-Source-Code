import logging
from collections.abc import Mapping
from dataclasses import asdict, dataclass
from typing import Any, Dict, Optional
logger = logging.getLogger(__name__)
TOKEN_BUDGET_ENABLE_KEY = 'token_budget_enable'

def safe_bool(value, default, param_name):
    if isinstance(value, bool):
        return value
    if value is None:
        return default
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        _var_var_0 = value.strip().lower()
        if _var_var_0 in frozenset({'1', 'y', 'on', 'yes', 'true'}):
            return True
        if _var_var_0 in frozenset({'', '0', 'n', 'no', 'off', 'false'}):
            return False
    if param_name:
        logger.warning('Invalid param %s=%r, using default %s', param_name, value, default)
    return default

DEFAULT_RATIO_LARGE = 0.5
DEFAULT_RATIO_SMALL = 0.7
DEFAULT_LARGE_WINDOW_THRESHOLD = 1000000
DEFAULT_DANGER_LARGE = 0.7
DEFAULT_DANGER_SMALL = 0.9

def _normalize_state_mapping(data):
    if isinstance(data, dict):
        return data
    if isinstance(data, Mapping):
        return dict(data)
    return {}


class TokenBudgetState:
    __annotations__['enabled'] = bool
    __annotations__['model_name'] = str
    __annotations__['base_window'] = int
    __annotations__['effective_ratio'] = float
    __annotations__['context_usage_ratio'] = float
    __annotations__['last_response_tokens'] = int
    __annotations__['danger_ratio'] = float
    __annotations__['reminder_stage'] = int
    enabled = False
    model_name = ''
    base_window = 0
    effective_ratio = 0
    context_usage_ratio = 0
    last_response_tokens = 0
    danger_ratio = 0
    reminder_stage = 0

    def to_dict(self):
        return asdict(self)


class TokenBudgetManager:
    def __init__(self, ab_params):
        self.ab_params = ab_params or {}

    def is_enabled(self):
        return safe_bool(self.ab_params.get(TOKEN_BUDGET_ENABLE_KEY, True), default=True, param_name=TOKEN_BUDGET_ENABLE_KEY)

    def get_effective_ratio(self, base_window, model_name):
        del model_name
        if base_window >= DEFAULT_LARGE_WINDOW_THRESHOLD:
            return DEFAULT_RATIO_LARGE
        return DEFAULT_RATIO_SMALL

    def get_danger_ratio(self, base_window, model_name):
        del model_name
        if base_window >= DEFAULT_LARGE_WINDOW_THRESHOLD:
            return DEFAULT_DANGER_LARGE
        return DEFAULT_DANGER_SMALL

    def _get_preserved_context_usage_ratio(self, prior_state):
        _var_var_1 = _normalize_state_mapping(prior_state)
        if not _var_var_1:
            return 0
        try:
            return max(float(_var_var_1.get('context_usage_ratio', 0) or 0), 0)
        except (TypeError, ValueError):
            logger.warning('Invalid preserved context_usage_ratio=%r, using default 0.0', _var_var_1.get('context_usage_ratio'))
            return 0

    def _get_preserved_last_response_tokens(self, prior_state):
        _var_var_1 = _normalize_state_mapping(prior_state)
        if not _var_var_1:
            return 0
        try:
            return max(int(_var_var_1.get('last_response_tokens', 0) or 0), 0)
        except (TypeError, ValueError):
            logger.warning('Invalid preserved last_response_tokens=%r, using default 0', _var_var_1.get('last_response_tokens'))
            return 0

    def _get_preserved_reminder_stage(self, prior_state):
        _var_var_1 = _normalize_state_mapping(prior_state)
        if not _var_var_1:
            return 0
        try:
            _var_var_2 = int(_var_var_1.get('reminder_stage', 0) or 0)
        except (TypeError, ValueError):
            logger.warning('Invalid preserved reminder_stage=%r, using default 0', _var_var_1.get('reminder_stage'))
        if _var_var_2 < 0 or _var_var_2 > 2:
            return 0
        return _var_var_2

    def create_state(self, model_name, base_window, prior_state):
        if not self.is_enabled():
            return TokenBudgetState()
        _var_var_3 = self.get_effective_ratio(base_window, model_name)
        _var_var_4 = self.get_danger_ratio(base_window, model_name)
        return TokenBudgetState(enabled=True, model_name=model_name, base_window=base_window, effective_ratio=_var_var_3, context_usage_ratio=self._get_preserved_context_usage_ratio(prior_state), last_response_tokens=self._get_preserved_last_response_tokens(prior_state), danger_ratio=_var_var_4, reminder_stage=self._get_preserved_reminder_stage(prior_state))