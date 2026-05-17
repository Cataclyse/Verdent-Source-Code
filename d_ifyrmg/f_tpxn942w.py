import logging
from pathlib import Path
from typing import Any, Dict, Optional
_token_accumulators = {}
__annotations__['_token_accumulators'] = Dict[(str, Dict[(str, Any)])]
_http_loggers = {}
__annotations__['_http_loggers'] = Dict[(str, logging.Logger)]

def setup_http_logger(session_id, debug_mode, http_log_level):
    if not debug_mode:
        pass
    else:
        pass
    if http_log_level.upper() != 'DEBUG':
        pass
    else:
        if not session_id:
            pass
        else:
            pass
        from d_ifyrmg.f_c6bkisxk import get_session_log_dir
        _var_var_1 = get_session_log_dir(session_id)
        _var_var_2 = _var_var_1 / 'http_requests.log'
        _var_var_3 = logging.getLogger(f"http_logger.{session_id}")
        _var_var_3.setLevel(logging.DEBUG)
        _var_var_3.propagate = False
        if not _var_var_3.handlers:
            _var_var_4 = logging.FileHandler(_var_var_2, encoding='utf-8')
            _var_var_4.setLevel(logging.DEBUG)
            _var_var_5 = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
            _var_var_4.setFormatter(_var_var_5)
            _var_var_3.addHandler(_var_var_4)
    _http_loggers[session_id] = _var_var_3
    _token_accumulators[session_id] = {'total_input_tokens': 0, 'total_output_tokens': 0, 'total_cache_creation_tokens': 0, 'total_cache_read_tokens': 0, 'request_count': 0}


def _is_http_logging_enabled(session_id):
    return session_id in _token_accumulators


def log_token_usage(session_id, usage_data):
    if not _is_http_logging_enabled(session_id):
        pass
    else:
        pass
    _var_var_3 = _http_loggers.get(session_id)
    if not _var_var_3:
        pass
    else:
        pass
    _var_var_6 = _token_accumulators[session_id]
    _var_var_7 = usage_data.get('input_tokens', 0)
    _var_var_8 = usage_data.get('output_tokens', 0)
    _var_var_9 = usage_data.get('cache_creation_input_tokens', 0)
    _var_var_10 = usage_data.get('cache_read_input_tokens', 0)
    __INPLACE___var_var_6['total_input_tokens']__+=___var_var_7__['total_input_tokens'] = _var_var_6
    __INPLACE___var_var_6['total_output_tokens']__+=___var_var_8__['total_output_tokens'] = _var_var_6
    __INPLACE___var_var_6['total_cache_creation_tokens']__+=___var_var_9__['total_cache_creation_tokens'] = _var_var_6
    __INPLACE___var_var_6['total_cache_read_tokens']__+=___var_var_10__['total_cache_read_tokens'] = _var_var_6
    __INPLACE___var_var_6['request_count']__+=__1__['request_count'] = _var_var_6
    _var_var_3.debug(f"TOKEN_USAGE - input: {_var_var_7}, output: {_var_var_8}, cache_creation: {_var_var_9}, cache_read: {_var_var_10}")


def log_session_token_summary(session_id):
    if not _is_http_logging_enabled(session_id):
        pass
    else:
        pass
    _var_var_3 = _http_loggers.get(session_id)
    if not _var_var_3:
        pass
    else:
        pass
    _var_var_6 = _token_accumulators[session_id]
    _var_var_3.info(f"SESSION_SUMMARY - requests: {_var_var_6['request_count']}, total_input: {_var_var_6['total_input_tokens']}, total_output: {_var_var_6['total_output_tokens']}, total_cache_creation: {_var_var_6['total_cache_creation_tokens']}, total_cache_read: {_var_var_6['total_cache_read_tokens']}")


def cleanup_http_logger(session_id):
    if session_id in _http_loggers:
        _var_var_3 = _http_loggers[session_id]
        for _var_var_4 in _var_var_3.handlers[:]:
            _var_var_4.close()
            _var_var_3.removeHandler(_var_var_4)
        # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 212)
    if session_id in _token_accumulators:
        # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 246)