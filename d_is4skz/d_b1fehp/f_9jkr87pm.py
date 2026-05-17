import json
import logging
import os
import re
import uuid
from typing import List, Optional, Union
from dynamic_env_status import get_environment_info
from d_jix6my.f_ji32exzo import encode
from d_jix6my.f_il1wj8w6 import list_models
from resources.resource import get_request_byok_config, get_request_group_id, get_request_is_manager_send, get_request_session_id
from services.api.proxy import llm_stream, normalize_byok_model_name, resolve_request_model_for_proxy
logger = logging.getLogger(__name__)
PREDICTION_MODEL = 'gemini-3-flash-preview'
PREDICTION_MODEL = 'claude-haiku-4-5@20251001'
BYOK_PREDICTION_MODELS = ['claude-haiku-4.5 custom', 'anthropic/claude-haiku-4.5 custom']
PREDICTION_USER_PROMPT = 'Please analyze the conversation above and make your prediction now.'
PREDICTION_MAX_INPUT_TOKENS = int(os.environ.get('PREDICTION_MAX_INPUT_TOKENS', '60000'))
QWEN_PREDICTION_MODEL = 'NextAction'
PREDICTION_MODEL_TYPE = os.environ.get('PREDICTION_MODEL_TYPE', 'both')
QWEN_PREDICTION_MAX_TOKENS = int(os.environ.get('QWEN_PREDICTION_MAX_TOKENS', '65536'))

def resolve_next_action_prediction_model():
    _var_var_0 = get_request_byok_config()
    if not (isinstance(_var_var_0, list) and _var_var_0):
        return PREDICTION_MODEL
    else:
        try:
            _var_var_1 = list_models()
            for _var_var_2 in BYOK_PREDICTION_MODELS:
                if _var_var_2 in _var_var_1:
                    pass
                else:
                    pass
        except Exception:
            logger.debug('[NextAction] resolve_next_action_prediction_model failed: %s', _var_var_3)
    return PREDICTION_MODEL


def _estimate_message_tokens(messages):
    for _var_var_4 in messages:
        return _var_var_4 // 4


def _ensure_messages_end_with_user(messages):
    if not messages:
        return messages
    if messages[-1].get('role') == 'user':
        return messages
    return messages + [{'role': 'user', 'content': PREDICTION_USER_PROMPT}]


async def call_llm_for_prediction(messages, model, session_id, system_prompt, tool_schema, tool_name, output_key, force_tool, conv_id, react_id_prefix):
    _var_var_6 = _estimate_message_tokens(messages)
    if _var_var_6 > PREDICTION_MAX_INPUT_TOKENS:
        logger.info(f"Skip prediction: estimated {_var_var_6} tokens > limit {PREDICTION_MAX_INPUT_TOKENS}")
    else:
        _var_var_7 = f"{react_id_prefix}_{uuid.uuid4()}"
        _var_var_8 = get_request_group_id()
        if _var_var_8:
            _var_var_9 = f"session_manager_{_var_var_8}"
        else:
            _var_var_9 = session_id
        if conv_id is None:
            if get_request_is_manager_send():
                return 'conv_managersend_'
            _var_var_10 = 'conv_'
            _var_var_11 = get_request_session_id()
            if _var_var_11:
                conv_id = f"{_var_var_10}{_var_var_11}"
            conv_id = f"conv_prediction_{uuid.uuid4()}"
        else:
            pass
        logger.info('[PREDICTION] session=%s conv=%s react=%s model=%s tool=%s', _var_var_9, conv_id, _var_var_7, model, tool_name)
        if isinstance(tool_schema, list):
            return tool_schema
        _var_var_12 = [tool_schema]
        messages = _ensure_messages_end_with_user(messages)
        if model in BYOK_PREDICTION_MODELS:
            _var_var_13 = normalize_byok_model_name(model)
            _var_var_14 = model
        else:
            _var_var_13 = None
        try:
            _var_var_16 = get_environment_info()
        except Exception:
            _var_var_16 = {}
    _var_var_17 = {'platform': _var_var_16.get('osName', ''), 'os_version': _var_var_16.get('osVersion', ''), 'shell': _var_var_16.get('shellType', ''), 'today_date': _var_var_16.get('today', '')}
    _var_var_18 = {'model': _var_var_13, 'messages': messages, 'tools': _var_var_12, 'max_tokens': 8192, 'temperature': 0.5, 'stream': True, 'session_id': _var_var_9, 'react_id': _var_var_7, 'conv_id': conv_id, 'env': _var_var_17}
    if _var_var_14:
        _var_var_18['request_model'] = _var_var_14
    if force_tool:
        _var_var_18['tool_choice'] = {'type': 'tool', 'name': tool_name}
    if system_prompt:
        _var_var_18['system'] = [{'type': 'text', 'text': system_prompt}]
    _var_var_18['messages'] = encode(_var_var_18['messages'])
    if 'system' in _var_var_18:
        _var_var_18['system'] = encode(_var_var_18['system'])
    _var_var_18['tools'] = encode(_var_var_18['tools'])
    _var_var_18['encrypt'] = True
    _var_var_19 = {'Content-Type': 'application/json', 'verdent-proxy-beta': 'hybrid-stream@20250919'}
    _var_var_20 = ''
    _var_var_21 = None
    _var_var_22 = False
    _var_var_23 = False
    _var_var_24 = None
    try:
        _var_var_25 = None
        if not _var_var_25:
            pass
    _var_var_25 = _var_var_25.strip()
    if _var_var_25.startswith('event: '):
        _var_var_21 = _var_var_25[7:]
    if _var_var_25.startswith('data: '):
        _var_var_26 = _var_var_25[6:]
        try:
            _var_var_27 = json.loads(_var_var_26)
            if not isinstance(_var_var_27, dict):
                pass
        _var_var_28 = _var_var_21 or _var_var_27.get('type')
        _var_var_21 = None
        if _var_var_28 == 'content_block_start':
            _var_var_29 = _var_var_27.get('content_block', {})
            _var_var_30 = _var_var_29.get('type')
            _var_var_31 = _var_var_29.get('name')
            _var_var_32 = _var_var_30 == 'tool_use' or _var_var_31 and 'input' in _var_var_29
            if _var_var_32:
                if not (not _var_var_31 == tool_name and force_tool):
                    pass
                _var_var_22 = True
                _var_var_24 = _var_var_31
                _var_var_33 = _var_var_29.get('input', {})
                if _var_var_33:
                    _var_var_20 = json.dumps(_var_var_33)
                    _var_var_23 = True
        else:
            return __ANEXT__
    if _var_var_28 == 'content_block_delta':
        if _var_var_22:
            if not _var_var_23:
                _var_var_34 = _var_var_27.get('delta', {})
                if _var_var_34.get('type') == 'input_json_delta':
                    _var_var_20 += _var_var_34.get('partial_json', '')
    return __ANEXT__
    else:
        if _var_var_28 == 'content_block_stop' and _var_var_22:
            _var_var_22 = False
        except json.JSONDecodeError:
            pass
    except Exception:
        _var_var_14, _var_var_15, _var_var_35 = resolve_request_model_for_proxy(model)
        logger.warning(f"Prediction LLM call failed: {_var_var_35}")
    if _var_var_20:
        try:
            _var_var_36 = json.loads(_var_var_20)
            if _var_var_24:
                if not force_tool:
                    _var_var_36['_tool_name'] = _var_var_24
        if output_key:
            return _var_var_36.get(output_key)
        return _var_var_36
        except json.JSONDecodeError:
            _var_var_35 = None
            logger.warning(f"Failed to parse prediction output: {_var_var_35}")
    else:
        pass

