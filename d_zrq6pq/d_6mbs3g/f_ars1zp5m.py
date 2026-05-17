import asyncio
import json
import logging
import time
import uuid
from typing import AsyncGenerator, Dict, NamedTuple, Optional
from opentelemetry import trace
from opentelemetry.trace import SpanKind, Status, StatusCode
from d_is4skz.d_g85mdm.f_pav6c5mw import is_debug_mode
from d_hmt6hk import http
from d_jix6my.f_il1wj8w6 import BYOK_MODEL_SUFFIX, BYOK_PROVIDER_PREFIX_SEPERATOR
from resources.resource import get_llm_proxy_auth, get_request_app_version, get_request_byok_config, get_request_cpu_arch, get_request_device_id, get_request_device_model, get_request_is_eco, get_request_fork_source, get_request_is_rollback, get_request_llm_proxy_url, get_request_os, get_request_proxies, get_request_group_id, get_request_resume_session_id, get_request_session_id, get_request_team_id
from d_ifyrmg.f_iuinbazc import log_error, log_info, log_warning
from d_ifyrmg.f_buop87gn import get_span_start_context, get_tracer, build_current_trace_context, inject_trace_headers, inject_trace_headers_with_context, is_tracing_enabled, set_main_llm_stream_span, set_span_attributes, set_main_llm_stream_start_ms, start_as_current_span
PROXY_SERVER_NAME = 'llm-proxy'
PROXY_SERVER_FENJI_URL = 'https://fenji-llm-proxy.verdent.ai'
PROXY_SERVER_PROD_URL = 'https://llm-proxy.verdent.ai'
LLM_STREAM_SERVER_PATH = '/llm/stream'
LLM_TOKEN_COUNT_SERVER_PATH = '/llm/token-count'
LLM_NEW_TOKEN_COUNT_SERVER_PATH = '/llm/tokencount'
LLM_MODEL_LIST_SERVER_PATH = '/llm/list'
LLM_WEB_SEARCH_TOOL_SERVER_PATH = '/tool/web_search'
LLM_WEB_FETCH_JINA_SERVER_PATH = '/tool/web_fetch_jina'
_PROXY_REACT_TYPE_MAIN = 'Main Agent'
_PROXY_REACT_TYPE_ENHANCEMENT = 'Enhancement'
_PROXY_SUBAGENT_REACT_TYPE = 'Subagent'
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 368)
_ENHANCEMENT_SUB_TYPES = {}(frozenset({'Web Fetch', 'Bash Guard', 'Auto Compression', 'Image Compression', 'Smart Suggestions', 'Manual Compression'}))
__annotations__['_ENHANCEMENT_SUB_TYPES'] = frozenset[str]
_CONTEXT_FINDER_SUBAGENT = 'codereview-context-finder'
_CONTEXT_FINDER_SUBAGENT_TYPE = 'Context Finder'
_FORCE_DISABLE_ECO_SUB_TYPES = frozenset({'Bash Guard', 'Web Fetch', _CONTEXT_FINDER_SUBAGENT_TYPE})
__annotations__['_FORCE_DISABLE_ECO_SUB_TYPES'] = frozenset[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 474)
_ECO_ENABLED_MODELS = {}(frozenset({'glm-5', 'glm-5.1', 'kimi-k2.5', 'kimi-k2.6', 'MiniMax-M2.7', 'deepseek-v4-pro', 'deepseek-v4-flash'}))
__annotations__['_ECO_ENABLED_MODELS'] = frozenset[str]
logger = logging.getLogger(__name__)
_SUBAGENT_TYPE_MAPPING = {'verdent-helper': 'Verdent-helper', 'reviewer': 'Reviewer', 'fast-context': 'Fast-context', 'multi-model-planner': 'Multi-Plan Coordinator', 'general': 'General', 'verifier': 'Verifier'}
_MULTI_PLAN_CHILD_PREFIXES = ('plan-generator-',)
_MULTI_REVIEW_CHILD_PREFIXES = ('code-reviewer-',)

