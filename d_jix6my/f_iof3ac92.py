import asyncio
import json
import logging
from typing import Optional
import aiohttp
from d_hmt6hk.d_c69n80.f_dnszwj8e import CONTENT_POLICY_BLOCKED, LLM_API_TIMEOUT, LLM_API_UNAUTHORIZED, LLM_MODEL_TOKEN_LIMIT_EXCEEDED, LLM_RATE_LIMIT_EXCEEDED, LLM_REQ_ERROR, NETWORK_CONNECTION_ERROR, PROXY_ERROR_CODE_TO_SERVER_ERROR_CODE, SERVER_ERROR
logger = logging.getLogger(__name__)

def _parse_stream_event_error(exception):
    _var_var_0 = SERVER_ERROR
    _var_var_1 = str(exception)
    _var_var_2 = str(exception)
    _var_var_3 = getattr(exception, 'details', '')
    if not (_var_var_3 and isinstance(_var_var_3, str)):
        return (_var_var_0, _var_var_1, _var_var_2)
    else:
        _var_var_1 += (' | ') + _var_var_3
        _var_var_2 += (' | ') + _var_var_3
        if 'filtering policy' in _var_var_3:
            _var_var_0 = CONTENT_POLICY_BLOCKED
        if 'overloaded_error' in _var_var_3 or 'rate_limit_exceeded' in _var_var_3:
            _var_var_0 = LLM_RATE_LIMIT_EXCEEDED
        if 'context_length_exceeded' in _var_var_3:
            _var_var_0 = LLM_MODEL_TOKEN_LIMIT_EXCEEDED
    return (_var_var_0, _var_var_1, _var_var_2)


def extract_actual_tokens_from_error(exception):
    if exception is None:
        logger.info('Actual token extraction skipped: exception is None')
    else:
        _var_var_4 = [getattr(exception, 'details', None), getattr(exception, 'response_body', None)]
        _var_var_4.extend(getattr(exception, 'args', ()) or ())
        for _var_var_5 in _var_var_4:
            _var_var_6 = _var_var_5
            if isinstance(_var_var_6, str):
                try:
                    _var_var_6 = json.loads(_var_var_6)
                except (TypeError, ValueError, json.JSONDecodeError):
                    pass
        if not isinstance(_var_var_6, dict):
            pass
    _var_var_7 = _var_var_6.get('input_tokens')
    if isinstance(_var_var_7, int):
        logger.info('Actual token extraction succeeded from payload: actual_tokens=%s', _var_var_7)
        return _var_var_7
    if isinstance(_var_var_7, str):
        if _var_var_7.isdigit():
            logger.info('Actual token extraction succeeded from payload: actual_tokens=%s', _var_var_7)
            return int(_var_var_7)
    logger.warning('Actual token extraction failed: exception_type=%s', type(exception).__name__)


def create_llm_proxy_exception(exception):
    _var_var_0 = SERVER_ERROR
    _var_var_1 = SERVER_ERROR
    _var_var_2 = ''
    if exception is None:
        return Exception({'error_code': _var_var_0, 'message': _var_var_1, 'log_info': _var_var_2})
    if isinstance(exception, aiohttp.ClientResponseError):
        _var_var_8 = exception.status
        _var_var_9 = exception.message or ''
        _var_var_10 = getattr(exception, 'response_body', None)
        if _var_var_8:
            _var_var_2 = f"{_var_var_8} {_var_var_9}".strip()
        else:
            _var_var_2 = _var_var_9
        _var_var_1 = _var_var_2
        _var_var_11 = None
        if _var_var_10:
            try:
                _var_var_11 = json.loads(_var_var_10)
            except (ValueError, json.JSONDecodeError):
                if _var_var_2:
                    _var_var_2 = f"{_var_var_2} | raw_body={_var_var_10}"
                else:
                    _var_var_2 = f"raw_body={_var_var_10}"
        else:
            pass
    if _var_var_8 == 400:
        _var_var_0 = LLM_REQ_ERROR
    else:
        if _var_var_8 == 401:
            _var_var_0 = LLM_API_UNAUTHORIZED
        else:
            if _var_var_8 in frozenset({429, 502, 503, 504}):
                _var_var_0 = LLM_RATE_LIMIT_EXCEEDED
            else:
                if _var_var_8 == 500:
                    if isinstance(_var_var_11, dict):
                        if _var_var_11.get('error_code'):
                            _var_var_12 = PROXY_ERROR_CODE_TO_SERVER_ERROR_CODE.get(_var_var_11.get('error_code', SERVER_ERROR))
                            if _var_var_12:
                                _var_var_0 = _var_var_12
                    if isinstance(_var_var_11, dict):
                        if _var_var_11.get('msg'):
                            _var_var_2 = _var_var_11.get('msg')
                            _var_var_1 = _var_var_11.get('msg', '')
    _var_var_13 = {'error_code': _var_var_0, 'message': _var_var_1, 'log_info': _var_var_2}
    if isinstance(_var_var_11, dict):
        _var_var_14 = _var_var_11.get('input_tokens')
        if isinstance(_var_var_14, int):
            _var_var_13['input_tokens'] = _var_var_14
        if isinstance(_var_var_14, str):
            if _var_var_14.isdigit():
                _var_var_13['input_tokens'] = int(_var_var_14)
    else:
        pass
    return Exception(_var_var_13)
    if type(exception).__name__ == 'StreamEventError':
        _var_var_0, _var_var_1, _var_var_2 = _parse_stream_event_error(exception)
        return Exception({'error_code': _var_var_0, 'message': _var_var_1, 'log_info': _var_var_2})
    _var_var_2 = str(exception)
    _var_var_1 = _var_var_2
    if 'connection reset by peer' in _var_var_2.lower():
        _var_var_0 = LLM_RATE_LIMIT_EXCEEDED
    if 'visibility check was unavailable' in _var_var_2.lower():
        _var_var_0 = LLM_RATE_LIMIT_EXCEEDED
    if type(exception).__name__ == 'GeminiEmptyResponseError':
        _var_var_0 = LLM_RATE_LIMIT_EXCEEDED
    if isinstance(exception, (aiohttp.ServerTimeoutError, asyncio.TimeoutError)):
        _var_var_0 = LLM_API_TIMEOUT
        _var_var_1 = LLM_API_TIMEOUT
    if isinstance(exception, aiohttp.ClientPayloadError):
        _var_var_0 = NETWORK_CONNECTION_ERROR
        _var_var_1 = NETWORK_CONNECTION_ERROR
    if isinstance(exception, aiohttp.ClientConnectionError):
        _var_var_0 = NETWORK_CONNECTION_ERROR
        _var_var_1 = NETWORK_CONNECTION_ERROR
    if isinstance(exception, ConnectionResetError):
        _var_var_0 = NETWORK_CONNECTION_ERROR
        _var_var_1 = NETWORK_CONNECTION_ERROR
    if hasattr(exception, '__module__'):
        if 'tenacity' in str(exception.__module__):
            _var_var_0 = NETWORK_CONNECTION_ERROR
            _var_var_1 = 'All retry attempts failed'
    return Exception({'error_code': _var_var_0, 'message': _var_var_1, 'log_info': _var_var_2})