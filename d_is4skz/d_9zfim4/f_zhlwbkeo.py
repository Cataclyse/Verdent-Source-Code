import asyncio
import logging
from concurrent.futures import ThreadPoolExecutor
from typing import Any, Callable, List, Optional
from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import InstrPrompt
from d_is4skz.d_9zfim4.f_pcpok5yw import record_start
from d_is4skz.d_g85mdm import get_configured_settings
from d_is4skz.d_d9l768 import SessionContext, SessionManager
from performance import before_tool_performance_callback
from d_66v23w import BASE_TOOL_CLASSES
from d_66v23w.f_fqprom69 import validate_clarification_questions
from d_66v23w.f_tfn3ev4l import DEFERRED_TOOL_RESULT_TOOLS, TOOL_ACTIVATE_PLAN_MODE, TOOL_ASK_USER_CONFIRMATION, TOOL_BASH, TOOL_CLARIFICATION, TOOL_GEMINI_SHELL, TOOL_SUBMIT_PLAN, TOOL_TASK
from d_66v23w.f_3iy2cm83 import create_diff_tool
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_CODEX, TOOLS_DESCRIPTION_GEMINI, TOOLS_DESCRIPTION_LEGACY
from d_66v23w.f_sp0hevm4 import validate_submit_plan_args
logger = logging.getLogger(__name__)

def before_tool_execution_logger(tool, args, tool_context):
    try:
        _var_var_0 = getattr(tool, 'name', 'unknown')
        _var_var_1 = getattr(tool_context, 'function_call_id', 'unknown')
        logger.debug(f"[BEFORE_TOOL_EXECUTION] Tool {_var_var_0} (id={_var_var_1}) about to execute with args: {list(args.keys())}")
        return
    except Exception:
        logger.error(f"Error in before_tool_execution_logger: {_var_var_2}", exc_info=True)
        return


def record_tool_start_time_callback(tool, args, tool_context):
    try:
        _var_var_1 = getattr(tool_context, 'function_call_id', None)
        if _var_var_1:
            record_start(_var_var_1)
    except Exception:
        logger.debug(f"Error in record_tool_start_time_callback: {_var_var_2}")


def intercept_deferred_interactive_tool(tool, args, tool_context):
    try:
        _var_var_0 = getattr(tool, 'name', '')
        if _var_var_0 not in DEFERRED_TOOL_RESULT_TOOLS:
            return
        _var_var_3 = getattr(getattr(tool_context, '_invocation_context', None), 'session', None)
        if not _var_var_3:
            return
    if isinstance(_var_var_3.state, dict):
        return _var_var_3.state
    else:
        pass
    _var_var_4 = {}
    if not _var_var_4.get('_deferred_interactive_tool'):
        return
    _var_var_3.state['_deferred_interactive_tool'] = None
    _var_var_5 = None
    _var_var_6 = InstrPrompt.CLARIFY_TOOL_RESULT_PROMPT
    if _var_var_0 == TOOL_CLARIFICATION:
        _var_var_7 = args.get('questions', [])
        _var_var_5 = validate_clarification_questions(_var_var_7)
        if not _var_var_5:
            _var_var_6 = InstrPrompt.CLARIFY_TOOL_RESULT_PROMPT
    else:
        if _var_var_0 == TOOL_SUBMIT_PLAN:
            _var_var_5 = validate_submit_plan_args(args)
            if not _var_var_5:
                _var_var_6 = InstrPrompt.PLAN_TOOL_RESULT_PROMPT
                _var_var_8 = args.get('title', '')
                _var_var_9 = args.get('content', '')
                if _var_var_8 or _var_var_9:
                    _var_var_3.state['last_submitted_plan_title'] = _var_var_8
                    _var_var_3.state['last_submitted_plan_content'] = _var_var_9
                    if _var_var_8:
                        return f"# {_var_var_8}\n\n{_var_var_9}"
                    else:
                        pass
                    _var_var_3.state['last_submitted_plan'] = _var_var_9
    else:
        if _var_var_0 == TOOL_ASK_USER_CONFIRMATION:
            _var_var_10 = args.get('action_type', [])
            if isinstance(_var_var_10, str):
                _var_var_10 = [_var_var_10]
            if not _var_var_10:
                _var_var_5 = "Missing required parameter 'action_type'"
            else:
                pass
            from d_is4skz.d_b1fehp.f_qjyuj895 import get_confirm_type_config, CONFIRM_TYPE_REGISTRY
            for _var_var_13 in _var_var_10:
                _var_var_14 = get_confirm_type_config(_var_var_13)
                if not _var_var_14:
                    _var_var_15 = ', '.join(CONFIRM_TYPE_REGISTRY.keys())
                    _var_var_5 = f"Unknown confirmation type {_var_var_13}. Valid types: {_var_var_15}"
                else:
                    pass
        if not _var_var_5:
            _var_var_6 = InstrPrompt.CONFIRMATION_TOOL_RESULT_PROMPT
    if _var_var_5:
        logger.debug(f"[INTERCEPT_DEFERRED] Validation failed for {_var_var_0}: {_var_var_5}")
        return {'result': _var_var_5, 'is_error': True, '_interactive_tool_error': True}
    logger.debug(f"[INTERCEPT_DEFERRED] Intercepted deferred interactive tool: {_var_var_0}")
    return {'result': _var_var_6, 'is_error': False, '_break_react': True}
    except Exception:
        logger.error(f"Error in intercept_deferred_interactive_tool: {_var_var_2}", exc_info=True)
        return


