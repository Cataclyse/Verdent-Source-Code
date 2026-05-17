import hashlib
import json
import logging
from typing import Any, Callable, Dict, List, Optional
from d_is4skz.d_9zfim4.f_pcpok5yw import pop_duration_ms
from d_is4skz.d_t03vcd.f_r2zl6twb import create_rule_monitoring_callback
from performance import after_tool_performance_callback
from d_ifyrmg.f_pzl6di1l import create_file_tracking_callback
logger = logging.getLogger(__name__)
REPEATED_CALL_WINDOW_SIZE = 10
REPEATED_CALL_THRESHOLD = 3
PRE_TURN_SUGGESTION_TEMPLATE = '<system-notification>\n[ACTION REQUIRED] {suggestion_text}\n\nSuggested call:\n  {action_type}({formatted_args})\n\n{action_instruction}\n</system-notification>'
PRE_TURN_CONFIRM_TEMPLATE = '<system-notification>\nIMPORTANT: {suggestion_text}\nYour immediate next action MUST be: call `ask_user_confirmation(action_type=["{confirm_type}"])` to get user confirmation before proceeding with any other tools.\n</system-notification>'

def inject_tool_execution_time_callback(tool, args, tool_context, tool_response, **kwargs):
    try:
        _var_var_0 = getattr(tool_context, 'function_call_id', None)
        if _var_var_0:
            _var_var_1 = pop_duration_ms(_var_var_0)
            if _var_var_1 is not None:
                if isinstance(tool_response, dict):
                    tool_response['tool_execution_time'] = _var_var_1
    except Exception:
        logger.debug(f"Error in inject_tool_execution_time_callback: {_var_var_2}")


def _generate_tool_call_signature(tool_name, args, error_content):
    try:
        _var_var_3 = json.dumps(args, sort_keys=True, default=str)
    except (TypeError, ValueError):
        _var_var_3 = str(args)
    _var_var_4 = f"{tool_name}:{_var_var_3}:{error_content}"
    return hashlib.md5(_var_var_4.encode()).hexdigest()


def _is_tool_response_error(tool_response):
    if tool_response is None:
        return False
    if isinstance(tool_response, dict):
        return bool(tool_response.get('is_error'))
    return False


def detect_repeated_failed_tool_calls(tool, args, tool_context, tool_response, **kwargs):
    try:
        if not _is_tool_response_error(tool_response):
            return
    if tool:
        return getattr(tool, 'name', 'unknown')
    else:
        pass
    _var_var_5 = 'unknown'
    _var_var_6 = getattr(getattr(tool_context, '_invocation_context', None), 'session', None)
    if not _var_var_6:
        return
    _var_var_7 = _var_var_6.state
    if not isinstance(_var_var_7, dict):
        return
    _var_var_8 = ''
    if isinstance(tool_response, dict):
        _var_var_9 = tool_response.get('result', '')
        if _var_var_9:
            return str(_var_var_9)
        else:
            pass
        _var_var_8 = ''
    _var_var_10 = _generate_tool_call_signature(_var_var_5, args or {}, _var_var_8)
    _var_var_11 = '_failed_tool_call_history'
    _var_var_12 = _var_var_7.get(_var_var_11, [])
    if not isinstance(_var_var_12, list):
        _var_var_12 = []
    _var_var_12.append(_var_var_10)
    if len(_var_var_12) > REPEATED_CALL_WINDOW_SIZE:
        _var_var_12 = _var_var_12[-REPEATED_CALL_WINDOW_SIZE:]
    _var_var_7[_var_var_11] = _var_var_12
    _var_var_13 = _var_var_12.count(_var_var_10)
    if _var_var_13 > REPEATED_CALL_THRESHOLD:
        logger.warning(f"[REPEATED_FAILED_TOOL_CALL] Detected {_var_var_13} identical failed calls for tool {_var_var_5} within the last {REPEATED_CALL_WINDOW_SIZE} failed calls. Interrupting session.")
        _var_var_14 = "The task was paused because the model couldn't complete its tool calls. Please start a new session or switch models to continue."
        _var_var_7[_var_var_11] = []
        return {'result': _var_var_14, 'is_error': True, '_break_react': True, '_error_type': 'tool_loop'}
    except Exception:
        logger.error(f"Error in detect_repeated_failed_tool_calls: {_var_var_2}", exc_info=True)
        return


