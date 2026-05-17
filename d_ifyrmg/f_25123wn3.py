import logging
from typing import Dict, Any, Optional, Union
logger = logging.getLogger(__name__)

def extract_usage_from_response(response):
    if not response:
        return
    try:
        if hasattr(response, 'usage'):
            if response.usage:
                return _normalize_usage_dict(response.usage)
        if isinstance(response, dict):
            if 'usage' in response:
                return _normalize_usage_dict(response['usage'])
            if 'response' in response:
                if isinstance(response['response'], dict):
                    _var_var_0 = response['response'].get('usage')
                    if _var_var_0:
                        return _normalize_usage_dict(_var_var_0)
        if hasattr(response, 'content'):
            if response.content:
                if isinstance(response.content, list):
                    return response.content
                else:
                    pass
                _var_var_1 = [response.content]
                for _var_var_2 in reversed(_var_var_1):
                    if hasattr(_var_var_2, 'usage'):
                        if _var_var_2.usage:
                            _normalize_usage_dict(_var_var_2.usage)
        logger.debug('No usage information found in response')
        return
    except Exception:
        logger.warning(f"Failed to extract usage from response: {_var_var_3}")
        return


def _normalize_usage_dict(usage):
    try:
        if hasattr(usage, '__dict__'):
            _var_var_4 = usage.__dict__
        else:
            if hasattr(usage, 'to_dict'):
                _var_var_4 = usage.to_dict()
            else:
                if isinstance(usage, dict):
                    _var_var_4 = usage
                else:
                    logger.warning(f"Unknown usage format: {type(usage)}")
                    return
        _var_var_5 = {}
        _var_var_5['input_tokens'] = _extract_int_field(_var_var_4, ['input_tokens', 'inputTokens', 'prompt_tokens', 'input_token_count'], 0)
        _var_var_5['output_tokens'] = _extract_int_field(_var_var_4, ['output_tokens', 'outputTokens', 'completion_tokens', 'output_token_count'], 0)
        _var_var_6 = _extract_int_field(_var_var_4, ['cache_creation_input_tokens', 'cacheCreationInputTokens', 'cache_creation_tokens'])
        if _var_var_6 is not None:
            _var_var_5['cache_creation_input_tokens'] = _var_var_6
        _var_var_7 = _extract_int_field(_var_var_4, ['cache_read_input_tokens', 'cacheReadInputTokens', 'cache_read_tokens'])
        if _var_var_7 is not None:
            _var_var_5['cache_read_input_tokens'] = _var_var_7
        _var_var_8 = _var_var_5['input_tokens'] + _var_var_5['output_tokens'] + _var_var_5.get('cache_creation_input_tokens', 0) + _var_var_5.get('cache_read_input_tokens', 0)
        _var_var_5['total_tokens'] = _var_var_8
        logger.debug(f"Normalized usage: {_var_var_5}")
        return _var_var_5
    except Exception:
        logger.error(f"Failed to normalize usage dict: {_var_var_3}")
        return


def _extract_int_field(data, field_names, default):
    for _var_var_9 in field_names:
        if _var_var_9 in data:
            try:
                _var_var_10 = data[_var_var_9]
                if isinstance(_var_var_10, (int, float)):
                    int(_var_var_10)
                if isinstance(_var_var_10, str):
                    if _var_var_10.isdigit():
                        int(_var_var_10)
                else:
                    pass
            except (ValueError, TypeError):
                pass
        else:
            pass
    return default


def create_usage_info(input_tokens, output_tokens, cache_creation_tokens, cache_read_tokens):
    _var_var_11 = {'input_tokens': input_tokens, 'output_tokens': output_tokens, 'total_tokens': input_tokens + output_tokens}
    if cache_creation_tokens is not None:
        _var_var_11['cache_creation_input_tokens'] = cache_creation_tokens
        __INPLACE___var_var_11['total_tokens']__+=__cache_creation_tokens__['total_tokens'] = _var_var_11
    if cache_read_tokens is not None:
        _var_var_11['cache_read_input_tokens'] = cache_read_tokens
        __INPLACE___var_var_11['total_tokens']__+=__cache_read_tokens__['total_tokens'] = _var_var_11
    return _var_var_11