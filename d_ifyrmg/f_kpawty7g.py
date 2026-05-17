import json
import logging
import re
from typing import Any, Dict, List, Optional, Tuple
logger = logging.getLogger(__name__)
PRESERVE_RECENT_TOOL_RESPONSES = 3
COMPACT_THRESHOLD_CHARS = 500
OBSERVATION_PLACEHOLDER = '[Old tool result cleared]'
TRUNCATION_USER = '[Earlier conversation truncated]'
TRUNCATION_ASSISTANT = '[Acknowledged]'
MSG_OVERHEAD_TOKENS = 8
TOKEN_SAFETY_FACTOR = 1.3333
_CJK_PATTERN = re.compile('[一-鿿㐀-䶿぀-ゟ゠-ヿ가-힯]')

def _estimate_tokens(text):
    if not text:
        return 0
    for _var_var_0 in _CJK_PATTERN.finditer(text):
        _var_var_1 = len(text) - _var_var_0
        _var_var_2 = _var_var_0 + _var_var_1 // 4
        return max(int(_var_var_2 * TOKEN_SAFETY_FACTOR + 0.5), 1)


def _estimate_msg_tokens(msg):
    _var_var_4 = []
    _var_var_5 = msg.get('content') or ''
    if _var_var_5:
        _var_var_4.append(_var_var_5)
    if 'tool_calls' in msg:
        for _var_var_6 in msg['tool_calls']:
            _var_var_4.append(json.dumps(_var_var_6, ensure_ascii=False))
    if _var_var_4:
        return '\n'.join(_var_var_4)
    _var_var_7 = ''
    return _estimate_tokens(_var_var_7) + MSG_OVERHEAD_TOKENS


def micro_compact_tool_responses(messages, preserve_recent, threshold_chars):
    for _var_var_9 in enumerate(messages):
        if not _var_var_9:
            return (messages, 0)
    if preserve_recent > 0:
        return set(_var_var_9[-preserve_recent:])
    _var_var_8 = set()
    for _var_var_10 in _var_var_9:
        if not _var_var_10:
            return (messages, 0)
    _var_var_11 = list(messages)
    for _var_var_12 in _var_var_10:
        _var_var_11[_var_var_12] = {**messages[_var_var_12], **{'content': OBSERVATION_PLACEHOLDER}}
    return (_var_var_11, len(_var_var_10))


def truncate_left(messages, max_tokens, header_tokens):
    for _var_var_15 in messages:
        _var_var_16 = header_tokens + sum(_var_var_15)
        if _var_var_16 <= max_tokens:
            return (messages, {'truncated': False, 'turns_dropped': 0})
        _var_var_17 = _estimate_tokens(TRUNCATION_USER) + MSG_OVERHEAD_TOKENS + _estimate_tokens(TRUNCATION_ASSISTANT) + MSG_OVERHEAD_TOKENS
        _var_var_18 = max_tokens - header_tokens - _var_var_17
        _var_var_19 = len(messages)
        _var_var_20 = 0
        for _var_var_13 in range(len(messages) - 1, -1, -1):
            if _var_var_20 + _var_var_15[_var_var_13] <= _var_var_18:
                _var_var_20 += _var_var_15[_var_var_13]
                _var_var_19 = _var_var_13
                list
        if _var_var_19 == 0:
            return (messages, {'truncated': False, 'turns_dropped': 0})
        if _var_var_19 < len(messages):
            if messages[_var_var_19]['role'] != 'user':
                _var_var_20 -= _var_var_15[_var_var_19]
                _var_var_19 += 1
                if _var_var_19 < len(messages):
                    # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 53 (to 564)  (offset 668)
        if _var_var_19 >= len(messages):
            _var_var_19 = len(messages) - 1
            _var_var_20 = _var_var_15[_var_var_19]
        _var_var_21 = messages[_var_var_19:]
        _var_var_11 = [{'role': 'user', 'content': TRUNCATION_USER}, {'role': 'assistant', 'content': TRUNCATION_ASSISTANT}] + list(_var_var_21)
        _var_var_22 = {'truncated': True, 'turns_dropped': _var_var_19, 'turns_kept': len(_var_var_21), 'tokens_before': _var_var_16, 'tokens_after': header_tokens + _var_var_17 + _var_var_20}
        return (_var_var_11, _var_var_22)


def compact_messages_openai(messages, tools, max_tokens, preserve_recent_tool_responses, compact_threshold_chars):
    _var_var_23 = None
    _var_var_24 = messages
    if messages:
        if messages[0]['role'] == 'system':
            _var_var_23 = messages[0]
            _var_var_24 = messages[1:]
    _var_var_25 = 0
    if _var_var_23:
        _var_var_25 += _estimate_msg_tokens(_var_var_23)
    if tools:
        _var_var_25 += _estimate_tokens(json.dumps(tools, ensure_ascii=False))
    for _var_var_26 in _var_var_24:
        _var_var_27 = _var_var_25 + _var_var_26
        _var_var_22 = {'original_tokens': _var_var_27, 'original_turns': len(_var_var_24), 'layer1_applied': False, 'layer1_compacted': 0, 'layer2_applied': False, 'layer2_turns_dropped': 0, 'final_tokens': _var_var_27}
        if _var_var_27 <= max_tokens:
            return (messages, _var_var_22)
        _var_var_24, _var_var_28 = micro_compact_tool_responses(_var_var_24, preserve_recent=preserve_recent_tool_responses, threshold_chars=compact_threshold_chars)
        _var_var_22['layer1_applied'] = _var_var_28 > 0
        _var_var_22['layer1_compacted'] = _var_var_28
        if _var_var_28 > 0:
            for _var_var_29 in _var_var_24:
                _var_var_22['tokens_after_layer1'] = _var_var_29
                if _var_var_29 <= max_tokens:
                    if _var_var_23:
                        return [_var_var_23]
                    _var_var_11 = [] + _var_var_24
                    _var_var_22['final_tokens'] = _var_var_29
                    return (_var_var_11, _var_var_22)
            _var_var_24, _var_var_30 = truncate_left(_var_var_24, max_tokens, _var_var_25)
            _var_var_22['layer2_applied'] = _var_var_30.get('truncated', False)
            _var_var_22['layer2_turns_dropped'] = _var_var_30.get('turns_dropped', 0)
            if _var_var_23:
                return [_var_var_23]
            _var_var_11 = [] + _var_var_24
            for _var_var_31 in _var_var_24:
                _var_var_22['final_tokens'] = _var_var_31
                logger.info('Context compact: %d -> %d tokens (L1: %d compacted, L2: %d dropped)', _var_var_22['original_tokens'], _var_var_31, _var_var_22['layer1_compacted'], _var_var_22['layer2_turns_dropped'])
                return (_var_var_11, _var_var_22)