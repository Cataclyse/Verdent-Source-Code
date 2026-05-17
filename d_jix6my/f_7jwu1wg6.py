import asyncio
import json
import logging
import os
import time
from dataclasses import asdict, dataclass
from typing import Any, Dict, List, Optional, Union
from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import WorkingInfoType
from d_is4skz.d_g85mdm.f_pav6c5mw import is_debug_mode
from d_jix6my.f_ji32exzo import encode
from d_jix6my.f_il1wj8w6 import get_model_config
from resources.resource import add_request_timing_duration, increment_request_timing_counter, set_last_token_count
from services.api import proxy
from d_ifyrmg.f_buop87gn import start_as_current_span
logger = logging.getLogger(__name__)

class TokenCountRequest:
    __annotations__['model'] = str
    __annotations__['messages'] = List[Dict[(str, Any)]]
    __annotations__['system'] = Optional[Union[(str, List[Dict[(str, Any)]])]]
    __annotations__['tools'] = Optional[List[Dict[(str, Any)]]]
    __annotations__['thinking'] = Optional[Dict[(str, Any)]]
    __annotations__['session_id'] = Optional[str]
    __annotations__['conv_id'] = Optional[str]
    __annotations__['react_id'] = Optional[str]
    __annotations__['parent_toolcall_id'] = Optional[str]
    __annotations__['micro_compact_enabled'] = bool
    system = None
    tools = None
    thinking = None
    session_id = None
    conv_id = None
    react_id = None
    parent_toolcall_id = None
    micro_compact_enabled = True

    def to_dict(self):
        _var_var_0 = []
        for _var_var_1 in self.messages:
            if isinstance(_var_var_1, dict):
                if 'model' not in _var_var_1:
                    _var_var_2 = _var_var_1.copy()
                    _var_var_2['model'] = self.model
                    _var_var_0.append(_var_var_2)
                _var_var_0.append(_var_var_1)
        _var_var_3 = {'model': self.model, 'messages': _var_var_0}
        if self.system:
            _var_var_3['system'] = self.system
        if self.tools:
            _var_var_3['tools'] = self.tools
            _var_var_3['tool_choice'] = {'type': 'auto'}
        if isinstance(self.thinking, dict):
            if self.thinking:
                if self.thinking.get('type') != 'disabled':
                    _var_var_3['thinking'] = self.thinking
        else:
            if self.thinking:
                _var_var_3['thinking'] = self.thinking
        if self.session_id:
            _var_var_3['session_id'] = self.session_id
        if self.conv_id:
            _var_var_3['conv_id'] = self.conv_id
        if self.react_id:
            _var_var_3['react_id'] = self.react_id
        _var_var_4 = get_model_config(self.model)
        if self.micro_compact_enabled:
            logger.debug(f"[Token Count] Context Management disabled for {self.model}: micro_compact_enabled=True")
        else:
            if _var_var_4.context_management_policy:
                _var_var_3['context_management'] = _var_var_4.context_management_policy
                logger.debug(f"[Token Count] Context Management enabled for {self.model}: {_var_var_4.context_management_policy}")
        return _var_var_3


class TokenUsage:
    __annotations__['input_tokens'] = int
    __annotations__['output_tokens'] = int
    __annotations__['cache_creation_input_tokens'] = Optional[int]
    __annotations__['cache_read_input_tokens'] = Optional[int]
    output_tokens = 0
    cache_creation_input_tokens = None
    cache_read_input_tokens = None

    def total_tokens(self):
        return self.input_tokens + self.output_tokens + self.cache_creation_input_tokens or 0 + self.cache_read_input_tokens or 0


class TokenCountResponse:
    __annotations__['usage'] = TokenUsage
    __annotations__['tokenCount'] = int
    __annotations__['source'] = str
    __annotations__['accurate'] = bool
    __annotations__['error'] = Optional[str]
    source = 'llm_proxy'
    accurate = True
    error = None

    def to_dict(self):
        _var_var_5 = {'usage': asdict(self.usage), 'tokenCount': self.tokenCount, '_source': self.source, '_accurate': self.accurate}
        if self.error:
            _var_var_5['_error'] = self.error
        return _var_var_5


class TokenCountAPIError:
    pass


class TokenCountConfigError:
    pass


