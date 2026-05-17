import logging
import time
from typing import Any, Callable, List, Optional
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmResponse
from google.genai.types import GenerateContentResponse
from d_k81eg9.f_c1qashh2 import _normalize_state_mapping
from performance import after_model_performance_callback
from d_66v23w.f_fqprom69 import validate_clarification_questions
from d_66v23w.f_tfn3ev4l import DEFERRED_TOOL_RESULT_TOOLS, TOOL_CODE_REVIEW, TOOL_ASK_USER_CONFIRMATION
from d_66v23w.f_sp0hevm4 import validate_submit_plan_args
from d_ifyrmg.f_yygzp20v import add_model_mapping, cap_mapping_range, get_mapping_stats, get_model_by_index
logger = logging.getLogger(__name__)
STATE_MODE_KEY = 'mode'
STATE_LAST_CACHE_HIT_TIMESTAMP_KEY = '_last_cache_hit_timestamp'
STATE_LAST_CACHE_MISS_TRIGGER_TIMESTAMP_KEY = '_last_cache_miss_trigger_timestamp'

def compression_summary_callback(callback_context, llm_response):
    try:
        if _is_summary_already_in_events(callback_context):
            logger.debug('Compression summary already in session.events, skipping')
            _var_var_0 = callback_context.state.get('compression_info', {})
            if isinstance(_var_var_0, dict):
                if _var_var_0.get('is_compressed_summary'):
                    if not _var_var_0.get('persisted'):
                        _var_var_0['persisted'] = True
                        callback_context.state['compression_info'] = _var_var_0
                        logger.debug('Synced persisted=True after idempotency check hit')
    else:
        _var_var_0 = callback_context.state.get('compression_info', {})
        _var_var_1 = callback_context.state.get('compression_data', {})
        if not isinstance(_var_var_0, dict):
            logger.warning(f"compression_info is not dict (type={type(_var_var_0).__name__}), treating as empty dict")
            _var_var_0 = {}
    if not isinstance(_var_var_1, dict):
        logger.warning(f"compression_data is not dict (type={type(_var_var_1).__name__}), treating as empty dict")
        _var_var_1 = {}
    _var_var_2 = _var_var_0.get('is_compressed_summary', False)
    _var_var_3 = _var_var_0.get('persisted', False)
    logger.debug(f"After-model compression check: is_compressed_summary={_var_var_2}, persisted={_var_var_3}")
    if _var_var_3:
        logger.debug('Compression already persisted, skipping')
    else:
        if _var_var_2:
            if _var_var_1:
                logger.debug('Creating compressed summary event via ADK state_delta')
                _var_var_4 = _var_var_1.get('summary_content', '[Compressed conversation summary]')
                _var_var_5 = "<compression_context>\nThis session is being continued from a previous conversation that ran out of context.\n**CRITICAL INSTRUCTION - DO NOT ASK USER WHAT TO DO NEXT:**\n1. Read the 'IMMEDIATE NEXT ACTION' or 'Current State & Next Action' section carefully\n2. If there are pending TODOs or incomplete tasks, EXECUTE THEM IMMEDIATELY\n3. DO NOT stop to ask the user for confirmation or next steps\n4. DO NOT list 'items to confirm' or 'waiting for user' - just proceed with the work\n5. Only stop if the task is genuinely complete or you encounter a blocking error\nLANGUAGE: Identify the user's language from 'Primary Requests and Intents' section in the summary, and continue responding in that same language.\n</compression_context>\n\n" + _var_var_4
                callback_context.state['is_compressed_summary'] = True
                callback_context.state['summary_content'] = _var_var_5
                _var_var_0['persisted'] = True
                callback_context.state['compression_info'] = {'last_compression': _var_var_0.get('last_compression'), 'compression_count': _var_var_0.get('compression_count', 1), 'persisted': True}
                try:
                    if isinstance(callback_context.state, dict):
                        callback_context.state.pop('compression_data', None)
                    else:
                        callback_context.state['compression_data'] = None
                except Exception:
                    logger.debug('Skip compression_data cleanup (state pop not supported)')
            logger.debug('Set state_delta for automatic summary event creation and marked persisted=True')
    else:
        if not _var_var_2:
            logger.debug('No compression this turn, skipping')
    except Exception:
        _var_var_6 = None
        logger.error(f"Compression callback error: {_var_var_6}")


