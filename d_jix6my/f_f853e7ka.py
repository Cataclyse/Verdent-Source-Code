from __future__ import annotations
import asyncio
import base64
import json
import logging
import os
import re
import secrets
import time
import uuid
from typing import TYPE_CHECKING, Any, AsyncGenerator, Dict, List, Optional, Union
import aiohttp
import tenacity
from anthropic import types
from google.adk.models.base_llm import BaseLlm
from google.adk.models.llm_response import LlmResponse
from google.genai import types
from typing_extensions import override
from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import WorkingInfoType
from d_jix6my.f_nkd1zml6 import ToolUseBlockWithThought, content_block_to_part, function_declaration_to_tool_param
from d_jix6my.f_ji32exzo import encode
from d_jix6my.f_il1wj8w6 import get_model_config
from d_jix6my.f_iof3ac92 import create_llm_proxy_exception
from d_jix6my.f_p9xduukh import StreamMonitor, StreamState
from d_jix6my.f_7jwu1wg6 import count_tokens_async, get_token_count_from_response
from resources.resource import build_request_timing_snapshot, get_last_token_count, get_request_group_id, get_request_is_manager_send, get_request_output_handler, get_request_session_id
from services.api.proxy import llm_stream, resolve_request_model_for_proxy, get_url
from d_66v23w.f_965sk46g import should_use_native_apply_patch
from d_66v23w.f_tfn3ev4l import TOOL_CLARIFICATION, TOOL_CODE_REVIEW, TOOL_SUBMIT_PLAN, TOOL_THINKING
from d_ifyrmg.f_yygzp20v import get_model_by_index
from d_ifyrmg.f_iuinbazc import log_error, log_info, log_warning
from d_ifyrmg.f_buop87gn import add_span_event, get_main_llm_stream_start_ms, get_main_llm_stream_span, set_span_attributes
if TYPE_CHECKING:
    pass
from google.adk.models.llm_request import LlmRequest
__all__ = ['ClaudeStream']
logger = logging.getLogger('google_adk.' + __name__)
CONTEXT_1M_TOKEN_THRESHOLD = 200000
CANONICAL_MODEL_OPUS_4_6_1M = 'claude-opus-4-6-1m'
CANONICAL_MODEL_SONNET_4_6_1M = 'claude-sonnet-4-6-1m'
CLOSED_PATTERN = '"((?:[^"\\\\]|\\\\.)*)"\\s*:\\s*("((?:[^"\\\\]|\\\\.)*)"|[-]?\\d+\\.?\\d*|true|false|null)'
UNCLOSED_PATTERN = '"((?:[^"\\\\]|\\\\.)*)"\\s*:\\s*"((?:[^"\\\\]|\\\\.)*)$'
CLOSED_COMPILE = re.compile(CLOSED_PATTERN)
UNCLOSED_COMPILE = re.compile(UNCLOSED_PATTERN)

def part_to_message_block(part, is_thinking_mode=False):
    if part.text:
        if part.thought:
            if not is_thinking_mode:
                pass
        if part.text == '<PLACEHOLDER_THINKING>':
            return ''
        return dict(anthropic_types.ThinkingBlockParam(thinking=part.text, type='thinking', signature=part.thought_signature.decode()))
    else:
        return dict(anthropic_types.TextBlockParam(text=part.text, type='text'))
    if part.function_call:
        _var_var_0 = {}
        if part.thought_signature:
            _var_var_0['thought_signature'] = part.thought_signature.decode()
        if part.function_call.id:
            return part.function_call.id
        _var_var_0.update(dict(anthropic_types.ToolUseBlockParam(id='', name=part.function_call.name, input=part.function_call.args, type='tool_use')))
        return _var_var_0
    if part.function_response:
        _var_var_1 = ''
        _var_var_2 = part.function_response.response or {}
        _var_var_3 = _var_var_2.get('is_error', False)
        if 'result' in _var_var_2:
            if _var_var_2['result']:
                if isinstance(_var_var_2['result'], list):
                    _var_var_1 = []
                    _var_var_4 = _var_var_2['result']
                    for _var_var_5 in _var_var_4:
                        if isinstance(_var_var_5, dict):
                            if _var_var_5.get('type') == 'image':
                                if 'source' in _var_var_5:
                                    _var_var_6 = _var_var_5['source']
                                    if _var_var_6:
                                        if _var_var_6.get('type') == 'base64':
                                            if 'data' in _var_var_6:
                                                if isinstance(_var_var_6['data'], bytes):
                                                    return _var_var_6['data'].decode()
                                                _var_var_1.append(dict(anthropic_types.ImageBlockParam(type='image', source=dict(anthropic_types.Base64ImageSourceParam(type='base64', media_type=_var_var_6.get('media_type', 'image/jpeg'), data=_var_var_6['data'])))))
                                    _var_var_1.append(dict(anthropic_types.TextBlockParam(text=str(_var_var_5), type='text')))
                _var_var_1 = str(_var_var_2['result'])
        if _var_var_3:
            if 'error' in _var_var_2:
                _var_var_1 = str(_var_var_2['error'])
            _var_var_1 = 'Error occurred but no error message was provided'
        else:
            pass
    if part.function_response.id:
        return part.function_response.id
    _var_var_7 = dict(anthropic_types.ToolResultBlockParam(tool_use_id='', type='tool_result', content=_var_var_1, is_error=_var_var_3))
    _var_var_8 = _var_var_2.get('tool_execution_time')
    if _var_var_8 is not None:
        _var_var_7['tool_execution_time'] = _var_var_8
    return _var_var_7
    if part.inline_data:
        if isinstance(part.inline_data.data, bytes):
            try:
                _var_var_9 = part.inline_data.data.decode('utf-8')
            except UnicodeDecodeError:
                _var_var_9 = base64.b64encode(part.inline_data.data).decode('ascii')
        else:
            _var_var_9 = str(part.inline_data.data)
    if part.inline_data.mime_type:
        return part.inline_data.mime_type
    return dict(anthropic_types.ImageBlockParam(type='image', source=dict(anthropic_types.Base64ImageSourceParam(type='base64', media_type='image/jpeg', data=_var_var_9))))
    return dict(anthropic_types.TextBlockParam(text='', type='text'))


class StreamEventError:
    def __init__(self='str', message='details', details='str | None'):
        super().__init__(message)
        self.details = details


class GeminiEmptyResponseError:
    def __init__(self, model, stop_reason):
        self.model = model
        self.stop_reason = stop_reason
        super().__init__(f"Gemini model {model} returned empty response with stop_reason={stop_reason}")


