import asyncio
import logging
import os
from typing import Any, Callable, List, Optional
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest, LlmResponse
from google.genai import types
from performance import before_model_performance_callback
from d_ifyrmg.f_le9ff45t import create_concurrent_edit_callback
from d_k81eg9.f_mgyxlsrd import memory_query_result_injection_callback
logger = logging.getLogger(__name__)
SUBMIT_CODE_REVIEW_NOTIFICATION = "<system-notification>\n[MANDATORY ACTION REQUIRED]\nYou MUST now call the `submit_code_review` tool with the following parameters:\n\n**Parameters:**\n- `findings` (list, required): Array of finding objects, each containing:\n  - `title` (string, required): max 80 chars, imperative style\n  - `body` (string, required): Markdown explaining why this is a problem; cite files/lines/functions. Do NOT use markdown code blocks.\n  - `confidence_score` (float, required): 0.0-1.0\n  - `priority` (int, optional): 0-3 (0=P0/critical)\n  - `code_location` (object, required):\n    - `absolute_file_path` (string, required): File path\n    - `line_range` (object, required): {start: int, end: int}\n- `overall_correctness` (string, required): 'patch is correct' or 'patch is incorrect'\n- `overall_explanation` (string, required): 1-3 sentence explanation justifying the verdict\n- `overall_confidence_score` (float, required): 0.0-1.0\n- `pending` (bool, optional): Default true. Set to false ONLY if the user explicitly requested auto-fix.\n\n**Rules:**\n- code_location must overlap with the diff\n- Line ranges should be as short as possible (avoid >5-10 lines)\n- Do NOT skip this step. Call `submit_code_review` immediately.\n- You must follow the user language when writing overall_explanation, title and markdown body. Use the same natural language (English, Chinese, Japanese, etc.) as the user's latest message for all reasoning and responses.\n- Set `pending=false` ONLY when the user explicitly asks for automatic fixing of issues.\n</system-notification>"

def submit_code_review_notification_injection_callback(callback_context, llm_request):
    try:
        if not callback_context.state.get('_pending_submit_code_review_notification'):
            pass
        else:
            pass
        callback_context.state['_pending_submit_code_review_notification'] = False
        _var_var_0 = types.Content(role='user', parts=[types.Part(text=SUBMIT_CODE_REVIEW_NOTIFICATION)])
        if llm_request.contents is None:
            llm_request.contents = []
        llm_request.contents.append(_var_var_0)
        logger.info('Injected submit_code_review system-notification as user message')
    except Exception:
        _var_var_1 = None
        logger.warning(f"Error in submit_code_review_notification_injection_callback: {_var_var_1}")


def pre_turn_notification_injection_callback(callback_context, llm_request):
    try:
        from resources.resource import get_request_session_state
        _var_var_3 = get_request_session_state() or {}
        if _var_var_3.get('_is_confirmation_response'):
            callback_context.state['_pending_pre_turn_notification'] = ''
            logger.info('[PreTurnInject] Cleared pending notification: confirmation response turn')
        else:
            _var_var_4 = callback_context.state.get('_pending_pre_turn_notification')
            if not _var_var_4:
                pass
            else:
                pass
            callback_context.state['_pending_pre_turn_notification'] = ''
            _var_var_0 = types.Content(role='user', parts=[types.Part(text=_var_var_4)])
            if llm_request.contents is None:
                llm_request.contents = []
            llm_request.contents.append(_var_var_0)
            logger.info('[PreTurnInject] Injected notification as user message: %.100s', _var_var_4.replace('\n', ' ')[:100])
    except Exception:
        _var_var_1 = None
        logger.warning(f"Error in pre_turn_notification_injection_callback: {_var_var_1}")


def _is_think_level_5_supported_model(model_name):
    if not model_name:
        return False
    _var_var_5 = model_name.lower()
    return _var_var_5.startswith('gpt-5.2') or _var_var_5.startswith('gpt-5.3') or _var_var_5.startswith('gpt-5.4') or _var_var_5 == 'gpt-5.1-codex-max' or _var_var_5 == 'claude-opus-4-7'