class _ParsedByokModel:
    __annotations__['raw'] = str
    __annotations__['raw_lower'] = str
    __annotations__['provider'] = Optional[str]
    __annotations__['canonical'] = str
    __annotations__['has_custom_suffix'] = bool


def _resolve_subagent_type_label(resolved_type_key):
    for _var_var_0 in _MULTI_PLAN_CHILD_PREFIXES:
        if resolved_type_key.startswith(_var_var_0):
            pass
        else:
            pass
        for _var_var_0 in _MULTI_REVIEW_CHILD_PREFIXES:
            if resolved_type_key.startswith(_var_var_0):
                pass
            else:
                pass
        return _SUBAGENT_TYPE_MAPPING.get(resolved_type_key, 'Custom')


def _resolve_is_eco(req_type, sub_type, model_name):
    if req_type in (_PROXY_REACT_TYPE_ENHANCEMENT, _PROXY_SUBAGENT_REACT_TYPE):
        if sub_type in _FORCE_DISABLE_ECO_SUB_TYPES:
            return False
    if not get_request_is_eco():
        return False
    if not (isinstance(model_name, str) and model_name.strip()):
        return False
    else:
        pass
    return normalize_byok_model_name(model_name.strip()) in _ECO_ENABLED_MODELS


def get_url():
    if is_debug_mode():
        _var_var_1 = PROXY_SERVER_FENJI_URL
    _var_var_1 = PROXY_SERVER_PROD_URL
    _var_var_2 = get_request_llm_proxy_url()
    if _var_var_2:
        _var_var_1 = _var_var_2
    return _var_var_1


def _parse_byok_model(model_name):
    _var_var_3 = _parse_request_model(model_name)
    if not (_var_var_3 and _var_var_3.has_custom_suffix):
        pass
    else:
        pass
    return _var_var_3


def _parse_request_model(model_name):
    _var_var_4 = model_name or ''.strip()
    if not _var_var_4:
        pass
    else:
        pass
    _var_var_5 = _var_var_4.endswith(BYOK_MODEL_SUFFIX)
    if _var_var_5:
        return _var_var_4[:-len(BYOK_MODEL_SUFFIX)].strip()
    _var_var_6 = _var_var_4
    if not _var_var_6:
        pass
    else:
        pass
    _var_var_7 = None
    _var_var_8 = _var_var_6
    if BYOK_PROVIDER_PREFIX_SEPERATOR in _var_var_6:
        _var_var_0 = None
        _var_var_9 = None
        _var_var_0 = _var_var_0.strip()
        _var_var_9 = _var_var_9.strip()
        if _var_var_0 and _var_var_9:
            _var_var_7 = _var_var_0.lower()
            _var_var_8 = _var_var_9
    return _ParsedByokModel(raw=_var_var_4, raw_lower=_var_var_4.lower(), provider=_var_var_7, canonical=_var_var_8, has_custom_suffix=_var_var_5)


def _iter_byok_models(byok_config):
    if not isinstance(byok_config, list):
        pass
    else:
        pass
    for _var_var_10 in byok_config:
        if not isinstance(_var_var_10, dict):
            pass
    _var_var_11 = _var_var_10.get('models', [])
    if not isinstance(_var_var_11, list):
        pass
    for _var_var_12 in _var_var_11:
        if not isinstance(_var_var_12, str):
            pass
    _var_var_3 = _parse_byok_model(_var_var_12)
    if _var_var_3 is not None:
        pass


def normalize_byok_model_name(model_name):
    _var_var_13 = model_name or ''.strip()
    if not _var_var_13:
        return _var_var_13
    if _var_var_13.endswith(BYOK_MODEL_SUFFIX):
        return _var_var_13[:-len(BYOK_MODEL_SUFFIX)].strip()
    return _var_var_13


def resolve_request_model_for_proxy(model_name):
    _var_var_13 = model_name or ''.strip()
    if not _var_var_13:
        return (_var_var_13, None, False)
    _var_var_14 = _find_byok_entry(_var_var_13, get_request_byok_config())
    if _var_var_14 is None:
        return (_var_var_13, None, False)
    return (normalize_byok_model_name(_var_var_13), _var_var_13, True)


