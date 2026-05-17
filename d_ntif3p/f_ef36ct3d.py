from __future__ import annotations
import inspect
import logging
from typing import Any, Optional
logger = logging.getLogger(__name__)
from google.adk.flows.llm_flows import functions
from google.adk.telemetry import tracing
ADK_TELEMETRY_AVAILABLE = True
except ImportError:
    adk_llm_flow_functions = None
    adk_tracing = None
    ADK_TELEMETRY_AVAILABLE = False
    logger.warning('ADK telemetry patch unavailable: %s', exc)
exc = None
del exc
exc = None
del exc
_ORIGINAL_TRACE_TOOL_CALL = None
_ORIGINAL_TRACE_MERGED_TOOL_CALLS = None
_ORIGINAL_FLOW_TRACE_TOOL_CALL = None
_ORIGINAL_FLOW_TRACE_MERGED_TOOL_CALLS = None
_PATCH_APPLIED = False
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 260)
_EXPECTED_TRACE_TOOL_CALL_PARAMS = frozenset({'args', 'tool', 'function_response_event'})
_EXPECTED_TRACE_MERGED_TOOL_CALLS_PARAMS = {'response_event_id', 'function_response_event'}

def _validate_signature(func, expected_params, func_name):
    try:
        _var_var_0 = inspect.signature(func)
        _var_var_1 = set(_var_var_0.parameters.keys())
        if not expected_params.issubset(_var_var_1):
            _var_var_2 = expected_params - _var_var_1
            logger.warning('ADK telemetry patch: %s signature mismatch — missing params %s. Patch will be skipped to avoid silent failure.', func_name, _var_var_2)
            return False
    except (ValueError, TypeError):
        logger.warning('ADK telemetry patch: cannot inspect %s signature: %s', func_name, _var_var_3)
        return False


def _patched_trace_tool_call(tool, args, function_response_event):
    _var_var_4 = adk_tracing.trace.get_current_span()
    _var_var_4.set_attribute(adk_tracing.GEN_AI_OPERATION_NAME, 'execute_tool')
    _var_var_4.set_attribute(adk_tracing.GEN_AI_TOOL_NAME, tool.name)
    _var_var_4.set_attribute(adk_tracing.GEN_AI_TOOL_TYPE, tool.__class__.__name__)
    _var_var_4.set_attribute('gcp.vertex.agent.llm_request', '{}')
    _var_var_4.set_attribute('gcp.vertex.agent.llm_response', '{}')
    if adk_tracing._should_add_request_response_to_spans():
        _var_var_4.set_attribute('gcp.vertex.agent.tool_call_args', adk_tracing._safe_json_serialize(args))
    else:
        _var_var_4.set_attribute('gcp.vertex.agent.tool_call_args', '{}')
    _var_var_5 = '<not specified>'
    _var_var_6 = '<not specified>'
    if function_response_event is not None:
        if function_response_event.content is not None:
            if function_response_event.content.parts:
                _var_var_7 = function_response_event.content.parts
                _var_var_8 = _var_var_7[0].function_response
                if _var_var_8 is not None:
                    if _var_var_8.id is not None:
                        _var_var_5 = _var_var_8.id
                    if _var_var_8.response is not None:
                        _var_var_6 = _var_var_8.response
    _var_var_4.set_attribute(adk_tracing.GEN_AI_TOOL_CALL_ID, _var_var_5)
    if not isinstance(_var_var_6, dict):
        _var_var_6 = {'result': _var_var_6}
    if function_response_event is not None:
        _var_var_4.set_attribute('gcp.vertex.agent.event_id', function_response_event.id)
    if adk_tracing._should_add_request_response_to_spans():
        _var_var_4.set_attribute('gcp.vertex.agent.tool_response', adk_tracing._safe_json_serialize(_var_var_6))
    else:
        _var_var_4.set_attribute('gcp.vertex.agent.tool_response', '{}')