def update_content_model_mapping_callback(callback_context, llm_response):
    try:
        if not llm_response.custom_metadata:
            pass
        else:
            pass
        _var_var_7 = llm_response.custom_metadata.get('offload_anchor_tool_ids')
        if _var_var_7:
            callback_context.state['offload_anchor_tool_ids'] = _var_var_7
        _var_var_8 = llm_response.custom_metadata.get('response_model')
        _var_var_9 = llm_response.custom_metadata.get('response_content_index')
        if _var_var_8:
            if _var_var_9 is None:
                pass
        else:
            _var_var_10 = callback_context.state.get('content_model_mapping', [])
            _var_var_11 = get_model_by_index(_var_var_10, _var_var_9)
            if _var_var_11:
                if _var_var_11 != _var_var_8:
                    _var_var_12 = max(0, _var_var_9 - 1)
                    _var_var_10 = cap_mapping_range(_var_var_10, _var_var_12)
                    logger.info('Model changed (%s -> %s), capped mapping at index %d', _var_var_11, _var_var_8, _var_var_12)
            for _var_var_13 in range(_var_var_9 + 1):
                if get_model_by_index(_var_var_10, _var_var_13) is None:
                    _var_var_10 = add_model_mapping(_var_var_10, _var_var_13, _var_var_8)
            callback_context.state['content_model_mapping'] = _var_var_10
            _var_var_14 = get_mapping_stats(_var_var_10)
            logger.debug(f"Content model mapping updated: format={_var_var_14['format']}, ranges={_var_var_14['range_count']}, total_size={_var_var_14['size']}, latest: index={_var_var_9}, model={_var_var_8}")
    except Exception:
        _var_var_6 = None
        logger.warning(f"update_content_model_mapping_callback error: {_var_var_6}")


def persist_token_budget_usage_callback(callback_context, llm_response):
    def _safe_int(value):
        try:
            return max(int(value or 0), 0)
        except (TypeError, ValueError):
            return 0
    _var_var_15 = _safe_int
    def _extract_response_input_tokens(response):
        _var_var_27 = getattr(response, 'usage_metadata', None)
        _var_var_22 = getattr(response, 'custom_metadata', None) or {}
        _var_var_28 = _safe_int(getattr(_var_var_27, 'prompt_token_count', 0))
        _var_var_29 = _safe_int(_var_var_22.get('cache_creation_input_tokens', 0))
        _var_var_23 = _safe_int(_var_var_22.get('cache_read_input_tokens', 0))
        _var_var_24 = _var_var_22.get('usage', {})
        _var_var_30 = 0
        _var_var_31 = 0
        _var_var_32 = 0
        if isinstance(_var_var_24, dict):
            _var_var_30 = _safe_int(_var_var_24.get('input_tokens', 0))
            _var_var_31 = _safe_int(_var_var_24.get('cache_creation_input_tokens', 0))
            _var_var_32 = _safe_int(_var_var_24.get('cache_read_input_tokens', 0))
        _var_var_33 = _var_var_28 + _var_var_29 + _var_var_23
        _var_var_34 = _var_var_30 + _var_var_31 + _var_var_32
        _var_var_19 = max(_var_var_33, _var_var_34)
        logger.info('persist_token_budget_usage_callback collected input tokens: prompt=%s cache_creation=%s cache_read=%s usage_input=%s usage_cache_creation=%s usage_cache_read=%s final=%s', _var_var_28, _var_var_29, _var_var_23, _var_var_30, _var_var_31, _var_var_32, _var_var_19)
        return _var_var_19
    _var_var_16 = _extract_response_input_tokens
    def _has_response_usage(response):
        _var_var_27 = getattr(response, 'usage_metadata', None)
        if _var_var_27:
            if _safe_int(getattr(_var_var_27, 'prompt_token_count', 0)) > 0 or _safe_int(getattr(_var_var_27, 'candidates_token_count', 0)) > 0:
                return True
        _var_var_22 = getattr(response, 'custom_metadata', None) or {}
        for _var_var_35 in ('cache_creation_input_tokens', 'cache_read_input_tokens'):
            if _safe_int(_var_var_22.get(_var_var_35, 0)) > 0:
                return True
        _var_var_24 = _var_var_22.get('usage', {})
        if isinstance(_var_var_24, dict):
            for _var_var_35 in ('input_tokens', 'output_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens'):
                if _safe_int(_var_var_24.get(_var_var_35, 0)) > 0:
                    return True
        return False
    _var_var_17 = _has_response_usage
    try:
        _var_var_18 = _normalize_token_budget_state(callback_context.state.get('token_budget_state', {}))
        if not (_var_var_18 and _var_var_18.get('enabled')):
            pass
        else:
            _var_var_19 = _var_var_16(llm_response)
            _var_var_20 = _extract_response_output_tokens(llm_response)
            _var_var_21 = _var_var_19 + _var_var_20
            if _var_var_21 <= 0:
                if not _var_var_17(llm_response):
                    logger.info('persist_token_budget_usage_callback skipping token budget update for response without usage data (partial=%s)', bool(getattr(llm_response, 'partial', False)))
            else:
                pass
            _var_var_18['last_response_tokens'] = _var_var_21
            callback_context.state['token_budget_state'] = _var_var_18
            logger.info('persist_token_budget_usage_callback persisted last_response_tokens=%s (input=%s output=%s)', _var_var_21, _var_var_19, _var_var_20)
            _var_var_22 = getattr(llm_response, 'custom_metadata', None) or {}
            _var_var_23 = _var_var_15(_var_var_22.get('cache_read_input_tokens', 0))
            _var_var_24 = _var_var_22.get('usage', {})
            if isinstance(_var_var_24, dict):
                _var_var_23 = max(_var_var_23, _var_var_15(_var_var_24.get('cache_read_input_tokens', 0)))
            _var_var_25 = callback_context.state.get(STATE_MODE_KEY) == 'manager'
            if _var_var_25:
                if _var_var_23 > 0:
                    callback_context.state[STATE_LAST_CACHE_HIT_TIMESTAMP_KEY] = time.time()
                    callback_context.state[STATE_LAST_CACHE_MISS_TRIGGER_TIMESTAMP_KEY] = None
                    logger.info('persist_token_budget_usage_callback recorded cache hit timestamp with cache_read_input_tokens=%s', _var_var_23)
            else:
                logger.info('persist_token_budget_usage_callback skipped cache hit timestamp recording with cache_read_input_tokens=%s, is_manager_mode=%s', _var_var_23, _var_var_25)
    except Exception:
        _var_var_26 = None
        logger.warning(f"persist_token_budget_usage_callback error: {_var_var_26}")