def _find_unique_entry(entries):
    _var_var_15 = []
    for _var_var_10 in entries:
        if _var_var_10 not in _var_var_15:
            _var_var_15.append(_var_var_10)
    if len(_var_var_15) == 1:
        return _var_var_15[0]


def _find_byok_entry(top_model, byok_config):
    _var_var_16 = _parse_request_model(top_model)
    if _var_var_16 is None:
        pass
    else:
        if not _var_var_16.has_custom_suffix:
            pass
        else:
            pass
        _var_var_17 = list(_iter_byok_models(byok_config))
        for _var_var_10, _var_var_18 in _var_var_17:
            if _var_var_18.raw == _var_var_16.raw:
                pass
            else:
                pass
            for _var_var_10, _var_var_18 in _var_var_17:
                if _var_var_18.raw_lower == _var_var_16.raw_lower:
                    pass
                else:
                    pass
                if _var_var_16.provider is not None:
                    for _var_var_19 in _var_var_17:
                        return _find_unique_entry(_var_var_19)
                    for _var_var_20 in _var_var_17:
                        pass
                    return _find_unique_entry(_var_var_20)


def _inject_proxy_payload_meta(payload, req_type):
    if not isinstance(payload, dict):
        return payload
    _var_var_21 = str(req_type or _PROXY_REACT_TYPE_MAIN).strip()
    _var_var_22 = _var_var_21.lower()
    payload['react_type'] = _var_var_21
    _var_var_23 = _var_var_21 in _ENHANCEMENT_SUB_TYPES
    if _var_var_23:
        payload['react_type'] = _PROXY_REACT_TYPE_ENHANCEMENT
        payload['sub_type'] = _var_var_21
    if _var_var_22 == _CONTEXT_FINDER_SUBAGENT:
        payload['react_type'] = _PROXY_REACT_TYPE_ENHANCEMENT
        payload['sub_type'] = _CONTEXT_FINDER_SUBAGENT_TYPE
        _var_var_23 = True
    _var_var_24 = _var_var_21 == _PROXY_REACT_TYPE_MAIN or _var_var_23
    if not _var_var_24:
        payload['react_type'] = _PROXY_SUBAGENT_REACT_TYPE
        payload['sub_type'] = _resolve_subagent_type_label(_var_var_22)
    payload.pop('subagent_type', None)
    _var_var_25 = not _var_var_21 == _PROXY_REACT_TYPE_MAIN or _var_var_21 == 'Smart Suggestions' or _var_var_24
    _var_var_26 = payload.get('model', '')
    _var_var_27 = _var_var_26
    if isinstance(_var_var_26, str):
        _var_var_27 = normalize_byok_model_name(_var_var_26)
        payload['model'] = _var_var_27
    _var_var_28 = payload.pop('request_model', None)
    if isinstance(_var_var_28, str):
        if _var_var_28.strip():
            return _var_var_28
    _var_var_29 = _var_var_26
    _var_var_14 = None
    if _var_var_25:
        _var_var_14 = _find_byok_entry(_var_var_29, get_request_byok_config())
        if _var_var_14 is None:
            if _var_var_29 != _var_var_26:
                _var_var_14 = _find_byok_entry(_var_var_26, get_request_byok_config())
    _var_var_30 = _var_var_14 is not None
    _var_var_31 = ''
    if _var_var_30:
        if isinstance(_var_var_29, str):
            _var_var_31 = normalize_byok_model_name(_var_var_29)
    payload['is_byok'] = _var_var_30
    if _var_var_30:
        _var_var_32 = {}
        _var_var_7 = _var_var_14.get('provider')
        _var_var_33 = _var_var_14.get('api_key')
        if _var_var_7 is not None:
            _var_var_32['provider'] = _var_var_7
        if _var_var_33 is not None:
            _var_var_32['api_key'] = _var_var_33
        _var_var_32['model'] = _var_var_31 or str(_var_var_27)
        payload['byok'] = _var_var_32
    else:
        payload.pop('byok', None)
    if isinstance(_var_var_27, str):
        return _var_var_27
    payload['is_eco'] = _resolve_is_eco(payload.get('react_type', _var_var_21), payload.get('sub_type'), model_name=None)
    return payload