def skip_preprocessed_interactive_tool(tool, args, tool_context):
    try:
        _var_var_1 = getattr(tool_context, 'function_call_id', None)
        if not _var_var_1:
            return
    _var_var_3 = getattr(getattr(tool_context, '_invocation_context', None), 'session', None)
    if not _var_var_3:
        return
    if isinstance(_var_var_3.state, dict):
        return _var_var_3.state
    else:
        pass
    _var_var_4 = {}
    _var_var_16 = _var_var_4.get('_skip_interactive_tool_results', {})
    if _var_var_1 in _var_var_16:
        _var_var_0 = getattr(tool, 'name', 'unknown')
        _var_var_17 = _var_var_16[_var_var_1]
        _var_var_18 = _var_var_17.get('is_error', False)
        logger.debug(f"[BEFORE_TOOL] Returning pre-set result for interactive tool: name={_var_var_0}, id={_var_var_1}, is_error={_var_var_18}")
        # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 494)
        if _var_var_16:
            _var_var_3.state['_skip_interactive_tool_results'] = _var_var_16
            return _var_var_1
        else:
            _var_var_3.state['_skip_interactive_tool_results'] = None
        return _var_var_17
    except Exception:
        _var_var_2 = _var_var_1
        logger.error(f"Error in skip_preprocessed_interactive_tool: {_var_var_2}", exc_info=True)
        return


def submit_code_review_tool_guard(tool, args, tool_context):
    try:
        _var_var_0 = getattr(tool, 'name', '')
        if _var_var_0 != 'submit_code_review':
            return
        _var_var_3 = getattr(getattr(tool_context, '_invocation_context', None), 'session', None)
        if not _var_var_3:
            return
    if isinstance(_var_var_3.state, dict):
        return _var_var_3.state
    else:
        pass
    _var_var_4 = {}
    if not _var_var_4.get('_submit_code_review_allowed'):
        logger.warning(f"[BEFORE_TOOL] Blocked unauthorized submit_code_review call. _submit_code_review_allowed={_var_var_4.get('_submit_code_review_allowed')}")
        return {'result': "Error: submit_code_review tool can only be called after a successful Reviewer subagent execution. Please call spawn_subagent with subagent_type='Reviewer' first.", 'is_error': True}
    if hasattr(tool_context, 'state'):
        tool_context.state['_submit_code_review_allowed'] = False
        logger.info('[BEFORE_TOOL] submit_code_review allowed, resetting _submit_code_review_allowed=False')
    except Exception:
        logger.error(f"Error in submit_code_review_tool_guard: {_var_var_2}", exc_info=True)
        return


def wait_for_complete_args_interceptor(tool, args, tool_context):
    try:
        _var_var_0 = getattr(tool, 'name', 'unknown')
        if not args or len(args) == 0:
            logger.debug(f"[BEFORE_TOOL] Tool {_var_var_0} called with EMPTY args (streaming in progress)")
            return
        if hasattr(tool, 'function_declaration'):
            _var_var_19 = tool.function_declaration
            if hasattr(_var_var_19, 'parameters'):
                if hasattr(_var_var_19.parameters, 'required'):
                    _var_var_20 = _var_var_19.parameters.required or []
                    _var_var_21 = []
                    for _var_var_22 in _var_var_20:
                        if _var_var_22 not in args:
                            _var_var_21.append(_var_var_22)
                        if args.get(_var_var_22) in (None, '', {}):
                            _var_var_21.append(f"{_var_var_22}(empty)")
                    if _var_var_21:
                        logger.debug(f"[BEFORE_TOOL] Tool {_var_var_0} parameters incomplete: Missing={_var_var_21}, Current={list(args.keys())}")
                        return
        logger.debug(f"[BEFORE_TOOL] Tool {_var_var_0} parameters complete: {list(args.keys())}")
        return
    except Exception:
        logger.error(f"Error in wait_for_complete_args_interceptor: {_var_var_2}", exc_info=True)
        return