def _check_break_react_tool_in_response(llm_response):
    if not (llm_response.content and llm_response.content.parts):
        return False
    else:
        for _var_var_36 in llm_response.content.parts:
            if hasattr(_var_var_36, 'function_call'):
                if _var_var_36.function_call:
                    _var_var_37 = getattr(_var_var_36.function_call, 'name', '')
                    if _var_var_37 in DEFERRED_TOOL_RESULT_TOOLS:
                        return True
        return False


def _has_preceding_tools(llm_response):
    if not (llm_response.content and llm_response.content.parts):
        return False
    else:
        for _var_var_36 in llm_response.content.parts:
            if hasattr(_var_var_36, 'function_call'):
                if _var_var_36.function_call:
                    _var_var_37 = getattr(_var_var_36.function_call, 'name', '')
                    if _var_var_37 in DEFERRED_TOOL_RESULT_TOOLS:
                        return False
                    return True
        return False


def _filter_redundant_interactive_tools(llm_response):
    if not (llm_response.content and llm_response.content.parts):
        pass
    else:
        _var_var_38 = llm_response.content.parts
        _var_var_39 = []
        for _var_var_36 in _var_var_38:
            _var_var_39.append(_var_var_36)
            if hasattr(_var_var_36, 'function_call'):
                if _var_var_36.function_call:
                    _var_var_37 = getattr(_var_var_36.function_call, 'name', '')
                    if _var_var_37 in DEFERRED_TOOL_RESULT_TOOLS:
                        pass
            else:
                pass
        if len(_var_var_39) < len(_var_var_38):
            _var_var_40 = len(_var_var_38) - len(_var_var_39)
            logger.info(f"Truncated {_var_var_40} parts after interactive tool")
            _var_var_38.clear()
            _var_var_38.extend(_var_var_39)
        return