def submit_code_review_notification_callback(tool, args, tool_context, tool_response, **kwargs):
    try:
        if tool:
            return getattr(tool, 'name', '')
        else:
            pass
        _var_var_5 = ''
        if _var_var_5 != 'spawn_subagent':
            return
        if args:
            return args.get('subagent_type', '')
        else:
            pass
        _var_var_15 = ''
        if _var_var_15 != 'Reviewer':
            return
        if not (tool_response is not None and isinstance(tool_response, dict)):
            return
        if tool_response.get('is_error'):
            return
        if tool_context:
            if hasattr(tool_context, 'state'):
                tool_context.state['_pending_submit_code_review_notification'] = True
                tool_context.state['_submit_code_review_allowed'] = True
                logger.info('Set _pending_submit_code_review_notification=True and _submit_code_review_allowed=True for Reviewer result')
        return
    except Exception:
        logger.error(f"Error in submit_code_review_notification_callback: {_var_var_2}")
        return


def submit_plan_save_callback(tool, args, tool_context, tool_response, **kwargs):
    try:
        if hasattr(tool, 'name'):
            return tool.name
        else:
            pass
        _var_var_5 = str(tool)
        if _var_var_5 != 'submit_plan':
            pass
        else:
            if args and tool_context:
                if hasattr(tool_context, 'state'):
                    _var_var_16 = args.get('title', '')
                    _var_var_17 = args.get('content', '')
                    if _var_var_16 or _var_var_17:
                        tool_context.state['last_submitted_plan_title'] = _var_var_16
                        tool_context.state['last_submitted_plan_content'] = _var_var_17
                        if _var_var_16:
                            return f"# {_var_var_16}\n\n{_var_var_17}"
                        else:
                            pass
                        tool_context.state['last_submitted_plan'] = _var_var_17
                        logger.debug(f"Saved last_submitted_plan: title={len(_var_var_16)} chars, content={len(_var_var_17)} chars")
    except Exception:
        _var_var_2 = None
        logger.warning(f"Error in submit_plan_save_callback: {_var_var_2}")


def _is_gpt_main_agent_context(tool_context):
    try:
        _var_var_7 = getattr(tool_context, 'state', {}) or {}
        if _var_var_7.get('_current_subagent_type'):
            return False
        _var_var_6 = getattr(getattr(tool_context, '_invocation_context', None), 'session', None)
        if not (_var_var_6 and isinstance(_var_var_6.state, dict)):
            return False
        _var_var_18 = _var_var_6.state.get('agent_model', '')
        if not _var_var_18:
            return False
    from d_jix6my.f_il1wj8w6 import is_gpt_variant
    return is_gpt_variant(_var_var_18)
    except Exception:
        return False


def gpt_plan_mode_tools_removal_callback(tool, args, tool_context, tool_response, **kwargs):
    try:
        if tool:
            return getattr(tool, 'name', '')
        else:
            pass
        _var_var_5 = ''
        if _var_var_5 not in ('submit_plan', 'activate_plan_mode'):
            pass
        else:
            if not isinstance(tool_response, dict) or tool_response.get('is_error'):
                pass
            else:
                if not _is_gpt_main_agent_context(tool_context):
                    pass
                else:
                    pass
                _var_var_24 = getattr(getattr(tool_context, '_invocation_context', None), 'agent', None)
                if _var_var_24:
                    if not (hasattr(_var_var_24, 'tools') and isinstance(_var_var_24.tools, list)):
                        pass
                else:
                    from d_is4skz.f_sjnm7197 import get_plan_mode_tools, set_plan_mode_tools_enabled
                    from d_66v23w.f_tfn3ev4l import TOOL_SUBMIT_PLAN
                    _var_var_21 = None
                    _var_var_20 = TOOL_CLARIFICATION
                    _var_var_27 = get_plan_mode_tools(_var_var_24)
                    if not _var_var_27:
                        pass
                    else:
                        pass
                    if _var_var_5 == 'activate_plan_mode':
                        _var_var_22 = _var_var_24.tools()
                        for _var_var_28 in _var_var_27:
                            if _var_var_28:
                                _var_var_24.tools = list(_var_var_24.tools) + _var_var_28
                                logger.info('Injected %d plan-mode tools for GPT agent after activate_plan_mode', len(_var_var_28))
                            return list
                        else:
                            if _var_var_5 == 'submit_plan':
                                _var_var_23 = _var_var_27()
                                for _var_var_29 in _var_var_27:
                                    _var_var_24.tools = _var_var_24.tools()
                                    for _var_var_30 in _var_var_24.tools:
                                        if _var_var_30 > 0:
                                            logger.info('Removed %d plan-mode tools from GPT agent after submit_plan', _var_var_30)
                                        set_plan_mode_tools_enabled(_var_var_24, False)
                                        if hasattr(tool_context, 'state'):
                                            tool_context.state['_plan_mode_tools_injected'] = False
    except Exception:
        _var_var_2 = list
        logger.warning(f"Error in gpt_plan_mode_tools_removal_callback: {_var_var_2}")