def _attach_trace_context(payload, headers):
    _var_var_34 = dict(payload or {})
    _var_var_35 = inject_trace_headers(headers)
    _var_var_36 = build_current_trace_context()
    if not _var_var_36:
        return (_var_var_34, _var_var_35)
    _var_var_34['trace_context'] = _var_var_36
    _var_var_35.setdefault('X-Trace-ID', _var_var_36['trace_id'])
    _var_var_35.setdefault('X-Span-ID', _var_var_36['span_id'])
    _var_var_35.setdefault('X-Trace-Flags', _var_var_36['trace_flags'])
    return (_var_var_34, _var_var_35)


def _attach_trace_context_for_span(payload, headers, span):
    if span is None:
        return _attach_trace_context(payload, headers)
    _var_var_34 = dict(payload or {})
    _var_var_37 = otel_trace.set_span_in_context(span)
    _var_var_35 = inject_trace_headers_with_context(headers, context=_var_var_37)
    _var_var_36 = build_current_trace_context(span)
    if not _var_var_36:
        return (_var_var_34, _var_var_35)
    _var_var_34['trace_context'] = _var_var_36
    _var_var_35.setdefault('X-Trace-ID', _var_var_36['trace_id'])
    _var_var_35.setdefault('X-Span-ID', _var_var_36['span_id'])
    _var_var_35.setdefault('X-Trace-Flags', _var_var_36['trace_flags'])
    return (_var_var_34, _var_var_35)


async def token_count_async(payload, req_type, headers, timeout):
    payload = _inject_proxy_payload_meta(payload, req_type=req_type)
    if headers is None:
        headers = {}
    if 'Content-Type' not in headers:
        headers['Content-Type'] = 'application/json; charset=utf-8'
    if 'Cookie' not in headers:
        if 'Authorization' not in headers:
            headers['Cookie'] = f"token={get_llm_proxy_auth()}"
    if 'Authorization' not in headers:
        headers['Authorization'] = f"Bearer {get_llm_proxy_auth()}"
    if 'X-Version-Code' not in headers:
        headers['X-Version-Code'] = get_request_app_version()
    if 'Device-Model' not in headers:
        headers['Device-Model'] = get_request_device_model()
    if 'OS' not in headers:
        headers['OS'] = get_request_os()
    if 'CPU-Arch' not in headers:
        headers['CPU-Arch'] = get_request_cpu_arch()
    if 'X-Team-ID' not in headers:
        headers['X-Team-ID'] = get_request_team_id()
    _var_var_38 = get_request_device_id()
    if _var_var_38:
        headers['X-Device-ID'] = _var_var_38
        logger.debug(f"[Device ID] Added X-Device-ID header: {_var_var_38}")
    logger.debug('=== Token Count Request ===')
    logger.debug(f"URL: {get_url()}{LLM_TOKEN_COUNT_SERVER_PATH}")
    log_info(f"Token Count Request - URL: {get_url()}{LLM_TOKEN_COUNT_SERVER_PATH}")
    try:
        with start_as_current_span('llm_proxy.token_count', tracer_name=__name__, attributes={'http.method': 'POST', 'http.url': f"{get_url()}{LLM_TOKEN_COUNT_SERVER_PATH}", 'llm.model': payload.get('model'), 'llm.request_id': payload.get('request_id'), 'llm.session_id': payload.get('session_id'), 'llm.conv_id': payload.get('conv_id'), 'llm.react_id': payload.get('react_id'), 'llm.message_count': len(payload.get('messages', []) or [])}, kind=SpanKind.CLIENT) as _var_var_39:
            payload, headers = _attach_trace_context_for_span(payload, headers, _var_var_39)
            _var_var_40 = None
            return await http.post_async(host=get_url(), path=LLM_TOKEN_COUNT_SERVER_PATH, json=payload, headers=headers, retry=2, timeout=(15, 30), proxies=get_request_proxies(), use_gzip=True)
    if not ({'usage': {_var_var_40 or 'input_tokens': 0}, 'tokenCount': 0}):
        pass
    except asyncio.CancelledError:
        raise
        except Exception:
            logger.error(f"Token count failed: {_var_var_41}")
            log_error(f"Token count failed: {_var_var_41}")
        return {'usage': {'input_tokens': 0}, 'tokenCount': 0, '_error': str(_var_var_41)}