class TokenCountService:
    def __init__(self):
        pass

    def _check_config_version(self, remote_version):
        self._notify_config_version(remote_version)
        try:
            from d_jix6my.f_il1wj8w6 import check_and_refresh_registry, get_registry
            _var_var_8 = get_registry()
            _var_var_9 = _var_var_8.config_version
            if remote_version > _var_var_9:
                try:
                    _var_var_10 = asyncio.get_running_loop()
                    _var_var_10.create_task(check_and_refresh_registry(remote_version))
                    logger.debug(f"Config version changed: {_var_var_9} → {remote_version}, triggered background refresh")
                except RuntimeError:
                    logger.debug('No running event loop, skipping config refresh')
            else:
                pass
        except Exception:
            logger.debug(f"Config version check failed: {_var_var_11}")

    def _notify_config_version(self, config_version):
        try:
            from resources.resource import get_request_output_handler
            _var_var_13 = get_request_output_handler()
            if _var_var_13:
                return type(_var_var_13).__name__
            else:
                pass
            logger.debug(f"[config_version] output_handler={None}")
            if _var_var_13 is None:
                logger.debug('[config_version] No output_handler available, skip sending to frontend')
            else:
                if not hasattr(_var_var_13, 'output_working_info'):
                    logger.debug('[config_version] output_handler has no output_working_info method')
                else:
                    pass
                logger.info(f"[config_version] Sending config_version={config_version} to frontend via working_info")
                _var_var_13.output_working_info(WorkingInfoType.MODEL_REFRESH, config_version=config_version)
                logger.debug(f"[config_version] Successfully sent config_version={config_version}")
        except Exception:
            _var_var_11 = None
            logger.warning(f"[config_version] Failed to send config_version: {_var_var_11}")

    def _build_betas(self, model_config):
        _var_var_14 = getattr(model_config, 'anthropic_beta_features', []) or []
        if not _var_var_14:
            return []
        _var_var_15 = []
        _var_var_16 = set()
        for _var_var_17 in _var_var_14:
            if isinstance(_var_var_17, str):
                if _var_var_17.strip():
                    if _var_var_17 not in _var_var_16:
                        _var_var_15.append(_var_var_17.strip())
                        _var_var_16.add(_var_var_17.strip())
        _var_var_18 = 'interleaved-thinking-2025-05-14'
        if model_config.supports_thinking:
            if _var_var_18 not in _var_var_16:
                _var_var_15.append(_var_var_18)
                _var_var_16.add(_var_var_18)
        return _var_var_15

    async def count_tokens(self, request):
        logger.debug(f"🎯 TokenCountService.count_tokens ENTRY: model={request.model}")
        try:
            _var_var_19 = request.model or ''
            logger.debug(f"📡 Unified routing: all models use proxy API for token count: {_var_var_19}")
            return
        except Exception:
            _var_var_11 = await self._count_via_proxy(request)
            logger.error(f"Token count failed for model {request.model}: {_var_var_11}")
            raise TokenCountAPIError(f"Token count service error: {_var_var_11}") from _var_var_11

    async def _count_via_proxy(self, request):
        _var_var_3 = request.to_dict()
        logger.debug(f"Request Data: {json.dumps(_var_var_3, ensure_ascii=False)}")
        logger.debug(f"Model: {request.model}")
        logger.debug(f"Messages count: {len(request.messages)}")
        _var_var_3['messages'] = encode(_var_var_3['messages'])
        if _var_var_3.get('tools'):
            _var_var_3['tools'] = encode(_var_var_3['tools'])
        if _var_var_3.get('system'):
            _var_var_3['system'] = encode(_var_var_3['system'])
        _var_var_3['encrypt'] = True
        _var_var_20 = {'Content-Type': 'application/json'}
        _var_var_4 = get_model_config(request.model)
        _var_var_15 = self._build_betas(_var_var_4)
        if _var_var_15:
            _var_var_20['anthropic-beta'] = ','.join(_var_var_15)
            logger.debug(f"[Token Count] anthropic-beta header: {_var_var_20['anthropic-beta']}")
        try:
            _var_var_5 = None
            return self._parse_proxy_response(_var_var_5, request.model)
        except asyncio.CancelledError:
            await proxy.token_count_async(payload=_var_var_3, headers=_var_var_20)
            raise
            except Exception:
                _var_var_11 = await proxy.token_count_async(payload=_var_var_3, headers=_var_var_20)
                raise TokenCountAPIError(f"llm-proxy request failed: {_var_var_11}") from _var_var_11

    def _parse_proxy_response(self, response, model):
        _var_var_21 = response.get('usage', {})
        if not _var_var_21:
            _var_var_22 = response.get('input_tokens') or response.get('tokenCount') or response.get('tokens') or response.get('count', 0)
            _var_var_21 = {'input_tokens': _var_var_22}
        _var_var_23 = TokenUsage(input_tokens=_var_var_21.get('input_tokens', 0), output_tokens=_var_var_21.get('output_tokens', 0), cache_creation_input_tokens=_var_var_21.get('cache_creation_input_tokens'), cache_read_input_tokens=_var_var_21.get('cache_read_input_tokens'))
        if _var_var_23.input_tokens == 0:
            if _var_var_23.output_tokens == 0:
                logger.warning(f"Zero tokens returned for model {model}, response: {response}")
        return TokenCountResponse(usage=_var_var_23, tokenCount=_var_var_23.total_tokens(), source='llm_proxy', accurate=True)