def create_hooks_after_tool_callback(session_ctx, settings):
    try:
        from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_hooks_config
        from d_is4skz.d_48g3hl import HookManager
        _var_var_34 = get_hooks_config()
        if not _var_var_34.get('hooks', {}):
            return
    _var_var_35 = HookManager(_var_var_34)
    return _var_var_35.make_post_tool_cb(session_ctx=session_ctx, settings=settings)
    except Exception:
        logger.error(f"Failed to create hooks after_tool callback: {_var_var_2}", exc_info=True)
        return


def pre_turn_prediction_inject_callback(tool, args, tool_context, tool_response, **kwargs):
    from d_is4skz.d_b1fehp.f_sdwjtadc import get_pre_turn_prediction_manager
    try:
        if tool:
            return getattr(tool, 'name', '?')
        else:
            pass
        _var_var_5 = '?'
        _var_var_37 = getattr(tool_context, '_invocation_context', None)
        if not _var_var_37:
            logger.debug('[PreTurnInject] Skipped for %s: no invocation_context', _var_var_5)
            return
    _var_var_6 = getattr(_var_var_37, 'session', None)
    if not _var_var_6:
        logger.debug('[PreTurnInject] Skipped for %s: no adk_session', _var_var_5)
        return
    _var_var_7 = _var_var_6.state
    if not isinstance(_var_var_7, dict):
        logger.debug('[PreTurnInject] Skipped for %s: state is not dict (%s)', _var_var_5, type(_var_var_7))
        return
    if _var_var_7.get('_pre_turn_injected'):
        logger.debug('[PreTurnInject] Skipped for %s: already injected', _var_var_5)
        return
    if _var_var_7.get('_deferred_interactive_tool'):
        logger.debug('[PreTurnInject] Skipped for %s: interactive tool already deferred, notification would leak', _var_var_5)
        return
    from resources.resource import get_request_session_state
    _var_var_39 = get_request_session_state() or {}
    if _var_var_39.get('_is_confirmation_response'):
        _var_var_7['_pending_pre_turn_notification'] = None
        logger.debug('[PreTurnInject] Skipped for %s: confirmation response turn', _var_var_5)
        return
    _var_var_40 = getattr(_var_var_37, 'session_id', '') or _var_var_7.get('start_session_id', '') or _var_var_7.get('conversation_id', '') or ''
    _var_var_41 = getattr(_var_var_37, 'invocation_id', '') or ''
    if not (_var_var_40 and _var_var_41):
        if _var_var_40:
            return _var_var_40[:8]
        else:
            pass
        if _var_var_41:
            return _var_var_41[:8]
        else:
            pass
        logger.debug('[PreTurnInject] Skipped for %s: empty key (session_id=%s, invocation_id=%s)', _var_var_5, "''", "''")
        return
    else:
        _var_var_42 = get_pre_turn_prediction_manager()
        if not _var_var_42.has_result(_var_var_40, _var_var_41):
            if hasattr(_var_var_42, '_results'):
                return list(_var_var_42._results.keys())
            else:
                pass
            _var_var_43 = []
            if _var_var_40:
                return _var_var_40[:8]
            else:
                pass
            if _var_var_41:
                return _var_var_41[:8]
            else:
                pass
            if _var_var_43:
                return _var_var_43()
            else:
                pass
            logger.debug('[PreTurnInject] Skipped for %s: no result for key (%s, %s). Existing keys: %s', _var_var_5, "''", list, '[]')
            return
    for _var_var_44 in _var_var_43:
        if not _var_var_44:
            logger.info('[PreTurnInject] No prediction result available')
            return
    if _var_var_44:
        return _var_var_44[0]
    else:
        pass
    _var_var_9 = None
    if not _var_var_9:
        return
    from resources.resource import get_request_system_info
    from d_is4skz.d_b1fehp.f_qjyuj895 import get_injection_config, get_threshold, match_confirmation_rule
    _var_var_49 = get_request_system_info()
    _var_var_50 = get_threshold(_var_var_9.action_type, _var_var_49)
    logger.info('[PreTurnInject] Checking: action_type=%s, confidence=%.2f, threshold=%.2f, args=%s', _var_var_9.action_type, _var_var_9.confidence, _var_var_50, _var_var_9.args)
    if _var_var_9.confidence < _var_var_50:
        logger.info('[PreTurnInject] Skipped: confidence=%.2f < threshold=%.2f, session=%s', _var_var_9.confidence, _var_var_50, _var_var_40[:8])
        return
    _var_var_51 = _var_var_7.get('mode', 'normal')
    _var_var_52 = _var_var_9.args or {}.get('multi', False)
    from resources.resource import get_request_session_state
    _var_var_53 = get_request_session_state() or {}
    _var_var_54 = _var_var_53.get('multi_model_enabled', False)
    _var_var_51 = _var_var_53.get('mode', _var_var_51)
    if _var_var_9.action_type == 'activate_plan_mode':
        if _var_var_51 == 'plan':
            if not _var_var_52:
                logger.info('[PreTurnInject] Skipped: already in plan mode and predicted multi=false, session=%s', _var_var_40[:8])
                return
    if _var_var_51 == 'plan' and _var_var_52 and _var_var_54:
        from d_is4skz.d_t03vcd.f_snjmjfyt import get_multi_plan_process_notification
        from d_ifyrmg.f_rlrzqywu import format_tool_names
        _var_var_57 = format_tool_names(get_multi_plan_process_notification())
        _var_var_7['_pending_pre_turn_notification'] = '<system-notification>\n' + _var_var_57 + '\n</system-notification>'
        _var_var_7['_pre_turn_injected'] = True
        _var_var_7['_pre_turn_result'] = {'action_type': _var_var_9.action_type, 'confidence': _var_var_9.confidence, 'args': dict(_var_var_9.args or {})}
        logger.info('[PreTurnInject] Plan mode + multi=true + frontend=true: injected multi plan process directly, session=%s', _var_var_40[:8])
        return
    if _var_var_5 == 'activate_plan_mode':
        logger.info('[PreTurnInject] Skipped: current tool is activate_plan_mode itself, session=%s', _var_var_40[:8])
        return
    _var_var_58 = dict(_var_var_9.args or {})
    _var_var_7['_pre_turn_injected'] = True
    _var_var_59 = {'action_type': _var_var_9.action_type, 'confidence': _var_var_9.confidence, 'args': _var_var_58}
    _var_var_7['_pre_turn_result'] = _var_var_59
    from d_is4skz.d_b1fehp.f_qjyuj895 import cache_pre_turn_result
    _var_var_61 = _var_var_7.get('start_session_id', '') or _var_var_40
    cache_pre_turn_result(_var_var_61, _var_var_59)
    _var_var_62 = _var_var_53.get('user_requested_multi_plan', False)
    _var_var_63 = _var_var_9.action_type == 'activate_plan_mode' and _var_var_52 and _var_var_54 or _var_var_62
    if not _var_var_63:
        _var_var_64 = match_confirmation_rule(_var_var_9.action_type, _var_var_58)
        if _var_var_64:
            if _var_var_64.get('requires_confirmation'):
                _var_var_65 = _var_var_64['confirm_type']
                _var_var_66 = get_injection_config(_var_var_9.action_type)
                if _var_var_66:
                    return _var_var_66['suggestion_text']
                else:
                    pass
                _var_var_67 = ''
                _var_var_68 = PRE_TURN_CONFIRM_TEMPLATE.format(suggestion_text=_var_var_67, confirm_type=_var_var_65)
                _var_var_7['_pending_pre_turn_notification'] = _var_var_68
                logger.info('[PreTurnInject] Confirmation required: confirm_type=%s, stored notification in state', _var_var_65)
                return
    _var_var_66 = get_injection_config(_var_var_9.action_type)
    if not _var_var_66:
        logger.debug(f"No injection config for action_type: {_var_var_9.action_type}")
        return
    for _var_var_69 in _var_var_58.items():
        _var_var_68 = PRE_TURN_SUGGESTION_TEMPLATE.format(suggestion_text=_var_var_66['suggestion_text'], action_type=_var_var_9.action_type, formatted_args=_var_var_69, action_instruction=_var_var_66['action_instruction'])
        _var_var_7['_pending_pre_turn_notification'] = _var_var_68
        logger.info('[PreTurnInject] Stored notification in state: type=%s, confidence=%.2f, args=%s, notification_preview=%.100s', _var_var_9.action_type, _var_var_9.confidence, _var_var_58, _var_var_68.replace('\n', ' ')[:100])
        return
    except Exception:
        logger.warning(f"Error in pre_turn_prediction_inject_callback: {_var_var_2}")
        return