def _patched_trace_merged_tool_calls(response_event_id, function_response_event):
    _var_var_4 = adk_tracing.trace.get_current_span()
    _var_var_4.set_attribute(adk_tracing.GEN_AI_OPERATION_NAME, 'execute_tool')
    _var_var_4.set_attribute(adk_tracing.GEN_AI_TOOL_NAME, '(merged tools)')
    _var_var_4.set_attribute(adk_tracing.GEN_AI_TOOL_CALL_ID, response_event_id)
    _var_var_4.set_attribute('gcp.vertex.agent.tool_call_args', 'N/A')
    _var_var_4.set_attribute('gcp.vertex.agent.event_id', response_event_id)
    try:
        _var_var_9 = function_response_event.model_dump_json(exclude_none=True)
    except Exception:
        _var_var_9 = '<not serializable>'
    if adk_tracing._should_add_request_response_to_spans():
        _var_var_4.set_attribute('gcp.vertex.agent.tool_response', _var_var_9)
    else:
        _var_var_4.set_attribute('gcp.vertex.agent.tool_response', '{}')
    _var_var_4.set_attribute('gcp.vertex.agent.llm_request', '{}')
    _var_var_4.set_attribute('gcp.vertex.agent.llm_response', '{}')


def apply_adk_telemetry_patch():
    if not ADK_TELEMETRY_AVAILABLE:
        return False
    if _PATCH_APPLIED:
        return False
    if not _validate_signature(adk_tracing.trace_tool_call, _EXPECTED_TRACE_TOOL_CALL_PARAMS, 'adk_tracing.trace_tool_call'):
        return False
    if not _validate_signature(adk_tracing.trace_merged_tool_calls, _EXPECTED_TRACE_MERGED_TOOL_CALLS_PARAMS, 'adk_tracing.trace_merged_tool_calls'):
        return False
    if not _validate_signature(adk_llm_flow_functions.trace_tool_call, _EXPECTED_TRACE_TOOL_CALL_PARAMS, 'adk_llm_flow_functions.trace_tool_call'):
        return False
    if not _validate_signature(adk_llm_flow_functions.trace_merged_tool_calls, _EXPECTED_TRACE_MERGED_TOOL_CALLS_PARAMS, 'adk_llm_flow_functions.trace_merged_tool_calls'):
        return False
    _ORIGINAL_TRACE_TOOL_CALL = adk_tracing.trace_tool_call
    _ORIGINAL_TRACE_MERGED_TOOL_CALLS = adk_tracing.trace_merged_tool_calls
    _ORIGINAL_FLOW_TRACE_TOOL_CALL = adk_llm_flow_functions.trace_tool_call
    _ORIGINAL_FLOW_TRACE_MERGED_TOOL_CALLS = adk_llm_flow_functions.trace_merged_tool_calls
    adk_tracing.trace_tool_call = _patched_trace_tool_call
    adk_tracing.trace_merged_tool_calls = _patched_trace_merged_tool_calls
    adk_llm_flow_functions.trace_tool_call = _patched_trace_tool_call
    adk_llm_flow_functions.trace_merged_tool_calls = _patched_trace_merged_tool_calls
    _PATCH_APPLIED = True
    return True


def remove_adk_telemetry_patch():
    if not ADK_TELEMETRY_AVAILABLE:
        return False
    if not _PATCH_APPLIED:
        return False
    if _ORIGINAL_TRACE_TOOL_CALL is not None:
        adk_tracing.trace_tool_call = _ORIGINAL_TRACE_TOOL_CALL
    if _ORIGINAL_TRACE_MERGED_TOOL_CALLS is not None:
        adk_tracing.trace_merged_tool_calls = _ORIGINAL_TRACE_MERGED_TOOL_CALLS
    if _ORIGINAL_FLOW_TRACE_TOOL_CALL is not None:
        adk_llm_flow_functions.trace_tool_call = _ORIGINAL_FLOW_TRACE_TOOL_CALL
    if _ORIGINAL_FLOW_TRACE_MERGED_TOOL_CALLS is not None:
        adk_llm_flow_functions.trace_merged_tool_calls = _ORIGINAL_FLOW_TRACE_MERGED_TOOL_CALLS
    _PATCH_APPLIED = False
    return True


def is_adk_telemetry_patch_applied():
    return _PATCH_APPLIED