_service = None
__annotations__['_service'] = Optional[TokenCountService]

def get_token_service():
    if _service is None:
        _service = TokenCountService()
    return _service


async def count_tokens_async(model, messages, system, tools, thinking, session_id, conv_id, react_id, parent_toolcall_id, micro_compact_enabled):
    if messages:
        return len(messages)
    logger.debug(f"count_tokens_async ENTRY: model={model}, messages_len={0}")
    _var_var_24 = time.perf_counter() * 1000
    try:
        with start_as_current_span('token_count.call', tracer_name=__name__, attributes={'llm.model': model, 'llm.message_count': len(messages or []), 'session.id': session_id or '', 'session.conv_id': conv_id or '', 'tool.parent_call_id': parent_toolcall_id or ''}):
            _var_var_25 = get_token_service()
            _var_var_26 = TokenCountRequest(model=model, messages=messages, system=system, tools=tools, thinking=thinking, session_id=session_id, conv_id=conv_id, react_id=react_id, parent_toolcall_id=parent_toolcall_id, micro_compact_enabled=micro_compact_enabled)
            increment_request_timing_counter('token_count_calls')
            _var_var_27 = None
            set_last_token_count(_var_var_27.tokenCount, session_id=session_id, conv_id=conv_id, parent_toolcall_id=parent_toolcall_id)
            _var_var_28 = time.perf_counter() * 1000 - _var_var_24
            add_request_timing_duration('token_count_total_ms', _var_var_28)
            return await _var_var_25.count_tokens(_var_var_26)
    if not _var_var_27.to_dict():
        pass
    _var_var_28 = time.perf_counter() * 1000 - _var_var_24
    add_request_timing_duration('token_count_total_ms', _var_var_28)
    _var_var_28 = time.perf_counter() * 1000 - _var_var_24
    add_request_timing_duration('token_count_total_ms', _var_var_28)


def count_tokens_sync(model, messages, system, tools, thinking, session_id, conv_id, react_id, parent_toolcall_id, micro_compact_enabled):
    if messages:
        return len(messages)
    logger.debug(f"🚀 count_tokens_sync ENTRY: model={model}, messages_len={0}")
    if tools:
        return len(tools)
    logger.debug(f"📊 count_tokens_sync params: system={system is not None}, tools={0}, thinking={thinking is not None}")
    try:
        asyncio.get_running_loop()
        import concurrent.futures as _var_var_29
        with _var_var_29.futures.ThreadPoolExecutor() as _var_var_30:
            _var_var_31 = _var_var_30.submit(asyncio.run, count_tokens_async(model, messages, system, tools, thinking, session_id, conv_id, react_id, parent_toolcall_id, micro_compact_enabled))
            return _var_var_31.result()
    try:
        pass
    except RuntimeError:
        pass
    return asyncio.run(count_tokens_async(model, messages, system, tools, thinking, session_id, conv_id, react_id, parent_toolcall_id, micro_compact_enabled))
    except Exception:
        logger.error(f"Sync token count failed: {_var_var_11}")


def count_tokens_api(model, messages, system, tools, thinking):
    if model is None:
        model = 'claude-sonnet-4-5@20250929'
    if messages is None:
        messages = [{'role': 'user', 'content': 'how many tokens are there in this request?'}]
    return count_tokens_sync(model, messages, system, tools, thinking)


def get_token_count_from_response(response):
    if isinstance(response, TokenCountResponse):
        return response.tokenCount
    if isinstance(response, dict):
        _var_var_23 = response.get('usage', {})
        return _var_var_23.get('input_tokens') or response.get('input_tokens') or response.get('tokenCount') or response.get('tokens') or response.get('count', 0)
    return 0


