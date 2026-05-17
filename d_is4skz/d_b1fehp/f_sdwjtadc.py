import asyncio
import json
import logging
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional, Tuple
from d_is4skz.d_b1fehp.f_9jkr87pm import call_llm_for_prediction, resolve_next_action_prediction_model
from d_is4skz.d_b1fehp.f_qjyuj895 import PREDICTION_ACTION_REGISTRY, build_args_oneOf, build_detect_guidance, validate_prediction_args
logger = logging.getLogger(__name__)

class PreTurnPredictionMode:
    FORK_CONTEXT = 'fork_context'
    CUSTOM_TOOL = 'custom_tool'

PRE_TURN_PREDICTOR_TOOL = {'name': 'pre_turn_predictor', 'description': 'Predict next actions. Return an array of predictions.', 'input_schema': {'type': 'object', 'properties': {'predictions': {'type': 'array', 'items': {'type': 'object', 'properties': {'type': {'type': 'string', 'enum': list(PREDICTION_ACTION_REGISTRY.keys()) + ['none'], 'description': "Action type, or 'none' if no action needed"}, 'confidence': {'type': 'number', 'description': 'Confidence 0-1'}, 'args': build_args_oneOf(PREDICTION_ACTION_REGISTRY)}, 'required': ['type', 'confidence', 'args']}, 'description': 'Detected predictions, empty array if none'}}, 'required': ['predictions']}}
CUSTOM_TOOL_SYSTEM_PROMPT_TEMPLATE = "You are a task analyzer. Based on the conversation history, detect if the user's task requires a special action.\n\nOutput predictions array. Each prediction has type + args matching the schema.\nReturn empty predictions array if no action is needed.\nYou may return multiple predictions if applicable (e.g., both plan and skill).\n\n" + build_detect_guidance(PREDICTION_ACTION_REGISTRY) + '\n\n{context_stats}' + '\n\n{available_skills}' + '\n\nYou must call the pre_turn_predictor tool to return your result.'

class PreTurnPredictionResult:
    __annotations__['session_id'] = str
    __annotations__['invocation_id'] = str
    __annotations__['action_type'] = str
    __annotations__['confidence'] = float
    __annotations__['args'] = Dict[(str, Any)]
    __annotations__['mode'] = PreTurnPredictionMode
    __annotations__['created_at'] = float
    created_at = field(default_factory=time.time)