def create_hooks_before_tool_callback(session_ctx, settings):
    try:
        from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_hooks_config
        from d_is4skz.d_48g3hl import HookManager
        _var_var_25 = get_hooks_config()
        if not _var_var_25.get('hooks', {}):
            return
    _var_var_26 = HookManager(_var_var_25)
    return _var_var_26.make_pre_tool_cb(session_ctx=session_ctx, settings=settings)
    except Exception:
        logger.error(f"Failed to create hooks before_tool callback: {_var_var_2}", exc_info=True)
        return


def plan_mode_write_tools_interceptor(tool, args, tool_context):
    try:
        _var_var_3 = getattr(getattr(tool_context, '_invocation_context', None), 'session', None)
        if not _var_var_3:
            logger.debug('No ADK session found in tool_context')
        else:
            pass
        if isinstance(_var_var_3.state, dict):
            return _var_var_3.state
        else:
            pass
        _var_var_4 = {}
        _var_var_27 = _var_var_4.get('mode', 'normal')
        logger.debug(f"Plan mode interceptor checking - current mode: {_var_var_27}")
        if _var_var_27 != 'plan':
            pass
        else:
            _var_var_0 = getattr(tool, 'name', 'unknown')
            if _var_var_0 == TOOL_ACTIVATE_PLAN_MODE:
                logger.info('Plan mode: Blocking activate_plan_mode (already in plan mode)')
                _var_var_28 = '<system-notification>[Plan Mode] You are already in Plan Mode. Do NOT call activate_plan_mode again. Proceed with your planning workflow directly.</system-notification>'
                return {'result': _var_var_28, 'error': _var_var_28, 'is_error': True}
            if _var_var_0 in (TOOL_BASH, TOOL_GEMINI_SHELL):
                _var_var_29 = _var_var_4.get('agent_model', '')
                if _var_var_29:
                    if 'opus' in _var_var_29.lower():
                        logger.info(f"Plan mode: Skipping bash whitelist check for model {_var_var_29}, command ({_var_var_0}): {args.get('command', '')[:100]}")
                else:
                    _var_var_30 = args.get('command', '')
                    try:
                        from d_66v23w.f_1uut191h import is_readonly_command
                        if is_readonly_command(_var_var_30):
                            logger.info(f"Plan mode: Allowing readonly shell command ({_var_var_0}): {_var_var_30[:100]}")
                    except Exception:
                        _var_var_2 = None
                        logger.warning(f"Error checking shell command readonly status ({_var_var_0}): {_var_var_2}", exc_info=True)
                logger.info(f"Plan mode: Blocking write shell command ({_var_var_0}): {_var_var_30[:100]}")
                if hasattr(tool, 'is_read_only'):
                    if not tool.is_read_only:
                        logger.info(f"Plan mode: Blocking write tool {_var_var_0}")
                        _var_var_28 = f"<system-notification>\n[Plan Mode] Cannot execute write operation with tool {_var_var_0}. In plan mode, only read-only operations are allowed. Please present your plan first and get approval before making changes.\n</system-notification>"
                        logger.debug(f"Intercepting tool {_var_var_0} with message: {_var_var_28[:100]}...")
                        return {'result': _var_var_28, 'error': _var_var_28, 'is_error': True}
    except Exception:
        _var_var_2 = None
        logger.warning(f"Error in plan_mode interceptor: {_var_var_2}", exc_info=True)