async def _process_interactive_tools(callback_context, llm_response):
    from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import InstrPrompt
    from d_66v23w.f_tfn3ev4l import TOOL_CLARIFICATION, TOOL_SUBMIT_PLAN, TOOL_MCP_AUTHORIZATION
    try:
        if not (llm_response.content and llm_response.content.parts):
            return False
        _var_var_45 = callback_context._invocation_context.session
        if not _var_var_45:
            logger.warning('[PROCESS_INTERACTIVE] Session not available in callback context')
            return False
    _var_var_46 = []
    for _var_var_36 in llm_response.content.parts:
        if hasattr(_var_var_36, 'function_call'):
            if _var_var_36.function_call:
                _var_var_37 = getattr(_var_var_36.function_call, 'name', '')
                if _var_var_37 in DEFERRED_TOOL_RESULT_TOOLS:
                    _var_var_46.append(_var_var_36.function_call)
    if not _var_var_46:
        return False
    _var_var_47 = _var_var_46[0]
    _var_var_37 = _var_var_47.name
    if _var_var_47.args:
        return dict(_var_var_47.args)
    else:
        pass
    _var_var_48 = {}
    logger.debug('_process_interactive_tools called, func_call.id=%s, tool_name=%s', _var_var_47.id, _var_var_37)
    _var_var_49 = callback_context.state.get('_skip_interactive_tool_results', {})
    if _var_var_47.id in _var_var_49:
        return True
    _var_var_50 = None
    _var_var_51 = InstrPrompt.CLARIFY_TOOL_RESULT_PROMPT
    if _var_var_37 == TOOL_CLARIFICATION:
        _var_var_52 = _var_var_48.get('questions', [])
        _var_var_50 = validate_clarification_questions(_var_var_52)
        if not _var_var_50:
            _var_var_51 = InstrPrompt.CLARIFY_TOOL_RESULT_PROMPT
    else:
        if _var_var_37 == TOOL_SUBMIT_PLAN:
            _var_var_50 = validate_submit_plan_args(_var_var_48)
            if not _var_var_50:
                _var_var_51 = InstrPrompt.PLAN_TOOL_RESULT_PROMPT
                _var_var_53 = _var_var_48.get('title', '')
                _var_var_54 = _var_var_48.get('content', '')
                callback_context.state['last_submitted_plan_title'] = _var_var_53
                callback_context.state['last_submitted_plan_content'] = _var_var_54
                if _var_var_53:
                    return f"# {_var_var_53}\n\n{_var_var_54}"
                else:
                    pass
                callback_context.state['last_submitted_plan'] = _var_var_54
                logger.debug(f"[PROCESS_INTERACTIVE] Saved last_submitted_plan: title={len(_var_var_53)} chars, content={len(_var_var_54)} chars")
    else:
        if _var_var_37 == TOOL_MCP_AUTHORIZATION:
            _var_var_55 = _var_var_48.get('server_name', '').strip()
            if not _var_var_55:
                _var_var_50 = "Missing required parameter 'server_name'"
            else:
                pass
            _var_var_51 = InstrPrompt.MCP_AUTH_TOOL_RESULT_PROMPT
        if _var_var_37 == TOOL_CODE_REVIEW:
            if not callback_context.state.get('_submit_code_review_allowed'):
                _var_var_50 = "submit_code_review tool can only be called after a successful Reviewer subagent execution. You should directly call spawn_subagent with subagent_type='Reviewer' first."
                logger.warning(f"[PROCESS_INTERACTIVE] Blocked unauthorized submit_code_review call. _submit_code_review_allowed={callback_context.state.get('_submit_code_review_allowed')}")
            else:
                pass
            callback_context.state['_submit_code_review_allowed'] = False
            _var_var_51 = InstrPrompt.REVIEW_TOOL_RESULT_PROMPT
            logger.info('[PROCESS_INTERACTIVE] submit_code_review allowed, resetting _submit_code_review_allowed=False')
        if _var_var_37 == TOOL_ASK_USER_CONFIRMATION:
            _var_var_56 = _var_var_48.get('action_type', [])
            if isinstance(_var_var_56, str):
                _var_var_56 = [_var_var_56]
            if not _var_var_56:
                _var_var_50 = "Missing required parameter 'action_type'"
            else:
                pass
            from d_is4skz.d_b1fehp.f_qjyuj895 import get_confirm_type_config, CONFIRM_TYPE_REGISTRY
            from resources.resource import get_request_session_state
            for _var_var_60 in _var_var_56:
                _var_var_61 = get_confirm_type_config(_var_var_60)
                if not _var_var_61:
                    _var_var_62 = ', '.join(CONFIRM_TYPE_REGISTRY.keys())
                    _var_var_50 = f"Unknown confirmation type {_var_var_60}. Valid types: {_var_var_62}"
                else:
                    pass
        if not _var_var_50:
            _var_var_51 = InstrPrompt.CONFIRMATION_TOOL_RESULT_PROMPT
            _var_var_63 = callback_context.state.get('_pre_turn_result', {})
            if isinstance(_var_var_63, dict):
                return _var_var_63.get('args', {})
            else:
                pass
            _var_var_64 = {}
            _var_var_65 = []
            for _var_var_60 in _var_var_56:
                _var_var_66 = get_confirm_type_config(_var_var_60)
                _var_var_65.append({'id': _var_var_60, 'label': _var_var_66['display_title'], 'args': _var_var_64})
            for _var_var_67 in _var_var_64.items():
                _var_var_65.append({'id': 'skip', 'label': 'Skip', 'args': _var_var_67})
                _var_var_68 = {'title': 'For the best results, we recommend using the following features to complete your task.', 'options': _var_var_65}
                _var_var_69 = get_request_session_state() or {}
                _var_var_69['_confirmation_enriched_args'] = _var_var_68
                logger.info('[PROCESS_INTERACTIVE] ask_user_confirmation validated: types=%s, options_count=%d', _var_var_56, len(_var_var_65))
    if _var_var_50:
        logger.debug(f"[PROCESS_INTERACTIVE] Validation failed for {_var_var_37}: {_var_var_50}, allowing react to continue")
        if llm_response.custom_metadata is None:
            llm_response.custom_metadata = {}
        llm_response.custom_metadata['_interactive_tool_validation_failed'] = True
        _var_var_70 = {'result': f"Error: {_var_var_50}", 'is_error': True, '_interactive_tool_error': True}
        _var_var_49 = callback_context.state.get('_skip_interactive_tool_results', {})
        _var_var_49[_var_var_47.id] = _var_var_70
        callback_context.state['_skip_interactive_tool_results'] = _var_var_49
        logger.debug(f"[PROCESS_INTERACTIVE] Set skip signal for function_call {_var_var_47.id}")
        return False
    _var_var_71 = {'result': _var_var_51, 'is_error': False, '_break_react': True}
    _var_var_49 = callback_context.state.get('_skip_interactive_tool_results', {})
    _var_var_49[_var_var_47.id] = _var_var_71
    callback_context.state['_skip_interactive_tool_results'] = _var_var_49
    logger.debug(f"[PROCESS_INTERACTIVE] Set success signal for function_call {_var_var_47.id}")
    return True
    except Exception:
        _var_var_6 = list
        logger.warning(f"[PROCESS_INTERACTIVE] Failed to process interactive tools: {_var_var_6}", exc_info=True)
        return False