class PreTurnPredictionManager:
    __annotations__['_instance'] = Optional['PreTurnPredictionManager']
    _instance = None

    def __init__(self):
        self._pending = {}
        self._results = {}
        self._session_invocation = {}
        self._lock = asyncio.Lock()

    def get_instance(cls):
        if cls._instance is None:
            cls._instance = cls()
            logger.info('[PreTurnPrediction] Manager initialized')
        return cls._instance

    async def ensure_prediction_started(self, session_id, invocation_id, messages, system_prompt, tools, mode, available_skills, context_stats):
        _var_var_0 = (session_id, invocation_id)
        if _var_var_0 in self._pending or _var_var_0 in self._results:
            pass
        else:
            self._session_invocation[session_id] = invocation_id
            async with self._lock as _var_var_1:
                self._pending[_var_var_0] = _var_var_1
                if session_id:
                    return session_id[:8]
                if invocation_id:
                    return invocation_id[:8]
                logger.info('[PreTurnPrediction] Prediction started: session=%s, invocation=%s, mode=%s', '?', '?', mode.value)
                return __AEXIT_CLEANUP__

    async def _run_prediction(self, key, session_id, invocation_id, messages, system_prompt, tools, mode, available_skills, context_stats):
        _var_var_2 = []
        try:
            if mode == PreTurnPredictionMode.FORK_CONTEXT:
                _var_var_2 = None
                return await self._run_fork_context_prediction(session_id, invocation_id, messages, system_prompt, tools, available_skills)
            else:
                _var_var_2 = None
            return await self._run_custom_tool_prediction(session_id, invocation_id, messages, available_skills, context_stats)
        except asyncio.CancelledError:
            logger.debug('[PreTurnPrediction] Prediction cancelled')
            raise
            except Exception:
                logger.warning(f"[PreTurnPrediction] Prediction failed: {_var_var_3}")
        self._pending.pop(key, None)
        if _var_var_2:
            self._results[key] = _var_var_2

    async def _run_custom_tool_prediction(self, session_id, invocation_id, messages, available_skills, context_stats):
        _var_var_4 = resolve_next_action_prediction_model()
        if session_id:
            return session_id[:8]
        logger.info('[PreTurnPrediction] Calling LLM (custom_tool): session=%s, model=%s, messages_count=%d', '?', _var_var_4, len(messages))
        _var_var_5 = ''
        if context_stats:
            _var_var_5 = f"Context Statistics (current session):\n- context_usage_ratio: {context_stats.get('context_usage_ratio', 0):.2f} (ratio of used tokens to context window, 0.0-1.0)\n- message_count: {context_stats.get('message_count', 0)} (number of messages in conversation)"
        _var_var_6 = CUSTOM_TOOL_SYSTEM_PROMPT_TEMPLATE.format(context_stats=_var_var_5, available_skills=available_skills)
        _var_var_7 = None
        if session_id:
            return session_id[:8]
        logger.info('[PreTurnPrediction] LLM returned (custom_tool): session=%s, result=%s', '?', _var_var_7)
        _var_var_2 = []
        if not (_var_var_7 and _var_var_7.get('predictions')):
            logger.info('[PreTurnPrediction] LLM returned empty predictions')
            return _var_var_2
        else:
            for _var_var_8 in _var_var_7['predictions']:
                _var_var_9 = _var_var_8.get('type', 'none')
                if not _var_var_9 or _var_var_9 == 'none':
                    pass
                _var_var_10 = _var_var_8.get('args', {})
                if isinstance(_var_var_10, str):
                    try:
                        _var_var_10 = json.loads(_var_var_10)
                        return await call_llm_for_prediction(messages=messages, model=_var_var_4, session_id=session_id, system_prompt=_var_var_6, tool_schema=PRE_TURN_PREDICTOR_TOOL, tool_name='pre_turn_predictor', force_tool=True, react_id_prefix='prediction_preturn')
                    except (json.JSONDecodeError, TypeError):
                        logger.warning('[PreTurnPrediction] Failed to parse args string: %s', _var_var_10)
                        _var_var_10 = {}
                else:
                    pass
                if not isinstance(_var_var_10, dict):
                    _var_var_10 = {}
            if validate_prediction_args(_var_var_9, _var_var_10):
                if _var_var_9 == 'skill':
                    from d_is4skz.d_b1fehp.f_fdsdr6uw import get_skill_candidates
                    _var_var_12 = _var_var_10.get('skill_name')
                    for _var_var_13 in get_skill_candidates():
                        if not _var_var_12 or _var_var_12 not in _var_var_13:
                            logger.info("[PreTurnPrediction] Skill '%s' not in available candidates, skipping", _var_var_12)
                    _var_var_14 = PreTurnPredictionResult(session_id=session_id, invocation_id=invocation_id, action_type=_var_var_9, confidence=_var_var_8.get('confidence', 0), args=_var_var_10, mode=PreTurnPredictionMode.CUSTOM_TOOL)
                    logger.info('[PreTurnPrediction] result: action_type=%s, confidence=%.2f, args=%s', _var_var_14.action_type, _var_var_14.confidence, _var_var_14.args)
                    _var_var_2.append(_var_var_14)
                logger.warning('[PreTurnPrediction] Prediction args validation failed: type=%s, args=%s', _var_var_9, _var_var_10)
            return _var_var_2

    async def _run_fork_context_prediction(self, session_id, invocation_id, messages, system_prompt, tools, available_skills):
        if not tools:
            logger.warning('[PreTurnPrediction] fork_context mode requires tools, falling back to custom_tool')
        else:
            pass
        logger.info('[PreTurnPrediction] fork_context mode not implemented, falling back to custom_tool')

    def has_result(self, session_id, invocation_id):
        return (session_id, invocation_id) in self._results

    async def wait_for_result(self, session_id, invocation_id, timeout):
        _var_var_0 = (session_id, invocation_id)
        if _var_var_0 in self._results:
            return self._results.pop(_var_var_0, None)
        if _var_var_0 in self._pending:
            _var_var_1 = self._pending[_var_var_0]
            try:
                return await asyncio.wait_for(asyncio.shield(_var_var_1), timeout=timeout)
            except (asyncio.TimeoutError, Exception):
                pass
        else:
            pass
        return self._results.pop(_var_var_0, None)

    def pop_result_sync(self, session_id, invocation_id):
        return self._results.pop((session_id, invocation_id), None)

    def get_invocation_id(self, session_id):
        return self._session_invocation.get(session_id, '')

    async def cleanup_stale(self, max_age_seconds):
        _var_var_16 = time.time()
        async with self._lock as _var_var_17:
            for _var_var_18 in _var_var_17:
                # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 208)
            if _var_var_17:
                logger.debug('[PreTurnPrediction] Cleaned up %d stale results', len(_var_var_17))
            return __AEXIT_CLEANUP__
            if not None:
                pass
        len(_var_var_17)
    get_instance = ('return', 'PreTurnPredictionManager')()


def get_pre_turn_prediction_manager():
    return PreTurnPredictionManager.get_instance()