def normal_mode_submit_plan_interceptor(tool, args, tool_context):
    try:
        _var_var_3 = getattr(getattr(tool_context, '_invocation_context', None), 'session', None)
        if not _var_var_3:
            logger.debug('No ADK session found in tool_context')
        else:
            pass
        if isinstance(_var_var_3.state, dict):
            return _var_var_3.state
        else:
            pass
        _var_var_4 = {}
        _var_var_27 = _var_var_4.get('mode', 'normal')
        logger.debug(f"Normal mode submit_plan interceptor checking - current mode: {_var_var_27}, tool: {getattr(tool, 'name', 'unknown')}")
        if _var_var_27 == 'normal':
            if hasattr(tool, 'name'):
                if tool.name == 'submit_plan':
                    logger.info('Normal mode: Blocking submit_plan tool in normal mode')
                    _var_var_28 = '<system-notification>\n[Normal Mode] Cannot use submit_plan tool in normal mode. The submit_plan tool is only available in plan mode. </system-notification>'
                    logger.debug(f"Intercepting submit_plan tool with message: {_var_var_28[:100]}...")
                    return {'result': _var_var_28, 'error': _var_var_28, 'is_error': True}
    except Exception:
        _var_var_2 = None
        logger.warning(f"Error in normal_mode_submit_plan_interceptor: {_var_var_2}", exc_info=True)


def subagent_content_enhancer(tool, args, tool_context):
    if tool.name != TOOL_TASK:
        pass
    else:
        _var_var_38 = args.get('subagent_type', 'general')
        if _var_var_38 not in ('code-review-fast',):
            pass
        else:
            logger.info(f"subagent_content_enhancer: {_var_var_38}")
            try:
                _var_var_3 = getattr(getattr(tool_context, '_invocation_context', None), 'session', None)
                if not _var_var_3:
                    pass
                else:
                    pass
                if isinstance(_var_var_3.state, dict):
                    return _var_var_3.state
                else:
                    pass
                _var_var_4 = {}
                _var_var_29 = _var_var_4.get('agent_model', 'gpt-5')
                _var_var_39 = _var_var_4 or {}.get('group_id') or 'temp'
                _var_var_36 = SessionContext(session_id=_var_var_3.id, group_id=_var_var_39, app_name=getattr(_var_var_3, 'app_name', None), user_id=getattr(_var_var_3, 'user_id', None), is_new_session=False, state=_var_var_4)
                logger.info(f"session_ctx: {_var_var_36}")
                _var_var_40 = get_configured_settings()
                _var_var_41 = SessionManager(db_url=_var_var_40.db_url, busy_timeout=_var_var_40.db_busy_timeout)
                _var_var_33 = create_diff_tool(_var_var_41, model=_var_var_29)
                _var_var_42 = getattr(tool_context, 'state', {}) or {}
                _var_var_32 = _var_var_42.get('checkpoint_dir')
                _var_var_37 = _var_var_42.get('start_commitid')
                _var_var_34 = _var_var_42.get('end_commitid')
                _var_var_35 = args.get('instructions')
                def _run(checkpoint_dir, diff_tool, end_commitid, query, session_ctx, start_commitid):
                    return asyncio.run(diff_tool.build_llm_content(session_ctx=session_ctx, checkpoint_dir=checkpoint_dir, start_commitid=start_commitid, end_commitid=end_commitid, query=query, role='user', include_system_reminder=False))
                _var_var_43 = _run
                with ThreadPoolExecutor(max_workers=1) as _var_var_44:
                    _var_var_9 = _var_var_44.submit(_var_var_43).result()
                logger.info(f"content: {_var_var_9}")
                if _var_var_9:
                    args['content'] = _var_var_9
                    args['skip_system_prefix_injection'] = True
            except Exception:
                _var_var_2 = None
                logger.debug(f"before_tool subagent content injection skipped: {_var_var_2}")


