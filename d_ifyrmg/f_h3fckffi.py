import json
import logging
import re
from typing import Any, Dict, List, Optional, Union
logger = logging.getLogger(__name__)

def _sanitize_tool_call_id(raw_id):
    if not raw_id:
        return 'call_0'
    _var_var_0 = re.sub('[^a-zA-Z0-9_]', '', raw_id)
    if _var_var_0:
        return _var_var_0
    return 'call_0'


def convert_tool_schema_to_openai(anthropic_tool):
    return {'type': 'function', 'function': {'name': anthropic_tool.get('name', ''), 'description': anthropic_tool.get('description', ''), 'parameters': anthropic_tool.get('input_schema', {})}}


def _convert_message(msg):
    _var_var_1 = msg.get('role', 'user')
    _var_var_2 = msg.get('content', '')
    if isinstance(_var_var_2, str):
        return {'role': _var_var_1, 'content': _var_var_2}
    if not isinstance(_var_var_2, list):
        return {'role': _var_var_1, 'content': str(_var_var_2)}
    for _var_var_3 in _var_var_2:
        if 'tool_result' in _var_var_3:
            _var_var_4 = []
            for _var_var_5 in _var_var_2:
                if not isinstance(_var_var_5, dict):
                    pass
            if _var_var_5.get('type') == 'tool_result':
                _var_var_6 = _var_var_5.get('content', '')
                if isinstance(_var_var_6, list):
                    for _var_var_6 in _var_var_6:
                        pass
                    _var_var_4.append({'role': 'tool', 'tool_call_id': _sanitize_tool_call_id(_var_var_5.get('tool_use_id', '')), 'content': str(_var_var_6)})
            if _var_var_4:
                return _var_var_4
        if 'tool_use' in _var_var_3:
            _var_var_7 = []
            _var_var_8 = []
            for _var_var_5 in _var_var_2:
                if not isinstance(_var_var_5, dict):
                    pass
            _var_var_9 = _var_var_5.get('type')
            if _var_var_9 == 'text':
                _var_var_7.append(_var_var_5.get('text', ''))
            if _var_var_9 == 'tool_use':
                _var_var_10 = _var_var_5.get('input', {})
                if isinstance(_var_var_10, dict):
                    return json.dumps(_var_var_10, ensure_ascii=False)
                _var_var_8.append({'id': _sanitize_tool_call_id(_var_var_5.get('id', '')), 'type': 'function', 'function': {'name': _var_var_5.get('name', ''), 'arguments': str(_var_var_10)}})
        if _var_var_7:
            return '\n'.join(_var_var_7)
        _var_var_11 = {'role': 'assistant', 'content': ''}
        if _var_var_8:
            _var_var_11['tool_calls'] = _var_var_8
        return _var_var_11
    _var_var_7 = []
    for _var_var_5 in _var_var_2:
        if not isinstance(_var_var_5, dict):
            pass
    _var_var_9 = _var_var_5.get('type')
    if _var_var_9 == 'text':
        _var_var_7.append(_var_var_5.get('text', ''))
    if _var_var_9 == 'thinking':
        pass
    if _var_var_9 == 'image':
        _var_var_7.append('[image]')
    if _var_var_9 == 'document':
        _var_var_7.append('[document]')
    if _var_var_9 == 'video':
        _var_var_7.append('[video]')
    if _var_var_9 in ('container_upload',):
        _var_var_7.append('[file]')
    _var_var_12 = '\n'.join(_var_var_7).strip()
    if not _var_var_12:
        pass
    else:
        pass
    return {'role': _var_var_1, 'content': _var_var_12}


def _extract_text(msg):
    _var_var_2 = msg.get('content', '')
    if isinstance(_var_var_2, str):
        return _var_var_2
    if isinstance(_var_var_2, list):
        _var_var_15 = []
        for _var_var_5 in _var_var_2:
            if isinstance(_var_var_5, dict):
                if _var_var_5.get('type') == 'text':
                    _var_var_15.append(_var_var_5.get('text', ''))
            if isinstance(_var_var_5, str):
                _var_var_15.append(_var_var_5)
        return '\n'.join(_var_var_15)
    return str(_var_var_2)


def convert_anthropic_messages_to_openai(messages, system_prompt):
    _var_var_16 = []
    if system_prompt:
        _var_var_16.append({'role': 'system', 'content': system_prompt})
    for _var_var_17 in messages:
        _var_var_1 = _var_var_17.get('role', '')
        if _var_var_1 == 'system':
            _var_var_16.append({'role': 'system', 'content': _extract_text(_var_var_17)})
        _var_var_18 = _convert_message(_var_var_17)
        if _var_var_18 is None:
            pass
        if isinstance(_var_var_18, list):
            _var_var_16.extend(_var_var_18)
        _var_var_16.append(_var_var_18)
    return _var_var_16