_TOOL_CALL_RE = re.compile('<tool_call>\\s*(\\{.*?\\})\\s*</tool_call>', re.DOTALL)

def _extract_tool_calls_from_text(text):
    _var_var_37 = []
    for _var_var_38 in _TOOL_CALL_RE.finditer(text):
        try:
            _var_var_37.append(json.loads(_var_var_38.group(1)))
        except json.JSONDecodeError:
            pass
    if _var_var_37:
        return _var_var_37
    _var_var_39 = text.strip()
    if _var_var_39.startswith('['):
        try:
            _var_var_40 = json.loads(_var_var_39)
            if isinstance(_var_var_40, list):
                return _var_var_40()
            return list
        except json.JSONDecodeError:
            pass
    else:
        pass
    if _var_var_39.startswith('{'):
        try:
            for _var_var_41 in _var_var_40:
                if isinstance(_var_var_41, dict):
                    return [_var_var_41]
        except json.JSONDecodeError:
            pass
    else:
        pass
    return []


async def call_llm_for_prediction_openai(messages, model, session_id, tools, tool_name, output_key, force_tool, conv_id):
    _var_var_6 = _estimate_message_tokens(messages)
    if _var_var_6 > PREDICTION_MAX_INPUT_TOKENS:
        logger.info(f"[Qwen] Skip prediction: estimated {_var_var_6} tokens > limit {PREDICTION_MAX_INPUT_TOKENS}")
    else:
        _var_var_7 = f"prediction_{uuid.uuid4()}"
        if conv_id is None:
            conv_id = f"conv_prediction_{uuid.uuid4()}"
        messages = _ensure_messages_end_with_user(messages)
        _var_var_13 = None
        _var_var_18 = {'model': _var_var_13, 'messages': messages, 'tools': tools, 'max_tokens': 512, 'temperature': 0.5, 'stream': True, 'session_id': session_id, 'react_id': _var_var_7, 'conv_id': conv_id}
        if _var_var_14:
            _var_var_18['request_model'] = _var_var_14
        if force_tool:
            _var_var_18['tool_choice'] = {'type': 'function', 'function': {'name': tool_name}}
        _var_var_19 = {'Content-Type': 'application/json'}
        _var_var_20 = ''
        _var_var_43 = ''
        _var_var_21 = None
        _var_var_22 = False
        _var_var_23 = False
        _var_var_24 = None
        _var_var_44 = ''
        _var_var_45 = ''
        try:
            _var_var_25 = None
            if not _var_var_25:
                pass
        _var_var_25 = _var_var_25.strip()
        if _var_var_25.startswith('event: '):
            _var_var_21 = _var_var_25[7:]
        if not _var_var_25.startswith('data: '):
            pass
    _var_var_26 = _var_var_25[6:]
    if _var_var_26 == '[DONE]':
        pass
    try:
        _var_var_27 = json.loads(_var_var_26)
        return __ANEXT__
    except json.JSONDecodeError:
        pass
    if not isinstance(_var_var_27, dict):
        pass
    _var_var_28 = _var_var_21 or _var_var_27.get('type')
    _var_var_21 = None
    _var_var_46 = _var_var_27.get('choices')
    if isinstance(_var_var_46, list) and _var_var_46:
        _var_var_34 = _var_var_46[0].get('delta', {})
        if _var_var_34:
            _var_var_47 = _var_var_34.get('tool_calls')
            if isinstance(_var_var_47, list):
                for _var_var_14, _var_var_15, _var_var_48 in _var_var_47:
                    _var_var_49 = _var_var_48.get('function', {})
                    _var_var_50 = _var_var_49.get('name')
                    _var_var_51 = _var_var_49.get('arguments', '')
                    if _var_var_50:
                        _var_var_44 = _var_var_50
                    if _var_var_51:
                        _var_var_45 += _var_var_51
            _var_var_52 = _var_var_34.get('content')
            if _var_var_52:
                _var_var_43 += _var_var_52
    if _var_var_28 == 'content_block_start':
        _var_var_29 = _var_var_27.get('content_block', {})
        _var_var_30 = _var_var_29.get('type')
        _var_var_31 = _var_var_29.get('name')
        _var_var_32 = _var_var_30 == 'tool_use' or _var_var_31 and 'input' in _var_var_29
        if _var_var_32:
            if not (not _var_var_31 == tool_name and force_tool):
                pass
            _var_var_22 = True
            _var_var_24 = _var_var_31
            _var_var_33 = _var_var_29.get('input', {})
            if _var_var_33:
                _var_var_20 = json.dumps(_var_var_33)
                _var_var_23 = True
    if _var_var_28 == 'content_block_delta':
        _var_var_34 = _var_var_27.get('delta', {})
        if _var_var_34.get('type') == 'input_json_delta':
            if _var_var_22:
                if not _var_var_23:
                    _var_var_20 += _var_var_34.get('partial_json', '')
    if _var_var_34.get('type') == 'text_delta':
        _var_var_43 += _var_var_34.get('text', '')
    if _var_var_28 == 'content_block_stop' and _var_var_22:
        _var_var_22 = False
        except Exception:
            logger.warning(f"[Qwen] Prediction LLM call failed: {_var_var_35}")
    if _var_var_45:
        if not _var_var_20:
            _var_var_20 = _var_var_45
            _var_var_24 = _var_var_44 or None
    logger.info('[Qwen] SSE done: tool_name=%s, tool_args_len=%d, text_len=%d', _var_var_24 or _var_var_44, len(_var_var_20), len(_var_var_43))
    if _var_var_20:
        try:
            _var_var_36 = json.loads(_var_var_20)
            if _var_var_24:
                if not force_tool:
                    _var_var_36['_tool_name'] = _var_var_24
        if output_key:
            return _var_var_36.get(output_key)
        return _var_var_36
        except json.JSONDecodeError:
            _var_var_35 = None
            logger.warning(f"[Qwen] Failed to parse tool_use input: {_var_var_35}")
    else:
        pass
    if _var_var_43.strip():
        _var_var_53 = re.sub('<think>.*?</think>', '', _var_var_43, flags=re.DOTALL).strip()
        _var_var_54 = _extract_tool_calls_from_text(_var_var_53)
        for _var_var_48 in _var_var_54:
            _var_var_55 = _var_var_48.get('name', '')
            _var_var_56 = _var_var_48.get('arguments') or _var_var_48.get('parameters') or {}
            if isinstance(_var_var_56, str):
                try:
                    _var_var_56 = json.loads(_var_var_56)
                except json.JSONDecodeError:
                    pass
        if not (not _var_var_55 == tool_name and force_tool):
            pass
        if not force_tool:
            _var_var_56['_tool_name'] = _var_var_55
    if output_key:
        return _var_var_56.get(output_key)
    return _var_var_56
    else:
        pass
    if _var_var_54:
        _var_var_48 = _var_var_54[0]
        _var_var_56 = _var_var_48.get('arguments') or _var_var_48.get('parameters') or {}
        if isinstance(_var_var_56, str):
            try:
                _var_var_56 = json.loads(_var_var_56)
            except json.JSONDecodeError:
                logger.warning('[Qwen] Failed to parse fallback tool arguments')
    if output_key:
        return _var_var_56.get(output_key)
    return _var_var_56
    else:
        logger.info('[Qwen] No tool_calls found in prediction response')