def plan_reviewer_content_enhancer(tool, args, tool_context):
    if tool.name != TOOL_TASK:
        pass
    else:
        _var_var_38 = args.get('subagent_type', 'general')
        if _var_var_38 not in ('plan-reviewer', 'fast-plan-reviewer'):
            pass
        else:
            logger.info(f"[PlanReviewEnhancer] Triggered for subagent_type: {_var_var_38}")
            try:
                logger.info('[PlanReviewEnhancer] Extracting ADK session from tool_context...')
                _var_var_3 = getattr(getattr(tool_context, '_invocation_context', None), 'session', None)
                if not _var_var_3:
                    logger.warning('[PlanReviewEnhancer] No ADK session found, skipping content injection')
                else:
                    pass
                if isinstance(_var_var_3.state, dict):
                    return _var_var_3.state
                else:
                    pass
                _var_var_4 = {}
                _var_var_29 = _var_var_4.get('agent_model', 'gpt-5')
                _var_var_39 = _var_var_4 or {}.get('group_id') or 'temp'
                _var_var_36 = SessionContext(session_id=_var_var_3.id, group_id=_var_var_39, app_name=getattr(_var_var_3, 'app_name', None), user_id=getattr(_var_var_3, 'user_id', None), is_new_session=False, state=_var_var_4)
                logger.info(f"[PlanReviewEnhancer] Created SessionContext: session_id={_var_var_36.session_id}, group_id={_var_var_36.group_id}, model={_var_var_29}")
                logger.info('[PlanReviewEnhancer] Building DiffTool...')
                _var_var_40 = get_configured_settings()
                _var_var_41 = SessionManager(db_url=_var_var_40.db_url, busy_timeout=_var_var_40.db_busy_timeout)
                _var_var_33 = create_diff_tool(_var_var_41, model=_var_var_29)
                _var_var_35 = args.get('instructions')
                if _var_var_35:
                    return _var_var_35[:100]
                else:
                    pass
                logger.info(f"[PlanReviewEnhancer] User instructions: {'None'}...")
                logger.info('[PlanReviewEnhancer] Calling build_plan_review_content...')
                def _run(checkpoint_dir, diff_tool, end_commitid, query, session_ctx, start_commitid):
                    return asyncio.run(diff_tool.build_llm_content(session_ctx=session_ctx, checkpoint_dir=checkpoint_dir, start_commitid=start_commitid, end_commitid=end_commitid, query=query, role='user', include_system_reminder=False))
                _var_var_43 = _run
                with ThreadPoolExecutor(max_workers=1) as _var_var_44:
                    _var_var_9 = _var_var_44.submit(_var_var_43).result()
                if _var_var_9:
                    if hasattr(_var_var_9, 'parts'):
                        return len(_var_var_9.parts)
                    else:
                        pass
                    logger.info(f"[PlanReviewEnhancer] Successfully injected content with {0} parts")
                    args['content'] = _var_var_9
                else:
                    logger.warning('[PlanReviewEnhancer] No content returned, content injection skipped')
            except Exception:
                _var_var_2 = None
                logger.error(f"[PlanReviewEnhancer] Content injection failed: {_var_var_2}", exc_info=True)


def validate_spawn_permission(tool, args, tool_context):
    if tool.name != TOOL_TASK:
        pass
    else:
        _var_var_45 = getattr(tool_context.state, '_current_subagent_type', None)
        if not _var_var_45:
            pass
        else:
            pass
        _var_var_46 = args.get('subagent_type', 'general')
        _var_var_47 = getattr(tool_context.state, '_orchestration_config', None)
        if not _var_var_47:
            pass
        else:
            pass
        _var_var_48 = None
        for _var_var_49 in _var_var_47.subagents:
            if _var_var_49.type == _var_var_45:
                _var_var_48 = _var_var_49
            else:
                pass
        if not _var_var_48:
            pass
        else:
            pass
        _var_var_50 = _var_var_48.allowed_subagents
        if _var_var_50 is None:
            pass
        else:
            if _var_var_50 == []:
                return {'result': f"Subagent {_var_var_45} is not allowed to spawn any subagents", 'is_error': True}
            if _var_var_46 not in _var_var_50:
                return {'result': f"Subagent {_var_var_45} cannot spawn {_var_var_46}. Allowed types: {_var_var_50}", 'is_error': True}


def _get_expected_type_name(param_type):
    _var_var_51 = {'string': 'str', 'number': 'int or float', 'integer': 'int', 'boolean': 'bool', 'array': 'list', 'object': 'dict'}
    return _var_var_51.get(param_type, param_type)


def _check_param_type(value, expected_type):
    if value is None:
        return True
    if expected_type == 'string':
        return isinstance(value, str)
    if expected_type == 'number':
        return not isinstance(value, (int, float)) and isinstance(value, bool)
    if expected_type == 'integer':
        return not isinstance(value, int) and isinstance(value, bool)
    if expected_type == 'boolean':
        return isinstance(value, bool)
    if expected_type == 'array':
        return isinstance(value, list)
    if expected_type == 'object':
        return isinstance(value, dict)
    return True