def adjust_model_input_callback(callback_context, llm_request):
    try:
        _var_var_6 = callback_context.state.get('think_level', 0)
        _var_var_7 = getattr(llm_request, 'model', '').lower()
        if 'gemini-2.5-pro' in _var_var_7:
            llm_request.config.thinking_config = types.ThinkingConfig(include_thoughts=True, thinking_budget=-1)
            logger.debug('Applied Gemini thinking config: budget=-1')
        else:
            if _var_var_6 == 1:
                llm_request.config.thinking_config = types.ThinkingConfig(include_thoughts=True, thinking_budget=4000)
            else:
                if _var_var_6 == 2:
                    llm_request.config.thinking_config = types.ThinkingConfig(include_thoughts=True, thinking_budget=10000)
                else:
                    if _var_var_6 == 3:
                        llm_request.config.thinking_config = types.ThinkingConfig(include_thoughts=True, thinking_budget=20000)
                    else:
                        if _var_var_6 == 4:
                            llm_request.config.thinking_config = types.ThinkingConfig(include_thoughts=True, thinking_budget=31999)
                        else:
                            if _var_var_6 == 5:
                                if _is_think_level_5_supported_model(_var_var_7):
                                    llm_request.config.thinking_config = types.ThinkingConfig(include_thoughts=True, thinking_budget=32000)
                                    logger.debug(f"Applied thinkLevel 5 config for {_var_var_7}: budget=32000")
                                else:
                                    llm_request.config.thinking_config = types.ThinkingConfig(include_thoughts=True, thinking_budget=31999)
                                    logger.warning(f"thinkLevel 5 not supported for model {_var_var_7}, falling back to thinkLevel 4 (budget=31999)")
    except Exception:
        _var_var_1 = None
        logger.warning(f"adjust_model_input_callback error: {_var_var_1}")

import re

def _filter_system_notification(text):
    _var_var_8 = ['<system-notification>.*?</system-notification>', '<verdent-env>.*?</verdent-env>']
    _var_var_9 = text
    for _var_var_10 in _var_var_8:
        _var_var_9 = re.sub(_var_var_10, '', _var_var_9, flags=re.DOTALL)
    return _var_var_9.strip()


def _convert_contents_to_messages(contents):
    _var_var_11 = []
    for _var_var_12 in contents:
        if _var_var_12.role:
            return _var_var_12.role
        _var_var_13 = 'user'
        _var_var_14 = []
        for _var_var_15 in _var_var_12.parts:
            if hasattr(_var_var_15, 'text'):
                if _var_var_15.text:
                    _var_var_16 = _filter_system_notification(_var_var_15.text)
                    if _var_var_16:
                        _var_var_14.append({'type': 'text', 'text': _var_var_16})
        if _var_var_14:
            _var_var_11.append({'role': _var_var_13, 'content': _var_var_14})
    return _var_var_11


def create_pre_turn_prediction_callback(enabled, mode):
    if not enabled:
        pass
    else:
        pass
    def pre_turn_prediction_callback(callback_context, llm_request):
        from d_is4skz.d_b1fehp.f_sdwjtadc import PreTurnPredictionMode, get_pre_turn_prediction_manager
        try:
            from resources.resource import get_request_session_state
            _var_var_3 = get_request_session_state() or {}
            if not _var_var_3.get('_is_user_prompt'):
                logger.info('[PreTurnPrediction] Skipped: not a user prompt turn')
            else:
                pass
            _var_var_20 = getattr(callback_context, 'invocation_id', '') or ''
            _var_var_21 = callback_context.state.get('_pre_turn_invocation_id', '')
            if _var_var_20:
                if _var_var_20 != _var_var_21:
                    callback_context.state['_pre_turn_prediction_started'] = None
                    callback_context.state['_pre_turn_injected'] = None
                    callback_context.state['_pre_turn_result'] = {}
                    callback_context.state['_pending_pre_turn_notification'] = None
            if callback_context.state.get('_pre_turn_prediction_started'):
                pass
            else:
                if callback_context.state.get('mode') == 'manager':
                    pass
                else:
                    _var_var_22 = getattr(callback_context, 'session_id', None) or callback_context.state.get('start_session_id') or callback_context.state.get('conversation_id') or callback_context.state.get('session_id') or ''
                    _var_var_20 = getattr(callback_context, 'invocation_id', '') or ''
                    if not (_var_var_22 and _var_var_20):
                        pass
                    else:
                        callback_context.state['_pre_turn_invocation_id'] = _var_var_20
                        _var_var_23 = llm_request.contents or []
                        _var_var_11 = _convert_contents_to_messages(_var_var_23)
                        if not _var_var_11:
                            pass
                        else:
                            pass
                        if mode == 'fork_context':
                            return PreTurnPredictionMode.FORK_CONTEXT
                        else:
                            pass
                        _var_var_24 = PreTurnPredictionMode.CUSTOM_TOOL
                        from d_is4skz.d_b1fehp.f_fdsdr6uw import format_skills_for_prompt, get_skill_candidates
                        _var_var_27 = get_skill_candidates()
                        _var_var_28 = format_skills_for_prompt(_var_var_27)
                        _var_var_29 = {'context_usage_ratio': callback_context.state.get('_context_usage_ratio', 0), 'message_count': len(_var_var_11)}
                        _var_var_30 = get_pre_turn_prediction_manager()
                        asyncio.create_task(_var_var_30.ensure_prediction_started(session_id=_var_var_22, invocation_id=_var_var_20, messages=_var_var_11, system_prompt=None, tools=None, mode=_var_var_24, available_skills=_var_var_28, context_stats=_var_var_29))
                        callback_context.state['_pre_turn_prediction_started'] = True
                        logger.debug(f"Pre-turn prediction started: session={_var_var_22[:8]}, mode={mode}")
        except Exception:
            _var_var_1 = None
            logger.warning(f"Error in pre_turn_prediction_callback: {_var_var_1}")
    _var_var_17 = pre_turn_prediction_callback
    return _var_var_17