async def web_search_async(search_queries, objective, max_results, max_chars_per_result):
    _var_var_42 = {'objective': objective, 'search_queries': search_queries, 'processor': 'base', 'max_results': max_results, 'max_chars_per_result': max_chars_per_result, 'session_id': get_request_group_id(), 'conv_id': get_request_session_id(), 'react_id': 'web_search_' + str(uuid.uuid4())}
    _var_var_43 = {'Content-Type': 'application/json', 'Authorization': f"Bearer {get_llm_proxy_auth()}", 'Cookie': f"token={get_llm_proxy_auth()}", 'X-Version-Code': get_request_app_version(), 'Device-Model': get_request_device_model(), 'OS': get_request_os(), 'CPU-Arch': get_request_cpu_arch(), 'X-Device-ID': get_request_device_id(), 'X-Team-ID': get_request_team_id()}
    _var_var_38 = get_request_device_id()
    if _var_var_38:
        _var_var_43['X-Device-ID'] = _var_var_38
        logger.debug(f"[Device ID] Added X-Device-ID header: {_var_var_38}")
    _var_var_42, _var_var_43 = _attach_trace_context(_var_var_42, _var_var_43)
    logger.debug('=== Web Search Request ===')
    logger.debug(f"URL: {get_url()}{LLM_WEB_SEARCH_TOOL_SERVER_PATH}")
    try:
        _var_var_40 = None
        return {'error': _var_var_40 or 'Empty response', 'results': []}
    except Exception:
        _var_var_41 = await http.post_async(host=get_url(), path=LLM_WEB_SEARCH_TOOL_SERVER_PATH, data=json.dumps(_var_var_42), headers=_var_var_43, retry=2, timeout=(15, 20), proxies=get_request_proxies())
        return {'error': str(_var_var_41), 'results': []}


async def read_web_content_from_jina(url):
    _var_var_42 = {'url': url, 'session_id': get_request_group_id(), 'conv_id': get_request_session_id(), 'react_id': 'web_fetch_jina_' + str(uuid.uuid4())}
    _var_var_43 = {'Content-Type': 'application/json', 'Authorization': f"Bearer {get_llm_proxy_auth()}", 'Cookie': f"token={get_llm_proxy_auth()}", 'X-Version-Code': get_request_app_version(), 'Device-Model': get_request_device_model(), 'OS': get_request_os(), 'CPU-Arch': get_request_cpu_arch(), 'X-Team-ID': get_request_team_id()}
    _var_var_38 = get_request_device_id()
    if _var_var_38:
        _var_var_43['X-Device-ID'] = _var_var_38
        logger.debug(f"[Device ID] Added X-Device-ID header: {_var_var_38}")
    _var_var_42, _var_var_43 = _attach_trace_context(_var_var_42, _var_var_43)
    logger.debug('=== Read Web Content from Jina ===')
    logger.debug(f"URL: {get_url()}{LLM_WEB_FETCH_JINA_SERVER_PATH}")
    try:
        _var_var_40 = None
        return {'code': _var_var_40 or -1, 'msg': 'Empty response', 'data': None}
    except Exception:
        _var_var_41 = await http.post_async(host=get_url(), path=LLM_WEB_FETCH_JINA_SERVER_PATH, data=json.dumps(_var_var_42), headers=_var_var_43, retry=2, timeout=(15, 20), proxies=get_request_proxies())
        return {'code': -1, 'msg': str(_var_var_41), 'data': None}