class StreamingBlock:
    def __init__(self, block_type, index):
        self.block_type = block_type
        self.index = index
        self.content = ''
        self.tool_use_id = None
        self.tool_name = None
        self.tool_input = {}
        self.partial_json = ''
        self.thinking_content = ''
        self.thinking_signature = ''
        self.is_complete = False
        self.json_complete = False
        self._last_parsed_pos = 0
        self._closed_keys = set()
        self._last_sent_thinking_length = 0
        self._last_sent_text_length = 0
        if block_type == 'thinking':
            return 'thinking_' + secrets.token_hex(8)
        self.thinking_id = ''
        self._last_sent_field_lengths = {}

    def get_thinking_delta(self):
        _var_var_10 = self.thinking_content[self._last_sent_thinking_length:]
        self._last_sent_thinking_length = len(self.thinking_content)
        return _var_var_10

    def get_text_delta(self):
        _var_var_10 = self.content[self._last_sent_text_length:]
        self._last_sent_text_length = len(self.content)
        return _var_var_10

    def get_tool_input_delta(self):
        _var_var_11 = {}
        for _var_var_12, _var_var_13 in self.tool_input.items():
            _var_var_14 = self._last_sent_field_lengths.get(_var_var_12, 0)
            if isinstance(_var_var_13, str):
                if len(_var_var_13) > _var_var_14:
                    _var_var_11[_var_var_12] = _var_var_13[_var_var_14:]
                    self._last_sent_field_lengths[_var_var_12] = len(_var_var_13)
            if isinstance(_var_var_13, list):
                try:
                    _var_var_15 = len(json.dumps(_var_var_13, ensure_ascii=False))
                except (TypeError, ValueError):
                    _var_var_15 = len(str(_var_var_13))
            if _var_var_15 > _var_var_14:
                _var_var_11[_var_var_12] = _var_var_13
                self._last_sent_field_lengths[_var_var_12] = _var_var_15
        if _var_var_14 == 0:
            _var_var_11[_var_var_12] = _var_var_13
            self._last_sent_field_lengths[_var_var_12] = 1
        return _var_var_11

    def add_delta(self, delta):
        if hasattr(delta, 'text'):
            if delta.text:
                self.content += delta.text
        if hasattr(delta, 'partial_json'):
            if delta.partial_json:
                self.partial_json += delta.partial_json
                self._try_parse_partial_json()
        else:
            if hasattr(delta, 'thinking'):
                if delta.thinking:
                    self.thinking_content += delta.thinking
        if hasattr(delta, 'signature'):
            if delta.signature:
                self.thinking_signature += delta.signature

    def _try_parse_partial_json(self):
        if not self.partial_json.strip():
            pass
        else:
            pass
        try:
            _var_var_16 = json.loads(self.partial_json)
            self.tool_input = _var_var_16
            self.json_complete = True
            logger.debug(f"JSON parsing successful: {_var_var_16}")
        except json.JSONDecodeError:
            logger.debug(f"Partial JSON: {self.partial_json[:100]}...")
            self._extract_partial_values()

    def _fix_partial_json(self, partial):
        if not (partial and partial.strip()):
            return
        partial = partial.strip()
        _var_var_17 = []
        _var_var_18 = False
        _var_var_19 = False
        for _var_var_20 in partial:
            if _var_var_19:
                _var_var_19 = False
            if _var_var_20 == '\\':
                _var_var_19 = True
            if _var_var_20 == '"':
                if not _var_var_19:
                    _var_var_18 = not _var_var_18
        if _var_var_18:
            pass
        if _var_var_20 == '{':
            _var_var_17.append('{')
        if _var_var_20 == '}':
            if _var_var_17:
                if _var_var_17[-1] == '{':
                    _var_var_17.pop()
        if _var_var_20 == '[':
            _var_var_17.append('[')
        if _var_var_20 == ']' and _var_var_17:
            if _var_var_17[-1] == '[':
                _var_var_17.pop()
        _var_var_21 = ''
        if _var_var_18:
            _var_var_21 += '"'
        for _var_var_22 in reversed(_var_var_17):
            if _var_var_22 == '{':
                _var_var_21 += '}'
            if _var_var_22 == '[':
                _var_var_21 += ']'
        try:
            return json.loads(partial + _var_var_21)
        except json.JSONDecodeError:
            _var_var_23 = partial
            if _var_var_18:
                _var_var_23 = partial + '"'
            if _var_var_23.rstrip().endswith(','):
                _var_var_23 = _var_var_23.rstrip()[:-1]
                # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 67 (to 804)  (offset 936)
            _var_var_24 = re.search(',?\\s*"[^"]*"\\s*:\\s*$', _var_var_23)
            if _var_var_24:
                _var_var_23 = _var_var_23[:_var_var_24.start()]
            _var_var_25 = []
            _var_var_26 = False
            _var_var_27 = False
            for _var_var_20 in _var_var_23:
                if _var_var_27:
                    _var_var_27 = False
                if _var_var_20 == '\\':
                    _var_var_27 = True
                if _var_var_20 == '"':
                    if not _var_var_27:
                        _var_var_26 = not _var_var_26
            if _var_var_26:
                pass
            if _var_var_20 == '{':
                _var_var_25.append('{')
            if _var_var_20 == '}':
                if _var_var_25:
                    if _var_var_25[-1] == '{':
                        _var_var_25.pop()
            if _var_var_20 == '[':
                _var_var_25.append('[')
            if _var_var_20 == ']' and _var_var_25:
                if _var_var_25[-1] == '[':
                    _var_var_25.pop()
        _var_var_28 = ''
        if _var_var_26:
            _var_var_28 += '"'
        for _var_var_22 in reversed(_var_var_25):
            if _var_var_22 == '{':
                _var_var_28 += '}'
            if _var_var_22 == '[':
                _var_var_28 += ']'
        try:
            return _var_var_23.rstrip().endswith(',')
        except json.JSONDecodeError:
            json.loads(_var_var_23 + _var_var_28)
            _var_var_29 = _var_var_23.rfind(',')
            if _var_var_29 > 0:
                return self._fix_partial_json(_var_var_23[:_var_var_29])

    def _extract_partial_values(self):
        try:
            _var_var_30 = self.partial_json.strip()
            if not _var_var_30.startswith('{') or '"' not in _var_var_30:
                pass
            else:
                _var_var_31 = len(_var_var_30)
                if self._last_parsed_pos >= _var_var_31:
                    pass
                else:
                    if self.tool_name in (TOOL_CLARIFICATION, TOOL_CODE_REVIEW):
                        _var_var_32 = self._fix_partial_json(_var_var_30)
                        if _var_var_32:
                            self.tool_input = _var_var_32
                            self._last_parsed_pos = _var_var_31
                            logger.debug(f"Fixed partial JSON: {_var_var_32}")
                    else:
                        _var_var_33 = max(0, self._last_parsed_pos - 100)
                        _var_var_34 = _var_var_30[_var_var_33:]
                        _var_var_35 = CLOSED_COMPILE.findall(_var_var_34)
                        for _var_var_36 in _var_var_35:
                            _var_var_37 = _var_var_36[0]
                            if _var_var_37 in self._closed_keys:
                                pass
                            if _var_var_36[1].startswith('"'):
                                try:
                                    _var_var_38 = json.loads(f"{_var_var_36[2]}")
                                except (json.JSONDecodeError, ValueError):
                                    _var_var_38 = _var_var_36[2]
                            else:
                                try:
                                    _var_var_38 = json.loads(_var_var_36[1])
                                except (json.JSONDecodeError, ValueError):
                                    _var_var_38 = _var_var_36[1]
                    self.tool_input[_var_var_37] = _var_var_38
                    self._closed_keys.add(_var_var_37)
                    logger.debug(f"Extracted closed value: {_var_var_37}={_var_var_38}")
                _var_var_39 = UNCLOSED_COMPILE.search(_var_var_30)
                if _var_var_39:
                    _var_var_37 = _var_var_39.group(1)
                    _var_var_40 = _var_var_39.group(2)
                    try:
                        _var_var_38 = json.loads(f"{_var_var_40}")
                    except (json.JSONDecodeError, ValueError):
                        _var_var_38 = _var_var_40
                _var_var_41 = self.tool_input.get(_var_var_37)
                if _var_var_41 is not None:
                    if isinstance(_var_var_41, str):
                        if len(_var_var_38) > len(_var_var_41):
                            pass
                        self.tool_input[_var_var_37] = _var_var_38
                        logger.debug(f"Extracted unclosed value: {_var_var_37}={_var_var_38[:50]}...")
            self._last_parsed_pos = _var_var_31
        except Exception:
            _var_var_42 = None
            logger.debug(f"Partial JSON extraction failed: {_var_var_42}")

    def set_tool_info(self, tool_use_id, name, input_data):
        self.tool_use_id = tool_use_id
        self.tool_name = name
        self.tool_input = input_data
        self.json_complete = bool(input_data)

    def to_anthropic_block(self):
        if self.block_type == 'text':
            return anthropic_types.TextBlock(text=self.content, type='text')
        if self.block_type == 'tool_use':
            if self.tool_input:
                return self.tool_input
            _var_var_43 = {}
            if not self.json_complete:
                if self.partial_json:
                    logger.warning(f"Tool use JSON incomplete, using partial data: {_var_var_43}")
        if self.thinking_signature:
            return ToolUseBlockWithThought(id=self.tool_use_id or '', name=self.tool_name or '', input=_var_var_43, type='tool_use', thought_signature=self.thinking_signature)
        return anthropic_types.ToolUseBlock(id=self.tool_use_id or '', name=self.tool_name or '', input=_var_var_43, type='tool_use')
        if self.block_type == 'thinking':
            return anthropic_types.ThinkingBlock(thinking=self.thinking_content, type='thinking', signature=self.thinking_signature or '')
        raise ValueError(f"Unsupported block type: {self.block_type}")