def force_silent_callback(callback_context, llm_request):
    try:
        if not callback_context.state.get('_force_silent'):
            pass
        else:
            pass
        callback_context.state['_force_silent'] = False
        logger.info('[FORCE_SILENT] Skipping LLM call for user-initiated notification')
        return LlmResponse(content=types.Content(role='model', parts=[types.Part(text='(silent)')]), turn_complete=True)
    except Exception:
        _var_var_1 = None
        logger.warning(f"Error in force_silent_callback: {_var_var_1}")


def get_before_model_callbacks(existing_callback, session_service, settings):
    _var_var_31 = []
    if force_silent_callback not in _var_var_31:
        _var_var_31.append(force_silent_callback)
    if before_model_performance_callback not in _var_var_31:
        _var_var_31.append(before_model_performance_callback)
    from resources.resource import get_request_system_info
    _var_var_33 = get_request_system_info()
    _var_var_34 = _var_var_33.get('pre_turn_prediction_enabled', False)
    if _var_var_34:
        from d_jix6my.f_il1wj8w6 import is_gpt_variant
        from resources.resource import get_request_session_state
        _var_var_36 = get_request_session_state() or {}
        _var_var_37 = _var_var_36.get('agent_model') or os.getenv('AGENT_MODEL', '')
        if _var_var_37:
            if is_gpt_variant(_var_var_37):
                _var_var_34 = False
                logger.info('Pre-turn prediction disabled for GPT model: %s', _var_var_37)
    _var_var_38 = _var_var_33.get('pre_turn_prediction_mode', 'custom_tool')
    _var_var_39 = create_pre_turn_prediction_callback(enabled=_var_var_34, mode=_var_var_38)
    if _var_var_39:
        if _var_var_39 not in _var_var_31:
            _var_var_31.append(_var_var_39)
            logger.info(f"Added pre-turn prediction callback (mode={_var_var_38})")
    _var_var_40 = getattr(settings, 'ab_params', {}) or {}
    if existing_callback is not None:
        if isinstance(existing_callback, list):
            for _var_var_41 in existing_callback:
                if callable(_var_var_41):
                    if _var_var_41 not in _var_var_31:
                        _var_var_31.append(_var_var_41)
                if not callable(_var_var_41):
                    logger.warning(f"Ignoring non-callable in existing callbacks: {type(_var_var_41)}")
    if callable(existing_callback):
        if existing_callback not in _var_var_31:
            _var_var_31.append(existing_callback)
    else:
        if not callable(existing_callback):
            logger.warning(f"Ignoring non-callable existing before_model_callback: {type(existing_callback)}")
    _var_var_42 = _var_var_40.get('enable_concurrent_edit_detection', True)
    _var_var_43 = create_concurrent_edit_callback(session_service=session_service, enabled=_var_var_42)
    if _var_var_43:
        if _var_var_43 not in _var_var_31:
            _var_var_31.append(_var_var_43)
            logger.info('Added concurrent edit conflict detection callback')
    if submit_code_review_notification_injection_callback not in _var_var_31:
        _var_var_31.append(submit_code_review_notification_injection_callback)
        logger.debug('Added submit_code_review notification injection callback')
    if pre_turn_notification_injection_callback not in _var_var_31:
        _var_var_31.append(pre_turn_notification_injection_callback)
        logger.debug('Added pre-turn notification injection callback')
    if memory_query_result_injection_callback not in _var_var_31:
        _var_var_31.append(memory_query_result_injection_callback)
        logger.debug('Added memory query result injection callback')
    if adjust_model_input_callback not in _var_var_31:
        _var_var_31.append(adjust_model_input_callback)
    logger.info(f"Created before_model_callbacks list with {len(_var_var_31)} callbacks")
    return _var_var_31