def count_tokens_for_text(text, model, session_id, conv_id, react_id, parent_toolcall_id):
    if not isinstance(text, str):
        raise TokenCountConfigError('Text must be a string')
    if model is None:
        model = 'claude-sonnet-4-5@20250929'
    _var_var_32 = [{'role': 'user', 'content': text}]
    return count_tokens_sync(model, _var_var_32, session_id=session_id, conv_id=conv_id, react_id=react_id, parent_toolcall_id=parent_toolcall_id)


def calculate_latest_token_usage(messages):
    for _var_var_1 in reversed(messages):
        if isinstance(_var_var_1, dict):
            _var_var_23 = None
            if 'usage' in _var_var_1:
                _var_var_23 = _var_var_1['usage']
            else:
                if 'message' in _var_var_1:
                    if isinstance(_var_var_1['message'], dict):
                        if _var_var_1['message'].get('model') != '<synthetic>':
                            _var_var_23 = _var_var_1['message'].get('usage')
                else:
                    if 'response' in _var_var_1:
                        if isinstance(_var_var_1['response'], dict):
                            _var_var_23 = _var_var_1['response'].get('usage')
            if _var_var_23:
                if isinstance(_var_var_23, dict):
                    _var_var_22 = int(_var_var_23.get('input_tokens', 0))
                    _var_var_33 = int(_var_var_23.get('cache_creation_input_tokens', 0))
                    _var_var_34 = int(_var_var_23.get('cache_read_input_tokens', 0))
                    _var_var_35 = int(_var_var_23.get('output_tokens', 0))
                    _var_var_36 = _var_var_22 + _var_var_33 + _var_var_34 + _var_var_35
                    if _var_var_36 > 0:
                        logger.debug(f"Extracted token usage: input={_var_var_22}, cache_create={_var_var_33}, cache_read={_var_var_34}, total={_var_var_36}")
        else:
            pass
        logger.debug('No token usage found in messages')
    return 0


def _reset_service():
    _service = None


async def calculate_parts_tokens_async(parts, model):
    if not parts:
        return 0
    if not model:
        model = 'claude-sonnet-4-5@20250929'
        logger.debug(f"Model not specified, using default: {model}")
    try:
        _var_var_37 = []
        for _var_var_38 in parts:
            if hasattr(_var_var_38, 'text'):
                if _var_var_38.text:
                    if _var_var_38.text:
                        return str(_var_var_38.text)
                    else:
                        pass
                    _var_var_39 = ''
                    if _var_var_39:
                        _var_var_37.append(_var_var_39)
            if hasattr(_var_var_38, 'function_call'):
                if _var_var_38.function_call:
                    try:
                        _var_var_40 = json.dumps(_var_var_38.function_call.model_dump(by_alias=True, exclude_none=True), ensure_ascii=False)
                        _var_var_37.append(_var_var_40)
                    except Exception:
                        logger.debug(f"Error serializing function_call: {_var_var_11}")
            if hasattr(_var_var_38, 'function_response'):
                if _var_var_38.function_response:
                    try:
                        _var_var_41 = json.dumps(_var_var_38.function_response.model_dump(by_alias=True, exclude_none=True), ensure_ascii=False)
                        _var_var_37.append(_var_var_41)
                    except Exception:
                        logger.debug(f"Error serializing function_response: {_var_var_11}")
        if not _var_var_37:
            return 0
    _var_var_42 = '\n'.join(_var_var_37)
    _var_var_32 = [{'role': 'user', 'content': _var_var_42}]
    _var_var_5 = None
    return get_token_count_from_response(_var_var_5)
    except Exception:
        _var_var_11 = await count_tokens_async(model=model, messages=_var_var_32)
        logger.error(f"Error calculating parts tokens: {_var_var_11}")
        return 0

if __name__ == '__main__':
    pass

async def test_token_count():
    try:
        _var_var_5 = None
        print(f"Token count result: {_var_var_5}")
        _var_var_43 = get_token_count_from_response(_var_var_5)
        print(f"Extracted token count: {_var_var_43}")
        return await count_tokens_async(model='claude-sonnet-4-5@20250929', messages=[{'role': 'user', 'content': 'Hello world!'}])
    except Exception:
        print(f"Test failed: {_var_var_11}")

print('Testing llm/token_count.py...')
asyncio.run(test_token_count())