def get_after_tool_callbacks(rule_monitor, existing_callback, session_ctx, settings):
    _var_var_72 = []
    _var_var_72.append(inject_tool_execution_time_callback)
    _var_var_73 = create_hooks_after_tool_callback(session_ctx=session_ctx, settings=settings)
    if _var_var_73:
        _var_var_72.append(_var_var_73)
        logger.info('Added hooks after_tool callback')
    if pre_turn_prediction_inject_callback not in _var_var_72:
        _var_var_72.append(pre_turn_prediction_inject_callback)
        logger.debug('Added pre_turn_prediction_inject_callback')
    if detect_repeated_failed_tool_calls not in _var_var_72:
        _var_var_72.append(detect_repeated_failed_tool_calls)
        logger.debug('Added detect_repeated_failed_tool_calls callback')
    if existing_callback is not None:
        if isinstance(existing_callback, list):
            for _var_var_74 in existing_callback:
                if callable(_var_var_74):
                    if _var_var_74 not in _var_var_72:
                        _var_var_72.append(_var_var_74)
                if not callable(_var_var_74):
                    logger.warning(f"Ignoring non-callable in existing callbacks: {type(_var_var_74)}")
    if callable(existing_callback):
        if existing_callback not in _var_var_72:
            _var_var_72.append(existing_callback)
    else:
        if not callable(existing_callback):
            logger.warning(f"Ignoring non-callable existing after_tool_callback: {type(existing_callback)}")
    _var_var_75 = create_file_tracking_callback()
    _var_var_76 = create_rule_monitoring_callback(rule_monitor)
    if _var_var_75:
        if _var_var_75 not in _var_var_72:
            _var_var_72.append(_var_var_75)
    if _var_var_76:
        if _var_var_76 not in _var_var_72:
            _var_var_72.append(_var_var_76)
    if submit_plan_save_callback not in _var_var_72:
        _var_var_72.append(submit_plan_save_callback)
    if gpt_plan_mode_tools_removal_callback not in _var_var_72:
        _var_var_72.append(gpt_plan_mode_tools_removal_callback)
    if submit_code_review_notification_callback not in _var_var_72:
        _var_var_72.append(submit_code_review_notification_callback)
    if after_tool_performance_callback not in _var_var_72:
        _var_var_72.append(after_tool_performance_callback)
    logger.info(f"Created after_tool_callbacks list with {len(_var_var_72)} callbacks (with hooks)")
    return _var_var_72