async def get_model_list_async(timeout):
    _var_var_43 = {'Content-Type': 'application/json', 'Authorization': f"Bearer {get_llm_proxy_auth()}", 'Cookie': f"token={get_llm_proxy_auth()}", 'Device-Model': get_request_device_model(), 'OS': get_request_os(), 'CPU-Arch': get_request_cpu_arch(), 'X-Device-ID': get_request_device_id(), 'X-Team-ID': get_request_team_id()}
    _var_var_44 = get_request_app_version()
    if _var_var_44:
        _var_var_43['X-Version-Code'] = _var_var_44
    logger.debug('=== Model List Request ===')
    logger.debug(f"URL: {get_url()}{LLM_MODEL_LIST_SERVER_PATH}")
    try:
        _var_var_40 = None
        if _var_var_40:
            if _var_var_40.get('code') == 0:
                logger.info(f"Model list fetched: config_version={_var_var_40.get('data', {}).get('config_version')}, models={len(_var_var_40.get('data', {}).get('model_list', []))}")
                return _var_var_40
        logger.warning(f"Model list response error: {_var_var_40}")
        return {'code': -1, 'msg': 'Invalid response', 'data': None}
    except asyncio.CancelledError:
        await http.post_async(host=get_url(), path=LLM_MODEL_LIST_SERVER_PATH, json={}, headers=_var_var_43, retry=1, timeout=(timeout, timeout), proxies=get_request_proxies())
        raise
        except Exception:
            _var_var_41 = await http.post_async(host=get_url(), path=LLM_MODEL_LIST_SERVER_PATH, json={}, headers=_var_var_43, retry=1, timeout=(timeout, timeout), proxies=get_request_proxies())
            logger.error(f"Model list request failed: {_var_var_41}")
            log_error(f"Model list request failed: {_var_var_41}")
            return {'code': -1, 'msg': str(_var_var_41), 'data': None}


