import logging
from typing import Any, Dict, Optional
from d_jix6my.f_f853e7ka import ClaudeStream
from d_jix6my.f_il1wj8w6 import get_model_config
logger = logging.getLogger(__name__)

def create_stream_by_model(model_name, max_tokens, session_state, **kwargs):
    _var_var_0 = get_model_config(model_name)
    if max_tokens is None:
        max_tokens = _var_var_0.default_max_output_tokens
        logger.debug(f"Using model-derived max_tokens for {model_name}: {max_tokens}")
    _var_var_1 = {'model': model_name, 'max_tokens': max_tokens, 'use_beta_api': kwargs.get('use_beta_api', True), 'session_state': session_state}
    if session_state:
        _var_var_2 = session_state.get('ab_params', {})
        if _var_var_2.get('micro_compact_enable', True):
            _var_var_1['micro_compact_enabled'] = True
            logger.info('Micro-Compact enabled: disabling Context Management API')
    if 'beta_features' in kwargs:
        _var_var_1['beta_features'] = kwargs['beta_features']
    else:
        _var_var_1['beta_features'] = ['interleaved-thinking-2025-05-14']
    if 'agent_model' in kwargs:
        _var_var_1['agent_model'] = kwargs['agent_model']
        logger.info(f"Passing agent_model to ClaudeStream: {kwargs['agent_model']}")
    logger.info(f"Creating ClaudeStream for model: {model_name}")
    logger.debug(f"ClaudeStream kwargs: {_var_var_1}")
    return ClaudeStream(**_var_var_1)