async def turn_complete_callback(callback_context, llm_response):
    if llm_response.custom_metadata:
        return llm_response.custom_metadata.get('stop_reason', None)
    _var_var_74 = None
    _var_var_75 = callback_context.state.get('force_continue_after_tool_result', False)
    logger.debug(f"turn_complete_callback: stop_reason={_var_var_74}, force_continue={_var_var_75}")
    if _check_break_react_tool_in_response(llm_response):
        _filter_redundant_interactive_tools(llm_response)
        _var_var_76 = _has_preceding_tools(llm_response)
        if _var_var_76:
            logger.debug('Interactive tool has preceding tools, deferring break to let them execute first')
            _var_var_45 = callback_context._invocation_context.session
            if _var_var_45:
                _var_var_45.state['_deferred_interactive_tool'] = True
            llm_response.turn_complete = False
        _var_var_77 = None
        if _var_var_77:
            logger.info('Break react tool (submit_plan/clarification_tool) validated successfully, letting ADK call before_tool_callback to write tool_result')
            llm_response.turn_complete = False
        logger.info('Interactive tool validation failed, allowing react to continue for retry')
        llm_response.turn_complete = False
    else:
        if _var_var_75:
            logger.info('Forcing conversation to continue due to tool_result detection')
            llm_response.turn_complete = False
            callback_context.state['force_continue_after_tool_result'] = None
        if _var_var_74 == 'end_turn':
            logger.info('Turn marked as complete due to end_turn')
            _var_var_78 = False
            if llm_response.content:
                if llm_response.content.parts:
                    for _var_var_36 in llm_response.content.parts:
                        if hasattr(_var_var_36, 'function_call'):
                            if _var_var_36.function_call:
                                _var_var_78 = True
                        else:
                            pass
            if _var_var_78:
                logger.info('Found tool use in end_turn response, continuing conversation')
                llm_response.turn_complete = False
            llm_response.turn_complete = True
        if _var_var_74 == 'tool_use':
            logger.info('Tool use detected, continuing conversation')
            llm_response.turn_complete = False
        if _var_var_74 is None:
            logger.debug('stop_reason is None, checking other conditions')
            llm_response.turn_complete = False
        logger.debug(f"Other stop_reason: {_var_var_74}, continuing conversation")
        llm_response.turn_complete = False
        return