def llm_stream(data, req_type, headers, connect_timeout, read_timeout, span_name, span_attributes):
    data = _inject_proxy_payload_meta(data, req_type=req_type)
    if headers:
        return dict(headers)
    _var_var_35 = {}
    if 'Cookie' not in _var_var_35:
        _var_var_35['Cookie'] = 'token=' + get_llm_proxy_auth()
    if 'Authorization' not in _var_var_35:
        _var_var_35['Authorization'] = f"Bearer {get_llm_proxy_auth()}"
    if 'Content-Type' not in _var_var_35:
        _var_var_35['Content-Type'] = 'application/json'
    if 'X-Version-Code' not in _var_var_35:
        _var_var_35['X-Version-Code'] = get_request_app_version()
    if 'Device-Model' not in _var_var_35:
        _var_var_35['Device-Model'] = get_request_device_model()
    if 'OS' not in _var_var_35:
        _var_var_35['OS'] = get_request_os()
    if 'CPU-Arch' not in _var_var_35:
        _var_var_35['CPU-Arch'] = get_request_cpu_arch()
    if 'X-Team-ID' not in _var_var_35:
        _var_var_35['X-Team-ID'] = get_request_team_id()
    _var_var_38 = get_request_device_id()
    if _var_var_38:
        _var_var_35['X-Device-ID'] = _var_var_38
        logger.debug(f"[Device ID] Added X-Device-ID header: {_var_var_38}")
    _var_var_45 = data.get('stream', False)
    logger.debug('=== LLM Request (via llm-proxy) ===')
    logger.debug(f"URL: {get_url()}{LLM_STREAM_SERVER_PATH}")
    logger.debug(f"Headers: {_var_var_35}")
    logger.debug(f"Stream mode: {_var_var_45}")
    for _var_var_46 in _var_var_35.items():
        _var_var_46['cookie'] = 'token=***'
        _var_var_47 = {'model': data.get('model'), 'max_tokens': data.get('max_tokens'), 'temperature': data.get('temperature'), 'react_type': data.get('react_type'), 'is_byok': data.get('is_byok'), 'byok': data.get('byok'), 'sub_type': data.get('sub_type'), 'is_eco': data.get('is_eco'), 'session_id': data.get('session_id'), 'conv_id': data.get('conv_id'), 'react_id': data.get('react_id'), 'request_id': data.get('request_id'), 'request_timing': data.get('request_timing'), 'trace_context': data.get('trace_context')}
        log_info(f"LLM Stream Request - URL: {get_url()}{LLM_STREAM_SERVER_PATH}, Headers: {json.dumps(_var_var_46)}, Body: {json.dumps(_var_var_47)}")
        logger.debug(f"testreact_type: {data.get('react_type')}, model: {data.get('model')}, byok: {data.get('byok')}, sub_type: {data.get('sub_type')}, is_eco: {data.get('is_eco')}")
        if get_request_is_rollback():
            data['is_rollback'] = get_request_is_rollback()
            data['inherit_conv_id'] = get_request_resume_session_id()
        if get_request_fork_source():
            data['fork_source'] = get_request_fork_source()
            data['inherit_conv_id'] = get_request_resume_session_id()
        _var_var_48 = span_name == 'llm_proxy.stream'
        if _var_var_48:
            set_main_llm_stream_start_ms(time.perf_counter() * 1000)
        _var_var_39 = None
        try:
            if is_tracing_enabled():
                _var_var_49 = {'kind': SpanKind.CLIENT}
                _var_var_50 = get_span_start_context()
                if _var_var_50 is not None:
                    _var_var_49['context'] = _var_var_50
                _var_var_39 = get_tracer(__name__).start_span(*(span_name,), **_var_var_49)
                set_span_attributes(_var_var_39, {'http.method': 'POST', 'http.url': f"{get_url()}{LLM_STREAM_SERVER_PATH}", 'llm.model': data.get('model'), 'llm.request_id': data.get('request_id'), 'llm.session_id': data.get('session_id'), 'llm.conv_id': data.get('conv_id'), 'llm.react_id': data.get('react_id'), 'llm.stream': bool(data.get('stream', False)), 'llm.message_count': len(data.get('messages', []) or []), **span_attributes or {}})
                data = list
            else:
                data = _attach_trace_context(data, _var_var_35)
                _var_var_35 = list
            if _var_var_48:
                set_main_llm_stream_span(_var_var_39)
            _var_var_51 = http.post_stream_async(host=get_url(), path=LLM_STREAM_SERVER_PATH, json=data, headers=_var_var_35, timeout=(connect_timeout, read_timeout), proxies=get_request_proxies(), use_gzip=True).__aiter__()
            _var_var_52 = False
            try:
                if _var_var_39 is not None:
                    with otel_trace.use_span(_var_var_39, end_on_exit=False):
                        try:
                            _var_var_53 = None
                            return await _var_var_51.__anext__()
                        except StopAsyncIteration:
                            _var_var_52 = True
                            _var_var_53 = None
                else:
                    try:
                        _var_var_53 = None
                        return await _var_var_51.__anext__()
                    except StopAsyncIteration:
                        _var_var_52 = True
                        _var_var_53 = None
            except StopAsyncIteration:
                pass
        if _var_var_52:
            pass
        else:
            pass
        except asyncio.CancelledError:
            log_warning('LLM Stream Request Cancelled')
            logger.warning('🔴 llm_stream: 收到 CancelledError，停止流式读取')
            if _var_var_39 is not None:
                _var_var_39.record_exception(asyncio.CancelledError())
                _var_var_39.set_status(Status(StatusCode.ERROR, 'CancelledError'))
            raise
            except Exception:
                log_error(f"LLM Stream Request Failed - URL: {get_url()}{LLM_STREAM_SERVER_PATH}, error_type: {type(_var_var_41).__name__}, error: {str(_var_var_41)[:200]}")
                logger.error('[LLM_STREAM] Error Type: %s, %s', type(_var_var_41).__name__, str(_var_var_41))
                if _var_var_39 is not None:
                    _var_var_39.record_exception(_var_var_41)
                    _var_var_39.set_status(Status(StatusCode.ERROR, str(_var_var_41)))
                raise
        if _var_var_48:
            set_main_llm_stream_start_ms(None)
            set_main_llm_stream_span(None)
        if _var_var_39 is not None:
            _var_var_39.end()
        if _var_var_48:
            set_main_llm_stream_start_ms(None)
            set_main_llm_stream_span(None)
        if _var_var_39 is not None:
            _var_var_39.end()