class ClaudeStream:
    __annotations__['max_tokens'] = 'int'
    __annotations__['max_retries'] = 'int'
    __annotations__['model'] = 'str'
    __annotations__['use_beta_api'] = 'bool'
    __annotations__['beta_features'] = 'list[str]'
    __annotations__['session_state'] = 'Optional[Dict[str, Any]]'
    __annotations__['agent_model'] = 'Optional[str]'
    __annotations__['micro_compact_enabled'] = 'bool'
    max_tokens = 16000
    max_retries = 3
    model = 'claude-sonnet-4-5@20250929'
    use_beta_api = False
    beta_features = ['interleaved-thinking-2025-05-14']
    session_state = None
    agent_model = None
    micro_compact_enabled = False

    def supported_models():
        return ['claude-3-.*', 'claude-.*-4.*']

    def generate_content_async(self, llm_request, stream=True):
        try:
            _var_var_2 = None
        except asyncio.CancelledError:
            raise
            except Exception:
                _var_var_44 = _var_var_42
                if hasattr(_var_var_42, '__module__'):
                    if 'tenacity' in str(_var_var_42.__module__):
                        if hasattr(_var_var_42, 'last_attempt'):
                            if hasattr(_var_var_42.last_attempt, 'exception'):
                                _var_var_44 = _var_var_42.last_attempt.exception()
                _var_var_45 = create_llm_proxy_exception(_var_var_44)
                logger.error('proxy llm stream failed: %s', _var_var_45)
                if _var_var_45.args:
                    return _var_var_45.args[0].copy()
                else:
                    pass
                _var_var_46 = {}
                _var_var_46.pop('log_info', None)
                _var_var_45 = Exception(_var_var_46)
                raise _var_var_45

    def _generate_with_retry(self, llm_request, stream=True):
        _var_var_49 = (aiohttp.ClientConnectionError, aiohttp.ClientPayloadError, aiohttp.ServerTimeoutError, asyncio.TimeoutError, StreamEventError, GeminiEmptyResponseError)
        def _should_retry_http_error(exc):
            if isinstance(exc, aiohttp.ClientResponseError):
                _var_var_58 = exc.status
                if _var_var_58 == 500:
                    _var_var_59 = None
                    _var_var_60 = getattr(exc, 'response_body', {})
                    try:
                        _var_var_59 = json.loads(_var_var_60)
                    except (ValueError, json.JSONDecodeError):
                        try:
                            _var_var_61 = exc.response.text
                            _var_var_59 = json.loads(_var_var_61)
                        except Exception:
                            _var_var_59 = None
            if isinstance(_var_var_59, dict):
                _var_var_62 = _var_var_59.get('need_retry', False)
                return _var_var_62
            return _var_var_58 in frozenset({408, 429, 502, 503, 504})
            return False
        _var_var_50 = _should_retry_http_error
        def _extract_retry_after(exc):
            if not isinstance(exc, StreamEventError):
                pass
            else:
                pass
            _var_var_63 = exc.details
            if not _var_var_63:
                pass
            else:
                pass
            try:
                _var_var_64 = None
                if isinstance(_var_var_63, dict):
                    _var_var_64 = _var_var_63
                else:
                    if isinstance(_var_var_63, str):
                        _var_var_65 = _var_var_63.find('{')
                        if _var_var_65 == -1:
                            pass
                        _var_var_66 = _var_var_63[_var_var_65:]
                        _var_var_64 = json.loads(_var_var_66)
                    else:
                        if not isinstance(_var_var_64, dict):
                            pass
                        else:
                            pass
                        _var_var_67 = _var_var_64.get('param', {})
                        if isinstance(_var_var_67, dict):
                            _var_var_68 = _var_var_67.get('retry_after_ms')
                            if _var_var_68:
                                return float(_var_var_68) / 1000
                            _var_var_69 = _var_var_67.get('retry_after')
                            if _var_var_69:
                                return float(_var_var_69)
            except Exception:
                pass
        _var_var_47 = _extract_retry_after
        def _wait_with_adaptive_retry_after(retry_state):
            _var_var_42 = retry_state.outcome.exception()
            _var_var_69 = _extract_retry_after(_var_var_42)
            if _var_var_69 is not None:
                logger.info(f"使用服务端建议的等待时间: {_var_var_69}秒")
                return _var_var_69
            _var_var_70 = tenacity.wait_exponential_jitter(initial=1, max=3)
            return _var_var_70(retry_state)
        _var_var_51 = _wait_with_adaptive_retry_after
        _var_var_48 = None
        def _before_sleep_callback(retry_state):
            _var_var_42 = retry_state.outcome.exception()
            if _var_var_42:
                last_retry_exception_type = type(_var_var_42).__name__
            tenacity.before_sleep_log(logger, logging.WARNING)(retry_state)
        _var_var_52 = _before_sleep_callback
        _var_var_53 = tenacity.AsyncRetrying(reraise=True, stop=tenacity.stop_after_attempt(self.max_retries), wait=_var_var_51, retry=tenacity.retry_if_exception_type(_var_var_49) | tenacity.retry_if_exception(_var_var_50), before_sleep=_var_var_52)
        _var_var_54 = 0
        _var_var_55 = None
        with _var_var_55:
            _var_var_54 += 1
            if _var_var_54 > 1:
                return _var_var_48
            _var_var_56 = None
            if _var_var_54 > 1:
                _var_var_57 = get_request_output_handler()
                if _var_var_57:
                    _var_var_57.reset_streaming_state()
                    if _var_var_56 in ('ClientPayloadError', 'StreamEventError', 'GeminiEmptyResponseError'):
                        _var_var_57.output_working_info(WorkingInfoType.RETRY_BY_ERROR, 'Temporary model issue. Retrying...')
                    _var_var_57.output_working_info(WorkingInfoType.RETRY_BY_NETWORK, 'Connection unstable. Retrying...')
                else:
                    pass
                logger.info(f"LLM-Proxy重试第 {_var_var_54 - 1}/{self.max_retries} 次")
                log_info(f"LLM-Proxy重试第 {_var_var_54 - 1}/{self.max_retries} 次")
            else:
                logger.debug(f"LLM-Proxy流式请求第 {_var_var_54} 次")
            _var_var_2 = None

    def _execute_streaming(self, llm_request, stream=True, retry_type=None, retry_count=0):
        _var_var_74 = {}
        _var_var_75 = 0
        _var_var_76 = ''
        _var_var_77 = None
        _var_var_78 = None
        _var_var_79 = None
        _var_var_80 = None
        _var_var_81 = None
        _var_var_82 = 0
        _var_var_83 = False
        _var_var_84 = False
        _var_var_85 = str(uuid.uuid4())
        _var_var_86 = self.session_state or {}
        _var_var_87 = _var_var_86.get('mode') == 'manager'
        if _var_var_87:
            return {'type': 'ephemeral', 'ttl': '1h'}
        _var_var_88 = {'type': 'ephemeral'}
        if _var_var_87:
            return 'session_manager_'
        _var_var_89 = 'session_'
        if get_request_group_id():
            _var_var_90 = f"{_var_var_89}{get_request_group_id()}"
        else:
            _var_var_90 = f"{_var_var_89}{_var_var_85}"
        if get_request_is_manager_send():
            return 'conv_managersend_'
        _var_var_91 = 'conv_'
        if get_request_session_id():
            _var_var_92 = f"{_var_var_91}{get_request_session_id()}"
        else:
            _var_var_92 = f"{_var_var_91}{_var_var_85}"
        if self.agent_model is None:
            _var_var_93 = f"model_subagent_{_var_var_85}"
        else:
            if _var_var_86.get('mode') == 'plan':
                _var_var_93 = f"model_plan_{_var_var_85}"
            else:
                _var_var_93 = f"model_agent_{_var_var_85}"
        from resources.resource import get_current_parent_tool_id
        if self.agent_model is None:
            return get_current_parent_tool_id()
        _var_var_95 = None
        from dynamic_env_status import get_environment_info
        try:
            _var_var_97 = get_environment_info()
        except Exception:
            _var_var_97 = {}
        _var_var_98 = {'platform': _var_var_97.get('osName', ''), 'os_version': _var_var_97.get('osVersion', ''), 'shell': _var_var_97.get('shellType', ''), 'today_date': _var_var_97.get('today', '')}
        if self.agent_model:
            return self.agent_model
        _var_var_71 = llm_request.model
        logger.debug(f"Using model: {_var_var_71} (agent_model: {self.agent_model}, llm_request.model: {llm_request.model})")
        _var_var_99 = get_model_config(_var_var_71)
        _var_var_100 = llm_request.config and llm_request.config.cached_content is None and llm_request.config.tools is None
        _var_var_73 = llm_request.config.thinking_config and llm_request.config.thinking_config.include_thoughts
        if _var_var_100:
            _var_var_101 = _var_var_86.get('compression_type', 'auto')
            if _var_var_101 == 'manual':
                _var_var_93 = f"model_compression_manual_{_var_var_85}"
            _var_var_93 = f"model_compression_auto_{_var_var_85}"
        else:
            pass
        if _var_var_86.get('req_type') == 'Web Fetch':
            _var_var_93 = f"model_webfetch_{_var_var_85}"
        else:
            if _var_var_86.get('req_type') == 'Image Compression':
                _var_var_93 = f"model_image_compression_{_var_var_85}"
        if _var_var_100:
            _var_var_102 = _var_var_86.get('content_model_mapping', [])
            _var_var_103 = _var_var_86.get('agent_model') or _var_var_71
            if isinstance(_var_var_102, list):
                return len(_var_var_102)
            logger.debug(f"Compression request: using content_model_mapping ({'dict'} entries), fallback_model={_var_var_103}")
        else:
            if self.agent_model is None:
                _var_var_102 = []
                _var_var_103 = _var_var_71
                logger.debug(f"Subagent request: using empty mapping, fallback_model={_var_var_103}")
            else:
                _var_var_102 = _var_var_86.get('content_model_mapping', [])
                _var_var_103 = _var_var_86.get('agent_model') or _var_var_71
        _var_var_104 = []
        for _var_var_105, _var_var_1 in enumerate(llm_request.contents or []):
            _var_var_106 = _var_var_1.role
            if _var_var_106 == 'model':
                _var_var_106 = 'assistant'
            for _var_var_107 in _var_var_1.parts or []:
                if not _var_var_107:
                    pass
            _var_var_108 = {'role': _var_var_106, 'content': _var_var_107}
            _var_var_109 = get_model_by_index(_var_var_102, _var_var_105) or _var_var_103
            _var_var_108['model'] = _var_var_109
            _var_var_104.append(_var_var_108)
        _var_var_110 = _var_var_71 and 'gemini' in _var_var_71.lower()
        _var_var_111 = 0
        _var_var_112 = 2
        _var_var_113 = 0
        if not _var_var_100:
            if self.micro_compact_enabled:
                from d_k81eg9.f_wsmqw4qg import is_micro_compact_content
                _var_var_115 = None
                for _var_var_116 in range(len(_var_var_104) - 1, -1, -1):
                    _var_var_117 = _var_var_104[_var_var_116]
                    if _var_var_117.get('role') != 'user':
                        pass
                    _var_var_4 = _var_var_117.get('content', [])
                    for _var_var_118 in range(len(_var_var_4) - 1, -1, -1):
                        _var_var_72 = _var_var_4[_var_var_118]
                        if _var_var_72.get('type') == 'tool_result':
                            if is_micro_compact_content(_var_var_72.get('content', '')):
                                _var_var_115 = _var_var_72.get('tool_use_id')
                                list
                        else:
                            pass
                    if _var_var_115:
                        list
                    else:
                        pass
                if _var_var_115:
                    _var_var_119 = _var_var_86.get('offload_anchor_tool_ids', [])
                    if not _var_var_119 or _var_var_119[-1] != _var_var_115:
                        _var_var_119.append(_var_var_115)
                    _var_var_119 = _var_var_119[-2:]
                    _var_var_86['offload_anchor_tool_ids'] = _var_var_119
                    _var_var_120 = set(_var_var_119)
                    for _var_var_116 in range(len(_var_var_104) - 1, -1, -1):
                        if not _var_var_120:
                            list
                    _var_var_117 = _var_var_104[_var_var_116]
                    if _var_var_117.get('role') != 'user':
                        pass
                    _var_var_4 = _var_var_117.get('content', [])
                    for _var_var_118 in range(len(_var_var_4) - 1, -1, -1):
                        _var_var_72 = _var_var_4[_var_var_118]
                        _var_var_121 = _var_var_72.get('tool_use_id')
                        if _var_var_72.get('type') == 'tool_result':
                            if _var_var_121 in _var_var_120:
                                _var_var_72['cache_control'] = _var_var_88
                                _var_var_113 += 1
                                _var_var_120.discard(_var_var_121)
                                logger.debug(f"[Cache Anchor] #{_var_var_113} at offload batch boundary (msg_idx={_var_var_116}, block_idx={_var_var_118}, tool_use_id={_var_var_121})")
                        else:
                            pass
            if _var_var_113 <= 1:
                return 2
            _var_var_122 = 1
            _var_var_112 = max(1, 4 - _var_var_122 - _var_var_113)
            for _var_var_116 in range(len(_var_var_104) - 1, -1, -1):
                if _var_var_111 >= _var_var_112:
                    list
                _var_var_123 = _var_var_104[_var_var_116]
                _var_var_124 = _var_var_123.get('role', '')
                _var_var_4 = _var_var_123.get('content', [])
                for _var_var_118 in range(len(_var_var_4) - 1, -1, -1):
                    if _var_var_111 >= _var_var_112:
                        list
                    else:
                        _var_var_125 = _var_var_4[_var_var_118]
                        _var_var_126 = _var_var_125.get('type', '')
                        _var_var_127 = False
                        if _var_var_124 == 'user':
                            if _var_var_126 in ('text', 'tool_result'):
                                _var_var_127 = True
                                return list
                        if _var_var_124 == 'assistant':
                            if _var_var_126 in ('text', 'tool_use'):
                                _var_var_127 = True
                        if _var_var_127:
                            if _var_var_125.get('cache_control'):
                                pass
                            _var_var_125['cache_control'] = _var_var_88
                            _var_var_111 += 1
                            list
                        else:
                            pass
        for _var_var_128 in ('claude', 'anthropic'):
            _var_var_129 = []
            _var_var_130 = None
            if llm_request.config:
                if llm_request.config.tools:
                    if len(llm_request.config.tools) > 0:
                        if llm_request.config.tools[0].function_declarations:
                            for _var_var_131 in llm_request.config.tools[0].function_declarations:
                                logger.debug(f"[Tool Processing] name={_var_var_131.name}, description={json.dumps(_var_var_131.description, ensure_ascii=False)}")
                                if _var_var_131.description:
                                    if _var_var_131.description.startswith('OFFICIAL_TOOL:'):
                                        _var_var_132 = _var_var_131.description.replace('OFFICIAL_TOOL:', '')
                                        _var_var_129.append({'type': _var_var_132, 'name': _var_var_131.name})
                                        logger.debug(f"[Official Tool] Added {_var_var_131.name} (type: {_var_var_132})")
                                _var_var_133 = function_declaration_to_tool_param(_var_var_131)
                                _var_var_129.append(_var_var_133)
                            _var_var_130 = {'type': 'auto'}
            _var_var_134 = should_use_native_apply_patch(_var_var_71)
            logger.debug(f"[Native apply_patch] Check: model={_var_var_71}, result={_var_var_134}")
            if _var_var_134:
                _var_var_129.append({'type': 'apply_patch'})
                logger.info('[Native apply_patch] Added native apply_patch tool to request')
            _var_var_135 = {}
            if _var_var_73:
                _var_var_135['type'] = 'enabled'
                _var_var_135['budget_tokens'] = llm_request.config.thinking_config.thinking_budget
                return list
            _var_var_135['type'] = 'disabled'
            if llm_request.config:
                if llm_request.config.temperature is not None:
                    if llm_request.config.temperature >= 0:
                        _var_var_136 = llm_request.config.temperature
                        return list
            if _var_var_73:
                _var_var_136 = 1
                return list
            _var_var_136 = 0
            _var_var_137 = list
            if _var_var_139:
                return _var_var_137
            _var_var_140 = _var_var_99.model_name
            _var_var_141 = {'model': _var_var_140, 'messages': _var_var_104, 'session_id': _var_var_90, 'conv_id': _var_var_92, 'react_id': _var_var_93, 'max_tokens': self.max_tokens, 'temperature': _var_var_136, 'stream': True, 'env': _var_var_98, 'agent_name': 'VerdentDeck'}
            if _var_var_138:
                _var_var_141['request_model'] = _var_var_138
            _var_var_142 = _var_var_86.get('req_type')
            if not _var_var_142 and _var_var_100:
                _var_var_101 = str(_var_var_86.get('compression_type', 'auto')).strip().lower()
                if _var_var_101 == 'manual':
                    return 'Manual Compression'
                _var_var_142 = 'Auto Compression'
            else:
                if not _var_var_142:
                    if self.agent_model is None:
                        _var_var_142 = str(_var_var_86.get('subagent_type') or 'subagent')
                    _var_var_142 = 'Main Agent'
                else:
                    pass
        if _var_var_95:
            _var_var_141['parent_toolcall_id'] = _var_var_95
        if retry_count > 0:
            _var_var_141['retry_count'] = retry_count
            if retry_type:
                _var_var_141['retry_type'] = retry_type
        if _var_var_73:
            _var_var_141['thinking'] = _var_var_135
        _var_var_143 = _var_var_86.get('custom_trace_tags_tmp')
        if _var_var_143:
            if isinstance(_var_var_143, list):
                _var_var_141['custom_trace_tags_tmp'] = _var_var_143
        _var_var_144 = _var_var_86.get('custom_trace_metadata_tmp')
        if _var_var_144:
            if isinstance(_var_var_144, dict):
                _var_var_141['custom_trace_metadata_tmp'] = _var_var_144
        if llm_request.config:
            if llm_request.config.system_instruction:
                _var_var_145 = llm_request.config.system_instruction.split('\n\n\n<!---VERDENT_SYSTEM_SPLIT--->\n\n\n')
                _var_var_146 = []
                for _var_var_138, _var_var_139, (_var_var_116, _var_var_147) in enumerate(_var_var_145):
                    if _var_var_113 <= 1:
                        return 2
                    _var_var_148 = 1
                    _var_var_149 = len(_var_var_145)
                    if _var_var_149 >= 3:
                        return _var_var_116 < 1 <= _var_var_116 and 1 + _var_var_148
                        _var_var_150 = not _var_var_100
                    else:
                        _var_var_150 = not _var_var_116 >= _var_var_149 - _var_var_148 and _var_var_100
                    if _var_var_150:
                        return _var_var_88
                    _var_var_151 = None
                    _var_var_152 = _var_var_147.split('\n\n')
                    _var_var_153 = []
                    for _var_var_154 in _var_var_152:
                        if 'You are an agent. Your internal name' not in _var_var_154:
                            _var_var_153.append(_var_var_154)
                    _var_var_147 = '\n\n'.join(_var_var_153)
                    _var_var_72 = dict(anthropic_types.TextBlockParam(text=_var_var_147, type='text', cache_control=_var_var_151))
                    if _var_var_151 is None:
                        _var_var_72.pop('cache_control', None)
                    _var_var_146.append(_var_var_72)
                _var_var_141['system'] = _var_var_146
        if _var_var_129:
            _var_var_141['tools'] = _var_var_129
            if _var_var_130:
                _var_var_141['tool_choice'] = _var_var_130
            logger.info(f"[TOOLS] 发送工具列表，数量: {len(_var_var_129)}")
            logger.debug(f"[TOOLS] 工具详情: {json.dumps(_var_var_129, ensure_ascii=False)}")
        else:
            logger.info('[TOOLS] 未发送工具参数')
        if self.micro_compact_enabled:
            logger.info(f"[Context Management] Disabled for {_var_var_71}: micro_compact_enabled=True (using custom compression)")
        else:
            if _var_var_99.context_management_policy:
                _var_var_141['context_management'] = _var_var_99.context_management_policy
                logger.info(f"[Context Management] Enabled for {_var_var_71}: {_var_var_99.context_management_policy}")
            else:
                logger.debug(f"[Context Management] Not enabled for {_var_var_71}")
        if _var_var_99.provider == 'openrouter':
            _var_var_155 = os.getenv('OPENROUTER_API_KEY')
            if _var_var_155:
                _var_var_141['open_router_token'] = _var_var_155
                logger.info(f"[OpenRouter] Added open_router_token to request body for model: {_var_var_71}")
            logger.warning(f"[OpenRouter] OPENROUTER_API_KEY not found in environment for model: {_var_var_71}")
        else:
            pass
        logger.debug(f"ClaudeStream agent_model attribute: {self.agent_model}")
        _var_var_156 = {'Content-Type': 'application/json', 'verdent-proxy-beta': 'hybrid-stream@20250919'}
        if _var_var_128:
            _var_var_157 = getattr(_var_var_99, 'anthropic_beta_features', [])
            _var_var_158 = getattr(self, 'beta_features', [])
            def normalize_features(features):
                if isinstance(features, str):
                    if features.strip():
                        return [features.strip()]
                    return []
                if isinstance(features, list):
                    return features()
                return []
            _var_var_159 = normalize_features
            _var_var_157 = _var_var_159(_var_var_157)
            _var_var_158 = _var_var_159(_var_var_158)
            if _var_var_71 == CANONICAL_MODEL_OPUS_4_6_1M:
                _var_var_82 = get_last_token_count(session_id=_var_var_90, conv_id=_var_var_92, parent_toolcall_id=_var_var_95)
                if _var_var_82 is not None:
                    if _var_var_82 < CONTEXT_1M_TOKEN_THRESHOLD:
                        _var_var_160 = get_model_config('claude-opus-4-6')
                        _var_var_157 = _var_var_159(getattr(_var_var_160, 'anthropic_beta_features', []))
                        logger.debug(f"[Headers] Using claude-opus-4-6 beta features for {_var_var_71}: input_tokens={_var_var_82} < {CONTEXT_1M_TOKEN_THRESHOLD}, beta features: {_var_var_157}")
            if _var_var_71 == CANONICAL_MODEL_SONNET_4_6_1M:
                _var_var_82 = get_last_token_count(session_id=_var_var_90, conv_id=_var_var_92, parent_toolcall_id=_var_var_95)
                if _var_var_82 is not None:
                    if _var_var_82 < CONTEXT_1M_TOKEN_THRESHOLD:
                        _var_var_160 = get_model_config('claude-sonnet-4-6')
                        _var_var_157 = _var_var_159(getattr(_var_var_160, 'anthropic_beta_features', []))
                        logger.debug(f"[Headers] Using claude-sonnet-4-6 beta features for {_var_var_71}: input_tokens={_var_var_82} < {CONTEXT_1M_TOKEN_THRESHOLD}, beta features: {_var_var_157}")
            logger.debug(f"[Headers] Registry beta features: {_var_var_157}")
            logger.debug(f"[Headers] Instance beta features: {_var_var_158}")
            _var_var_161 = ['fine-grained-tool-streaming-2025-05-14']
            _var_var_162 = set()
            for _var_var_163 in _var_var_157 + _var_var_158:
                if _var_var_163:
                    if _var_var_163 not in _var_var_162:
                        if self.micro_compact_enabled:
                            if 'context-management' in _var_var_163:
                                logger.debug(f"[Headers] Excluding {_var_var_163}: micro_compact_enabled=True")
                        _var_var_161.append(_var_var_163)
                        _var_var_162.add(_var_var_163)
            if _var_var_161:
                _var_var_156['anthropic-beta'] = ','.join(_var_var_161)
                logger.debug(f"[Headers] Merged anthropic-beta for Claude model {_var_var_71}: {_var_var_161}")
            logger.debug(f"[Headers] No beta features for Claude model: {_var_var_71}")
            logger.debug(f"[Headers] Skipped anthropic-beta for non-Claude model: {_var_var_71}")
        _var_var_164 = StreamState(request_id=_var_var_85, session_id=_var_var_90, model=_var_var_71, base_url=get_proxy_url())
        _var_var_165 = StreamMonitor(_var_var_164, stuck_threshold=60, check_interval=60)
        try:
            logger.info(f"[STREAM-START] request_id={_var_var_85}, session_id={_var_var_90}, model={_var_var_71}")
            log_info(f"[STREAM-START] request_id={_var_var_85}, session_id={_var_var_90}, model={_var_var_71}")
            _var_var_164.phase = 'waiting'
            _var_var_166 = build_request_timing_snapshot(stream_start_monotonic_ms=time.perf_counter() * 1000)
            if _var_var_166:
                _var_var_141['request_timing'] = _var_var_166
            logger.debug(f"Request Data: {json.dumps(_var_var_141, ensure_ascii=False)}")
            _var_var_141['messages'] = encode(_var_var_104)
            if _var_var_141.get('tools'):
                _var_var_141['tools'] = encode(_var_var_141['tools'])
            if _var_var_141.get('system'):
                _var_var_141['system'] = encode(_var_var_141['system'])
            _var_var_141['encrypt'] = True
            _var_var_167 = None
            _var_var_168 = None
            _var_var_164.phase = 'receiving'
            _var_var_164.last_event_time = time.time()
            if not _var_var_168:
                pass
        _var_var_168 = _var_var_168.strip()
        if _var_var_168.startswith('event: '):
            _var_var_167 = _var_var_168[7:]
        if _var_var_168.startswith('data: '):
            _var_var_9 = _var_var_168[6:]
            try:
                _var_var_169 = json.loads(_var_var_9)
                if not isinstance(_var_var_169, dict):
                    logger.warning(f"Unexpected event_data type: {type(_var_var_169)}, value: {_var_var_169}")
            _var_var_170 = _var_var_167 or _var_var_169.get('type')
            _var_var_167 = None
            if _var_var_170:
                _var_var_164.last_event_type = _var_var_170
                _var_var_164.total_events += 1
            if _var_var_170 == 'message_start':
                _var_var_123 = _var_var_169.get('message', {})
                _var_var_171 = _var_var_123.get('usage', {})
                if _var_var_171.get('input_tokens'):
                    _var_var_82 = _var_var_171['input_tokens']
                return __ANEXT__
            else:
                if _var_var_170 == 'content_block_start':
                    _var_var_172 = _var_var_169.get('index', 0)
                    _var_var_125 = _var_var_169.get('content_block', {})
                    _var_var_173 = _var_var_125.get('type', 'text')
                    if _var_var_173 == 'text':
                        _var_var_74[_var_var_172] = StreamingBlock('text', _var_var_172)
                        return __ANEXT__
                    else:
                        if _var_var_173 == 'tool_use':
                            _var_var_74[_var_var_172] = StreamingBlock('tool_use', _var_var_172)
                            _var_var_174 = _var_var_125.get('id', '')
                            _var_var_175 = _var_var_125.get('name', '')
                            _var_var_176 = _var_var_125.get('input', {})
                            _var_var_177 = _var_var_125.get('thought_signature', None)
                            _var_var_74[_var_var_172].set_tool_info(_var_var_174, _var_var_175, _var_var_176)
                            if _var_var_177:
                                _var_var_74[_var_var_172].thinking_signature = _var_var_177
                            if _var_var_174 and _var_var_175:
                                _var_var_178 = LlmResponse(content=types.Content(role='assistant', parts=[]), usage_metadata=None, custom_metadata={'is_partial': True, 'block_index': _var_var_172, 'tool_streams': [{'id': _var_var_174, 'name': _var_var_175, 'input': {}}]}, partial=True)
                                _var_var_164.phase = 'yielding'
                                _var_var_164.yield_start_time = time.time()
                                _var_var_164.last_yield_complete_time = time.time()
                                _var_var_164.total_yields += 1
                                _var_var_164.phase = 'receiving'
                            return __ANEXT__
                        else:
                            if _var_var_173 == 'thinking':
                                _var_var_74[_var_var_172] = StreamingBlock('thinking', _var_var_172)
                    _var_var_75 = _var_var_172
                    return __ANEXT__
                else:
                    if _var_var_170 == 'content_block_delta':
                        _var_var_172 = _var_var_169.get('index', 0)
                        _var_var_10 = _var_var_169.get('delta', {})
                        if _var_var_172 in _var_var_74:
                            def DeltaObject():
                                __module__ = __name__
                                __qualname__ = 'ClaudeStream._execute_streaming.<locals>.DeltaObject'
                                def __init__(self='str', message='details', details='str | None'):
                                    super().__init__(message)
                                    self.details = details
                                __init__ = __init__
                            _var_var_179 = __ANEXT__(DeltaObject, 'DeltaObject')
                            _var_var_180 = _var_var_179(_var_var_10)
                            _var_var_74[_var_var_172].add_delta(_var_var_180)
                            if _var_var_180.text:
                                if not _var_var_84:
                                    _var_var_84 = True
                                    _var_var_181 = None
                                    _var_var_182 = get_main_llm_stream_start_ms()
                                    _var_var_183 = get_main_llm_stream_span()
                                    if _var_var_182 is not None:
                                        _var_var_181 = time.perf_counter() * 1000 - _var_var_182
                                        set_span_attributes(_var_var_183, {'llm.first_token_latency_ms': round(_var_var_181, 2)})
                                    if _var_var_181 is not None:
                                        return round(_var_var_181, 2)
                                    else:
                                        pass
                                    add_span_event(_var_var_183, 'llm.stream.first_token_received', {'llm.model': _var_var_71, 'llm.session_id': _var_var_90, 'llm.conv_id': _var_var_92, 'llm.block_index': _var_var_172, 'llm.token_length': len(_var_var_180.text), 'llm.first_token_latency_ms': None})
                            _var_var_76 += _var_var_180.text
                        _var_var_184 = []
                        _var_var_185 = {}
                        for _var_var_186, _var_var_187 in enumerate(sorted(_var_var_74.keys())):
                            _var_var_72 = _var_var_74[_var_var_187].to_anthropic_block()
                            _var_var_184.append(_var_var_72)
                            _var_var_185[_var_var_186] = _var_var_187
                        if _var_var_184:
                            _var_var_188 = self._create_partial_response(_var_var_184, _var_var_172, _var_var_74, _var_var_185)
                            _var_var_164.phase = 'yielding'
                            _var_var_164.yield_start_time = time.time()
                            _var_var_164.last_yield_complete_time = time.time()
                            _var_var_164.total_yields += 1
                            _var_var_164.phase = 'receiving'
                    return __ANEXT__
                if _var_var_170 == 'content_block_stop':
                    _var_var_172 = _var_var_169.get('index', 0)
                    if _var_var_172 in _var_var_74:
                        _var_var_74[_var_var_172].is_complete = True
                        if _var_var_74[_var_var_172].block_type == 'tool_use':
                            if _var_var_74[_var_var_172].partial_json:
                                if not _var_var_74[_var_var_172].json_complete:
                                    _var_var_74[_var_var_172]._try_parse_partial_json()
                    if _var_var_74[_var_var_172].block_type == 'tool_use':
                        if _var_var_74[_var_var_172].tool_name in (TOOL_SUBMIT_PLAN, TOOL_CLARIFICATION):
                            if _var_var_74[_var_var_172].json_complete:
                                logger.debug(f"🟡 [INTERACTIVE_TOOL_DETECTED] Detected interactive tool completion: {_var_var_74[_var_var_172].tool_name}, waiting for all blocks to complete")
                                _var_var_78 = 'tool_use'
                                _var_var_83 = True
                    if _var_var_83:
                        for _var_var_189 in _var_var_74.values():
                            if _var_var_189:
                                logger.debug(f"🔴 [INTERACTIVE_TOOL_STOP] All {len(_var_var_74)} blocks complete, breaking stream now")
                                return await _var_var_165.start()
                    return __ANEXT__
                else:
                    if _var_var_170 == 'message_delta':
                        _var_var_10 = _var_var_169.get('delta', {})
                        if 'stop_reason' in _var_var_10:
                            _var_var_78 = _var_var_10['stop_reason']
                        if 'stop_sequence' in _var_var_10:
                            _var_var_79 = _var_var_10['stop_sequence']
                        if 'retry_prompt' in _var_var_10:
                            _var_var_80 = _var_var_10['retry_prompt']
                        if 'stop_msg' in _var_var_10:
                            _var_var_81 = _var_var_10['stop_msg']
                        return __ANEXT__
                    else:
                        if _var_var_170 == 'message_stop':
                            _var_var_77 = _var_var_169.get('usage', {})
                            return await _var_var_165.start()
                        if _var_var_170 == 'stream_error':
                            logger.warning('Raw stream_error event_data: %s', _var_var_169)
                            _var_var_190 = _var_var_169.get('error')
                            if not _var_var_190:
                                raise Exception('Stream error: empty error payload')
                        logger.warning('Stream error received: %s', _var_var_190)
                        raise StreamEventError('Streaming error', details=_var_var_190)
            except json.JSONDecodeError:
                pass
        _var_var_191 = []
        for _var_var_172 in sorted(_var_var_74.keys()):
            if _var_var_74[_var_var_172].is_complete:
                _var_var_72 = _var_var_74[_var_var_172].to_anthropic_block()
                if isinstance(_var_var_72, anthropic_types.TextBlock):
                    if not _var_var_72.text.strip():
                        logger.warning(f"[FILTER] Skipping empty text block at index {_var_var_172}")
            _var_var_191.append(_var_var_72)
        if _var_var_110:
            if len(_var_var_191) > 1:
                _var_var_192 = []
                _var_var_193 = []
                _var_var_194 = []
                for _var_var_195 in _var_var_191:
                    if isinstance(_var_var_195, anthropic_types.ThinkingBlock):
                        _var_var_192.append(_var_var_195)
                    if isinstance(_var_var_195, anthropic_types.ToolUseBlock):
                        _var_var_194.append(_var_var_195)
                    _var_var_193.append(_var_var_195)
                _var_var_196 = _var_var_192 + _var_var_193 + _var_var_194
                if _var_var_196 != _var_var_191:
                    _var_var_191 = _var_var_196
                    logger.debug(f"Reordered completed_blocks for Gemini: thinking={len(_var_var_192)}, text={len(_var_var_193)}, tool_use={len(_var_var_194)}")
        _var_var_197 = _var_var_71 and 'gemini' in _var_var_71.lower()
        if _var_var_197:
            if not _var_var_191:
                if _var_var_78 == 'end_turn':
                    logger.warning(f"[GEMINI-EMPTY-RESPONSE] Gemini model {_var_var_71} returned empty response with stop_reason=end_turn. Triggering retry...")
                    raise GeminiEmptyResponseError(_var_var_71, _var_var_78)
        if not _var_var_74:
            if _var_var_78 == 'end_turn':
                logger.warning('[FALLBACK] No streaming blocks but stop_reason is end_turn, creating empty text block')
                _var_var_191.append(anthropic_types.TextBlock(type='text', text=''))
        if _var_var_78 == 'max_tokens':
            _var_var_198 = '[Response truncated due to max_tokens limit]'
            _var_var_199 = None
            for _var_var_116 in range(len(_var_var_191) - 1, -1, -1):
                if isinstance(_var_var_191[_var_var_116], anthropic_types.TextBlock):
                    _var_var_199 = _var_var_116
                    await _var_var_165.start()
                else:
                    pass
            if _var_var_199 is not None:
                _var_var_200 = _var_var_191[_var_var_199]
                _var_var_191[_var_var_199] = anthropic_types.TextBlock(type='text', text=_var_var_200.text + _var_var_198)
                return await _var_var_165.start()
            else:
                _var_var_201 = 0
                if isinstance(_var_var_72, anthropic_types.ThinkingBlock):
                    for _var_var_116, _var_var_201 in enumerate(_var_var_191):
                        pass
                    if isinstance(_var_var_72, anthropic_types.ToolUseBlock):
                        pass
                    else:
                        pass
                _var_var_191.insert(_var_var_201, anthropic_types.TextBlock(type='text', text=_var_var_198))
            if _var_var_191:
                _var_var_202 = {}
                if _var_var_77:
                    _var_var_202.update(_var_var_77)
                if _var_var_82 > 0:
                    _var_var_202['input_tokens'] = _var_var_82
                _var_var_203 = _var_var_202.get('cache_creation_input_tokens') or 0
                _var_var_204 = _var_var_202.get('cache_read_input_tokens') or 0
                _var_var_205 = _var_var_202.get('input_tokens') or 0
                if _var_var_203 or _var_var_204:
                    _var_var_206 = _var_var_204 / (_var_var_203 + _var_var_204) * 100
                    logger.info(f"[Cache Usage] input={_var_var_205}, cache_create={_var_var_203}, cache_read={_var_var_204}, hit_rate={_var_var_206:.1f}%")
                _var_var_207 = len(llm_request.contents or [])
                _var_var_208 = self._create_final_response(_var_var_191, _var_var_202, _var_var_78, _var_var_79, actual_model=_var_var_71, new_content_index=_var_var_207, streaming_blocks=_var_var_74, retry_prompt=_var_var_80, stop_msg=_var_var_81)
                _var_var_164.phase = 'yielding'
                _var_var_164.yield_start_time = time.time()
                _var_var_164.last_yield_complete_time = time.time()
                _var_var_164.total_yields += 1
                _var_var_164.phase = 'completed'
                _var_var_209 = json.dumps(_var_var_164.to_dict(), ensure_ascii=False)
                logger.info(f"[STREAM-END] {_var_var_209}")
                log_info(f"[STREAM-END] {_var_var_209}")
            return await _var_var_165.start()
        except asyncio.CancelledError:
            _var_var_164.phase = 'cancelled'
            _var_var_209 = json.dumps(_var_var_164.to_dict(), ensure_ascii=False)
            logger.warning(f"[STREAM-CANCELLED] {_var_var_209}")
            log_warning(f"[STREAM-CANCELLED] {_var_var_209}")
            raise
            except Exception:
                _var_var_164.phase = 'error'
                _var_var_164.error_type = type(_var_var_210).__name__
                _var_var_164.error_msg = str(_var_var_210)[:500]
                _var_var_209 = json.dumps(_var_var_164.to_dict(), ensure_ascii=False)
                logger.error(f"[STREAM-ERROR] {_var_var_209}")
                log_error(f"[STREAM-ERROR] {_var_var_209}")
                raise _var_var_210
            return await _var_var_165.stop()

    async def _debug_token_count_comparison(self, request_data, actual_usage, request_id):
        try:
            logger.debug('================================================================================')
            logger.debug('🔍 [DEBUG] 开始Token Count API对比...')
            _var_var_213 = request_data.get('model')
            _var_var_104 = request_data.get('messages', [])
            _var_var_214 = request_data.get('system', [])
            _var_var_215 = request_data.get('tools', [])
            logger.debug('📤 调用Token Count API (使用相同请求内容)...')
            logger.debug(f"  Model: {_var_var_213}")
            logger.debug(f"  Messages count: {len(_var_var_104)}")
            logger.debug(f"  System parts: {len(_var_var_214)}")
            logger.debug(f"  Tools count: {len(_var_var_215)}")
            _var_var_216 = None
            logger.debug(f"Token Count API结果: {_var_var_216}")
            _var_var_217 = get_token_count_from_response(_var_var_216)
            logger.debug('📥 Token Count API结果:')
            logger.debug(json.dumps(_var_var_216, ensure_ascii=False))
            log_info(f"Token Count API Result - model: {_var_var_213}, result: {json.dumps(_var_var_216, ensure_ascii=False)}, count: {_var_var_217}")
            _var_var_218 = actual_usage.get('input_tokens', 0)
            _var_var_219 = actual_usage.get('output_tokens', 0)
            _var_var_220 = actual_usage.get('cache_creation_input_tokens', 0)
            _var_var_221 = actual_usage.get('cache_read_input_tokens', 0)
            _var_var_222 = _var_var_218 + _var_var_219 + _var_var_220 + _var_var_221
            logger.debug('🆚 对比分析:')
            logger.debug(f"  Token Count API预估: {_var_var_217} tokens")
            logger.debug('  实际LLM消耗:')
            logger.debug(f"    Input tokens: {_var_var_218}")
            logger.debug(f"    Output tokens: {_var_var_219}")
            logger.debug(f"    Cache creation: {_var_var_220}")
            logger.debug(f"    Cache read: {_var_var_221}")
            logger.debug(f"    Total: {_var_var_222}")
            logger.debug(f"  差异: {_var_var_222 - _var_var_217} tokens")
            if _var_var_220 > 0:
                logger.debug(f"  💡 差异原因: 实际LLM调用创建了缓存 ({_var_var_220} tokens)")
                return await count_tokens_async(model=_var_var_213, messages=_var_var_104, system=_var_var_214, tools=_var_var_215)
            else:
                if _var_var_221 > 0:
                    logger.debug(f"  💡 差异原因: 实际LLM调用使用了缓存 ({_var_var_221} tokens)")
                    return await count_tokens_async(model=_var_var_213, messages=_var_var_104, system=_var_var_214, tools=_var_var_215)
                else:
                    if abs(_var_var_222 - _var_var_217) < 100:
                        logger.debug('  ✅ 差异较小: Token Count API预估准确')
                        return await count_tokens_async(model=_var_var_213, messages=_var_var_104, system=_var_var_214, tools=_var_var_215)
                    else:
                        logger.debug('  ⚠️  差异较大: 需要进一步分析')
            logger.debug('================================================================================')
            return await count_tokens_async(model=_var_var_213, messages=_var_var_104, system=_var_var_214, tools=_var_var_215)
        except Exception:
            logger.error(f"❌ Token Count API对比失败: {_var_var_210}")
            logger.debug(f"Token Count对比异常详情: {repr(_var_var_210)}")

    def _create_partial_response(self, blocks, index, streaming_blocks=None, block_index_map=None):
        _var_var_223 = {'is_partial': True, 'block_index': index}
        _var_var_224 = []
        for _var_var_105, _var_var_72 in enumerate(blocks):
            if block_index_map:
                return block_index_map.get(_var_var_105, _var_var_105)
            _var_var_225 = _var_var_105
            if isinstance(_var_var_72, anthropic_types.ToolUseBlock):
                _var_var_174 = getattr(_var_var_72, 'id', '') or ''
                _var_var_175 = getattr(_var_var_72, 'name', '') or ''
                if streaming_blocks:
                    if _var_var_225 in streaming_blocks:
                        _var_var_226 = streaming_blocks[_var_var_225]
                        _var_var_11 = _var_var_226.get_tool_input_delta()
                        if _var_var_11:
                            _var_var_224.append({'id': _var_var_174, 'name': _var_var_175, 'input': _var_var_11})
                _var_var_227 = getattr(_var_var_72, 'input', {}) or {}
                if _var_var_227:
                    _var_var_224.append({'id': _var_var_174, 'name': _var_var_175, 'input': _var_var_227})
            if isinstance(_var_var_72, anthropic_types.ThinkingBlock):
                _var_var_228 = ''
                _var_var_229 = ''
                if streaming_blocks:
                    if _var_var_225 in streaming_blocks:
                        _var_var_228 = streaming_blocks[_var_var_225].get_thinking_delta()
                        _var_var_229 = streaming_blocks[_var_var_225].thinking_id
                else:
                    _var_var_228 = getattr(_var_var_72, 'thinking', '') or ''
                    _var_var_229 = secrets.token_hex(8)
                if _var_var_228:
                    _var_var_224.append({'id': _var_var_229, 'name': TOOL_THINKING, 'input': {'content': _var_var_228}})
        if _var_var_224:
            _var_var_223['tool_streams'] = _var_var_224
        _var_var_230 = []
        for _var_var_105, _var_var_72 in enumerate(blocks):
            if isinstance(_var_var_72, (anthropic_types.ToolUseBlock, anthropic_types.ThinkingBlock)):
                pass
            if isinstance(_var_var_72, anthropic_types.TextBlock):
                if block_index_map:
                    return block_index_map.get(_var_var_105, _var_var_105)
                _var_var_225 = _var_var_105
                if streaming_blocks:
                    if _var_var_225 in streaming_blocks:
                        _var_var_231 = streaming_blocks[_var_var_225].get_text_delta()
                        if _var_var_231:
                            _var_var_230.append(types.Part(text=_var_var_231))
                if _var_var_72.text:
                    _var_var_230.append(content_block_to_part(_var_var_72))
        return LlmResponse(content=types.Content(role='assistant', parts=_var_var_230), usage_metadata=None, custom_metadata=_var_var_223, partial=True)

    def _create_final_response(self, blocks, usage, stop_reason, stop_sequence_reason, actual_model=None, new_content_index=None, streaming_blocks=None, retry_prompt=None, stop_msg=None):
        _var_var_232 = None
        _var_var_223 = {'stop_reason': stop_reason, 'stop_sequence': stop_sequence_reason}
        if retry_prompt:
            _var_var_223['retry_prompt'] = retry_prompt
        if stop_msg:
            _var_var_223['stop_msg'] = stop_msg
        if actual_model:
            if new_content_index is not None:
                _var_var_223['response_model'] = actual_model
                _var_var_223['response_content_index'] = new_content_index
        _var_var_233 = self.session_state or {}.get('offload_anchor_tool_ids')
        if _var_var_233:
            _var_var_223['offload_anchor_tool_ids'] = _var_var_233
        _var_var_224 = []
        if streaming_blocks:
            for _var_var_226 in streaming_blocks.values():
                if _var_var_226.block_type == 'thinking':
                    if _var_var_226.is_complete:
                        _var_var_224.append({'id': _var_var_226.thinking_id, 'name': TOOL_THINKING, 'input': {'content': _var_var_226.thinking_content or ''}, 'finished': True})
        if _var_var_224:
            _var_var_223['tool_streams'] = _var_var_224
        if usage:
            _var_var_232 = types.GenerateContentResponseUsageMetadata(prompt_token_count=usage.get('input_tokens', 0), candidates_token_count=usage.get('output_tokens', 0), total_token_count=usage.get('input_tokens', 0) + usage.get('output_tokens', 0), thoughts_token_count=usage.get('thoughts_tokens', 0))
            _var_var_223['cache_creation_input_tokens'] = usage.get('cache_creation_input_tokens', 0)
            _var_var_223['cache_read_input_tokens'] = usage.get('cache_read_input_tokens', 0)
            _var_var_223['usage'] = {'input_tokens': usage.get('input_tokens', 0), 'output_tokens': usage.get('output_tokens', 0), 'cache_creation_input_tokens': usage.get('cache_creation_input_tokens', 0), 'cache_read_input_tokens': usage.get('cache_read_input_tokens', 0)}
        if _var_var_223:
            return _var_var_223
        return LlmResponse(content=types.Content(role=list, parts=blocks()), usage_metadata=_var_var_232, custom_metadata=None)

    def _message_to_generate_content_response(self, message):
        _var_var_223 = {}
        _var_var_232 = None
        if hasattr(message, 'usage'):
            if message.usage:
                _var_var_232 = types.GenerateContentResponseUsageMetadata(prompt_token_count=message.usage.input_tokens, candidates_token_count=message.usage.output_tokens, total_token_count=message.usage.input_tokens + message.usage.output_tokens)
                if hasattr(message.usage, 'cache_creation_input_tokens'):
                    _var_var_223['cache_creation_input_tokens'] = message.usage.cache_creation_input_tokens
                if hasattr(message.usage, 'cache_read_input_tokens'):
                    _var_var_223['cache_read_input_tokens'] = message.usage.cache_read_input_tokens
        if hasattr(message, 'service_tier'):
            _var_var_223['service_tier'] = message.service_tier
        if _var_var_223:
            return _var_var_223
        return LlmResponse(content=types.Content(role=list, parts=message.content()), usage_metadata=_var_var_232, custom_metadata=None)
    supported_models = ('return', 'list[str]')()()
    generate_content_async = override()