def _extract_response_output_tokens(llm_response):
    _var_var_27 = getattr(llm_response, 'usage_metadata', None)
    _var_var_22 = getattr(llm_response, 'custom_metadata', None) or {}
    _var_var_79 = 0
    if _var_var_27:
        try:
            _var_var_79 = max(int(getattr(_var_var_27, 'candidates_token_count', 0) or 0), 0)
        except (TypeError, ValueError):
            _var_var_79 = 0
    else:
        pass
    _var_var_80 = 0
    _var_var_24 = _var_var_22.get('usage', {})
    if isinstance(_var_var_24, dict):
        try:
            _var_var_80 = max(int(_var_var_24.get('output_tokens', 0) or 0), 0)
        except (TypeError, ValueError):
            _var_var_80 = 0
    else:
        pass
    return max(_var_var_79, _var_var_80)


def get_after_model_callbacks(existing_callback):
    from d_is4skz.d_qyif0e.f_qliw4rhp import extract_lesson_tags_callback
    _var_var_82 = []
    if existing_callback is not None:
        if isinstance(existing_callback, list):
            for _var_var_83 in existing_callback:
                if callable(_var_var_83):
                    if _var_var_83 not in _var_var_82:
                        _var_var_82.append(_var_var_83)
                if not callable(_var_var_83):
                    logger.warning(f"Ignoring non-callable in existing callbacks: {type(_var_var_83)}")
    if callable(existing_callback):
        if existing_callback not in _var_var_82:
            _var_var_82.append(existing_callback)
    else:
        if not callable(existing_callback):
            logger.warning(f"Ignoring non-callable existing_callback: {type(existing_callback)}")
    if extract_lesson_tags_callback not in _var_var_82:
        _var_var_82.append(extract_lesson_tags_callback)
    if compression_summary_callback not in _var_var_82:
        _var_var_82.append(compression_summary_callback)
    if update_content_model_mapping_callback not in _var_var_82:
        _var_var_82.append(update_content_model_mapping_callback)
    if persist_token_budget_usage_callback not in _var_var_82:
        _var_var_82.append(persist_token_budget_usage_callback)
    if after_model_performance_callback not in _var_var_82:
        _var_var_82.append(after_model_performance_callback)
    if turn_complete_callback not in _var_var_82:
        _var_var_82.append(turn_complete_callback)
    logger.info(f"Created after_model_callbacks list with {len(_var_var_82)} callbacks")
    return _var_var_82


def _is_summary_already_in_events(callback_context):
    try:
        _var_var_45 = callback_context._invocation_context.session
        if not (hasattr(_var_var_45, 'events') and _var_var_45.events):
            return False
        for _var_var_84 in _var_var_45.events[:5]:
            if hasattr(_var_var_84, 'actions'):
                if _var_var_84.actions:
                    _var_var_85 = getattr(_var_var_84.actions, 'state_delta', None)
                    if _var_var_85:
                        if isinstance(_var_var_85, dict):
                            if _var_var_85.get('is_compressed_summary'):
                                logger.debug(f"Found existing summary event (id={_var_var_84.id})")
                                return True
        return False
    except Exception:
        logger.warning(f"Error checking for existing summary in events: {_var_var_6}")
        return False