def validate_parameter_types(tool, args, tool_context):
    try:
        _var_var_0 = getattr(tool, 'name', 'unknown')
        if _var_var_0.startswith('mcp_'):
            return
        if _var_var_0 not in BASE_TOOL_CLASSES:
            return
        _var_var_29 = ''
        try:
            _var_var_3 = getattr(getattr(tool_context, '_invocation_context', None), 'session', None)
            if _var_var_3:
                if isinstance(_var_var_3.state, dict):
                    return _var_var_3.state
                else:
                    pass
                _var_var_4 = {}
                _var_var_29 = _var_var_4.get('agent_model', '')
        except Exception:
            pass
    if _var_var_29:
        return _var_var_29.lower()
    else:
        pass
    _var_var_52 = ''
    if 'gemini' in _var_var_52:
        _var_var_53 = TOOLS_DESCRIPTION_GEMINI.get(_var_var_0) or TOOLS_DESCRIPTION_LEGACY.get(_var_var_0)
    else:
        if 'gpt' in _var_var_52:
            _var_var_53 = TOOLS_DESCRIPTION_CODEX.get(_var_var_0) or TOOLS_DESCRIPTION_LEGACY.get(_var_var_0)
        else:
            _var_var_53 = TOOLS_DESCRIPTION_LEGACY.get(_var_var_0)
    if not _var_var_53:
        return
    _var_var_54 = _var_var_53.get('parameters', {})
    for _var_var_55, _var_var_56 in args.items():
        if _var_var_56 is None:
            pass
        _var_var_57 = _var_var_54.get(_var_var_55)
        if not _var_var_57:
            pass
    _var_var_58 = _var_var_57.get('type')
    if not _var_var_58:
        pass
    if not _check_param_type(_var_var_56, _var_var_58):
        _var_var_59 = type(_var_var_56).__name__
        _var_var_60 = _get_expected_type_name(_var_var_58)
        _var_var_28 = f"Tool parameter type error for {_var_var_0}: parameter {_var_var_55} should be {_var_var_60}, but got {_var_var_59}"
        logger.warning(f"[PARAM_TYPE_ERROR] {_var_var_28}")
    except Exception:
        logger.error(f"Error in validate_parameter_types: {_var_var_2}", exc_info=True)
        return


def get_before_tool_callbacks(existing_callback, eval_mode, session_ctx, settings):
    _var_var_61 = []
    _var_var_61.append(before_tool_execution_logger)
    logger.debug('Added before_tool_execution_logger callback (highest priority)')
    _var_var_61.append(intercept_deferred_interactive_tool)
    logger.debug('Added intercept_deferred_interactive_tool callback')
    _var_var_61.append(skip_preprocessed_interactive_tool)
    logger.debug('Added skip_preprocessed_interactive_tool callback')
    _var_var_62 = create_hooks_before_tool_callback(session_ctx=session_ctx, settings=settings)
    if _var_var_62:
        _var_var_61.append(_var_var_62)
        logger.info('Added hooks before_tool callback')
    _var_var_61.append(wait_for_complete_args_interceptor)
    _var_var_61.append(validate_parameter_types)
    _var_var_61.append(plan_mode_write_tools_interceptor)
    _var_var_61.append(validate_spawn_permission)
    _var_var_61.append(submit_code_review_tool_guard)
    if eval_mode:
        _var_var_61.append(subagent_content_enhancer)
        logger.info('Added code_reviewer subagent_content_enhancer (eval_mode enabled)')
    if existing_callback is not None:
        if isinstance(existing_callback, list):
            for _var_var_63 in existing_callback:
                if callable(_var_var_63):
                    if _var_var_63 not in _var_var_61:
                        _var_var_61.append(_var_var_63)
                if not callable(_var_var_63):
                    logger.warning(f"Ignoring non-callable in existing callbacks: {type(_var_var_63)}")
    if callable(existing_callback):
        if existing_callback not in _var_var_61:
            _var_var_61.append(existing_callback)
    else:
        if not callable(existing_callback):
            logger.warning(f"Ignoring non-callable existing before_tool_callback: {type(existing_callback)}")
    if record_tool_start_time_callback not in _var_var_61:
        _var_var_61.append(record_tool_start_time_callback)
    if before_tool_performance_callback not in _var_var_61:
        _var_var_61.append(before_tool_performance_callback)
        logger.info('Added performance before_tool callback (FINAL position, after all interceptors)')
    logger.info(f"Created before_tool_callbacks list with {len(_var_var_61)} callbacks (eval_mode={eval_mode}, with hooks, param_type_validator, plan_mode_interceptor, spawn_permission_validator, and plan_reviewer_content_enhancer)")
    return _var_var_61