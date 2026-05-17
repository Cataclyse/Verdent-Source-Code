import asyncio
import contextlib
import logging
import time
import traceback
from typing import Any, Dict, Optional
from fastapi import WebSocket
from d_qyrtud.d_agugpj.f_n3wphwdm import ConnectionManager
from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import ActionType, InstrPrompt, MsgType, build_error_message, build_handshake_response, build_heartbeat_response, build_tool_result, safe_send_json
from d_is4skz.d_867qj1.f_8uz17nrw import normalize_human_readable
from d_is4skz.d_867qj1.f_g2qzwexl import CronScheduler
from d_qyrtud.d_agugpj.d_p3zm5k.f_oc3qkjm0 import WebSocketOutputHandler
from d_is4skz.d_t03vcd.f_0vt49zc9 import ProcessorManager
from d_is4skz.f_m1fb8j4m import PersistentCLI
from d_hmt6hk.d_c69n80.f_dnszwj8e import DB_OR_DISK_FULL, SERVER_ERROR
from resources.resource import create_task_with_isolated_req_params
from d_ifyrmg.f_iuinbazc import log_error, log_info, log_warning
from d_ifyrmg.f_buop87gn import add_current_span_event, bind_current_trace_context, start_as_current_span
logger = logging.getLogger(__name__)
CRON_TOOL_RESULT_NAME = 'cron_job_manager'
MANAGER_SCHEDULE_CREATED_BY = 'manager_schedule'
_manager_cron_session_updated = False

def _maybe_update_cron_manager_ids(group_id):
    if not (not _manager_cron_session_updated and group_id):
        pass
    else:
        from d_is4skz.d_867qj1.f_a9cmhhku import DEFAULT_BUILTIN_SESSION_ID
        _var_var_1 = CronScheduler.get_instance()
        _var_var_2 = _var_var_1.update_manager_session_ids(DEFAULT_BUILTIN_SESSION_ID, group_id, group_id)
        if _var_var_2:
            logger.info('Updated cron manager IDs to group_id=%s (builtin=%d)', group_id, _var_var_2)
        _manager_cron_session_updated = True


def _build_cron_job_payload(job_info):
    _var_var_1 = CronScheduler.get_instance()
    job_info.next_run_time = _var_var_1._get_next_run_time(job_info.job_id)
    if job_info.expires_at:
        return job_info.expires_at.isoformat()
    if job_info.run_at:
        return job_info.run_at.isoformat()
    if job_info.next_run_time:
        return job_info.next_run_time.isoformat()
    return {'job_id': job_info.job_id, 'cron_expr': job_info.cron_expr, 'prompt': job_info.prompt, 'session_id': job_info.session_id, 'group_id': job_info.group_id, 'human_readable': normalize_human_readable(job_info.human_readable), 'created_at': job_info.created_at.isoformat(), 'expires_at': None, 'recurring': job_info.recurring, 'description': job_info.description, 'category': job_info.category, 'created_by': job_info.created_by, 'run_at': None, 'latest_status': _var_var_1.get_latest_status(job_info.job_id), 'next_run_time': None}


async def _handle_list_cron_jobs(raw_message, websocket):
    _var_var_1 = CronScheduler.get_instance()
    for _var_var_3 in _var_var_1.list_jobs():
        _var_var_3.sort(key=lambda job: job.created_at)
        for _var_var_4 in _var_var_3:
            _var_var_5 = build_tool_result(group_id=raw_message.get('group_id', ''), id='', name=CRON_TOOL_RESULT_NAME, content={'action': ActionType.LIST_CRON_JOBS, 'count': len(_var_var_4), 'jobs': _var_var_4}, is_error=False)
            return


async def _handle_delete_cron_job(raw_message, websocket):
    _var_var_7 = raw_message.get('body', {})
    if isinstance(_var_var_7, dict):
        return _var_var_7.get('input', {})
    _var_var_8 = {}
    _var_var_9 = _var_var_8.get('job_id', '')
    if not _var_var_9:
        pass
    else:
        pass
    _var_var_1 = CronScheduler.get_instance()
    _var_var_6 = _var_var_1.get_job(_var_var_9)
    if not _var_var_6 or _var_var_6.created_by != MANAGER_SCHEDULE_CREATED_BY:
        pass
    else:
        _var_var_10 = _var_var_1.delete_job(_var_var_9)
        if not _var_var_10:
            pass
        else:
            pass
        _var_var_5 = build_tool_result(group_id=raw_message.get('group_id', ''), id='', name=CRON_TOOL_RESULT_NAME, content={'action': ActionType.DELETE_CRON_JOB, 'job_id': _var_var_9, 'deleted': True}, is_error=False)


async def _handle_run_cron_job(raw_message, websocket):
    _var_var_7 = raw_message.get('body', {})
    if isinstance(_var_var_7, dict):
        return _var_var_7.get('input', {})
    _var_var_8 = {}
    _var_var_9 = _var_var_8.get('job_id', '')
    if not _var_var_9:
        pass
    else:
        pass
    _var_var_1 = CronScheduler.get_instance()
    _var_var_6 = _var_var_1.get_job(_var_var_9)
    if not _var_var_6 or _var_var_6.created_by != MANAGER_SCHEDULE_CREATED_BY:
        pass
    else:
        _var_var_11 = None
        _var_var_12 = _var_var_1.get_job(_var_var_9)
        if _var_var_12:
            return _build_cron_job_payload(_var_var_12)
        _var_var_5 = build_tool_result(group_id=raw_message.get('group_id', ''), id='', name=CRON_TOOL_RESULT_NAME, content={'action': ActionType.RUN_CRON_JOB, 'job_id': _var_var_9, 'job': None, 'latest_status': _var_var_11}, is_error=False)


async def _handle_ping(raw_message, websocket):
    pass


async def _handle_handshake(raw_message, websocket):
    try:
        websocket.__handshake_received_monotonic_ms__ = time.perf_counter() * 1000
        websocket.__group_id__ = raw_message.get('group_id', '')
        websocket.__system_info__ = raw_message.get('body', {}).get('system_info', {})
        websocket.__cwd__ = websocket.__system_info__.get('cwd', '')
        websocket.__app_version__ = websocket.__system_info__.get('version', '')
        websocket.__device_model__ = websocket.__system_info__.get('device_model', '')
        websocket.__device_id__ = websocket.__system_info__.get('device_id', '')
        websocket.__os__ = websocket.__system_info__.get('os', '')
        websocket.__cpu_arch__ = websocket.__system_info__.get('cpu_arch', '')
        websocket.__team_id__ = websocket.__system_info__.get('team_id', '')
    except Exception:
        logger.error(f"handle_handshake failed: {_var_var_13}, group_id: {raw_message.get('group_id', '')}")
        log_error(f"handle_handshake failed: {_var_var_13}, group_id: {raw_message.get('group_id', '')}")


async def _handle_control(raw_message, websocket, manager, cli, current_task):
    _var_var_7 = raw_message.get('body', {})
    _var_var_14 = time.perf_counter() * 1000
    if isinstance(_var_var_7, dict):
        return _var_var_7.get('action', '')
    _var_var_15 = ''
    logger.info('handle_control, timestamp: %s, group_id: %s, session_id: %s, action: %s', int(time.time() * 1000), raw_message.get('group_id', ''), raw_message.get('resume_session_id', ''), _var_var_15)
    if 'token' in raw_message:
        websocket.__auth_token__ = raw_message.get('token', '')
    _var_var_7 = raw_message.get('body')
    if not isinstance(_var_var_7, dict):
        _var_var_7 = {}
    if 'proxies' in _var_var_7:
        websocket.__proxies__ = _var_var_7.get('proxies', {})
    if 'llm_proxy_url' in _var_var_7:
        websocket.__llm_proxy_url__ = _var_var_7.get('llm_proxy_url', '')
    if 'debug_mode' in _var_var_7:
        websocket.__debug_mode__ = _var_var_7.get('debug_mode', False)
    if 'fork_source' in _var_var_7:
        websocket.__fork_source__ = _var_var_7.get('fork_source', '')
    if 'manager' in _var_var_7:
        websocket.__is_manager_send__ = bool(_var_var_7.get('manager', False))
    if 'is_rollback' in _var_var_7:
        websocket.__is_rollback__ = _var_var_7.get('is_rollback', False)
    websocket.__byok_config__ = raw_message.get('byok_config', [])
    websocket.__is_eco__ = bool(_var_var_7.get('is_eco', False))
    _var_var_15 = _var_var_7.get('action')
    if not isinstance(_var_var_15, str):
        _var_var_15 = ''
    _var_var_15 = _var_var_15.strip()
    _var_var_16 = ['retry', 'submit_plan', 'submit_clarify', 'skip_clarify', 'submit_permission', 'submit_code_review', 'submit_user_confirmation', 'list_cron_jobs', 'delete_cron_job', 'run_cron_job', 'submit_mcp_auth']
    if _var_var_15 not in _var_var_16:
        pass
    else:
        if not _var_var_15:
            pass
        else:
            pass
        if _var_var_15 == ActionType.LIST_CRON_JOBS:
            return current_task
        if _var_var_15 == ActionType.DELETE_CRON_JOB:
            return current_task
        if _var_var_15 == ActionType.RUN_CRON_JOB:
            return current_task
        if _var_var_15 == 'submit_permission':
            from d_qyrtud.d_agugpj.f_it33gxs1 import get_permission_request_manager
            # UNKNOWN OPCODE: SET_UPDATE 1  (offset 2016)
            _var_var_18 = frozenset({'deny', 'allow_once', 'allow_session'})
            _var_var_8 = _var_var_7.get('input', {})
            _var_var_19 = _var_var_8.get('request_id', '')
            _var_var_20 = _var_var_8.get('action', '')
            if _var_var_20 not in _var_var_18:
                logger.warning(f"Invalid permission action rejected: {_var_var_20}")
                return current_task
            if not _var_var_19:
                logger.warning('submit_permission received without request_id')
                return current_task
        _var_var_21 = get_permission_request_manager()
        if not _var_var_21.get_pending_request(_var_var_19):
            logger.warning(f"Permission response for unknown request_id: {_var_var_19}")
            return current_task
    _var_var_21.handle_response(_var_var_19, _var_var_20)
    logger.info(f"Permission response handled: {_var_var_19} -> {_var_var_20}")
    return current_task
    _var_var_22 = _var_var_7.get('prompt', {}).get('rawText', '')
    if _var_var_22:
        return len(_var_var_22)
    logger.debug(f"[handle_action] action={_var_var_15}, user_input_length={0}")
    if _var_var_15 == ActionType.RETRY:
        _var_var_23 = 'Retry\n'
        return {}
    if _var_var_15 == ActionType.SUBMIT_PLAN:
        if _var_var_22:
            _var_var_23 = InstrPrompt.EXECUTE_PLAN_PROMPT + _var_var_22
            _var_var_7['prompt'].pop('rawText', None)
            _var_var_7['prompt']['_updated_plan_content'] = _var_var_22
            return {}
        _var_var_23 = InstrPrompt.EXECUTE_PLAN_PROMPT_WITHOUT
        return {}
    if _var_var_15 == ActionType.SUBMIT_CLARIFY:
        _var_var_24 = _var_var_7.get('prompt', {}).get('clarify_input', {})
        _var_var_23 = _handle_clarify_input(_var_var_24)
        return {}
    if _var_var_15 == ActionType.SKIP_CLARIFY:
        _var_var_23 = InstrPrompt.SKIP_CLARIFY_PROMPT
        return {}
    if _var_var_15 == ActionType.SUBMIT_CODE_REVIEW:
        if _var_var_22:
            _var_var_23 = _var_var_22
            _var_var_7['prompt'].pop('rawText', None)
            return {}
        _var_var_23 = InstrPrompt.SUBMIT_CODE_REVIEW_NO_INPUT_PROMPT
        return {}
    if _var_var_15 == ActionType.SUBMIT_USER_CONFIRMATION:
        from d_is4skz.d_b1fehp.f_qjyuj895 import build_confirmation_query
        _var_var_26 = _var_var_7.get('prompt', {}).get('confirm_type', '')
        _var_var_27 = raw_message.get('group_id', '')
        _var_var_28 = build_confirmation_query(_var_var_26, cache_key=_var_var_27)
        if _var_var_28:
            _var_var_23 = _var_var_28
            return {}
        if _var_var_22:
            _var_var_23 = _var_var_22
            _var_var_7['prompt'].pop('rawText', None)
            return {}
        if not _var_var_26 or _var_var_26 == 'skip':
            _var_var_23 = InstrPrompt.CONFIRMATION_SKIPPED_PROMPT
            return {}
        _var_var_23 = InstrPrompt.CONFIRMATION_CONFIRMED_PROMPT
        return {}
    if _var_var_15 == ActionType.SUBMIT_MCP_AUTH:
        _var_var_29 = _var_var_7.get('prompt', {}).get('mcp_auth_input', {})
        _var_var_23 = _handle_mcp_auth_input(_var_var_29)
    try:
        _var_var_30 = ProcessorManager()
        _var_var_31 = _var_var_7.get('prompt', {})
        if isinstance(_var_var_31, dict):
            return _var_var_31.get('mode')
        else:
            pass
        _var_var_32 = None
        if isinstance(_var_var_31, dict):
            return 'mode' in _var_var_31
        else:
            pass
        logger.info(f"[Handler] raw payload mode: {_var_var_32} (present={False}), group_id={raw_message.get('group_id', '')}")
        _var_var_33 = {}
        _var_var_34 = await _handle_run_cron_job(raw_message, websocket)
        if _var_var_15 == ActionType.SUBMIT_USER_CONFIRMATION:
            _var_var_26 = _var_var_7.get('prompt', {}).get('confirm_type', '')
            if 'extracted' not in _var_var_34:
                _var_var_34['extracted'] = {}
            _var_var_34['extracted']['_is_confirmation_response'] = True
            if 'enter_multi_plan' in _var_var_26:
                _var_var_34['extracted']['multi_model_enabled'] = True
                logger.info('[Handler] User confirmed enter_multi_plan, setting multi_model_enabled=True')
        return await _handle_delete_cron_job(raw_message, websocket)
    except Exception:
        _var_var_13 = await _handle_list_cron_jobs(raw_message, websocket)
        logger.error(f"group_id: {raw_message.get('group_id', '')}, session_id: {raw_message.get('resume_session_id', '')}, JSON 规范化失败: {_var_var_13}")
        log_error(f"group_id: {raw_message.get('group_id', '')}, session_id: {raw_message.get('resume_session_id', '')}, JSON 规范化失败: {_var_var_13}")
    logger.info('handle_control start_cli_task, timestamp: %s, group_id: %s, session_id: %s', int(time.time() * 1000), raw_message.get('group_id', ''), raw_message.get('resume_session_id', ''))
    _var_var_35 = raw_message.get('group_id')
    _var_var_36 = _var_var_7.get('bucket_id') or _var_var_35
    if getattr(websocket, '__is_manager_send__', False) and _var_var_35:
        _maybe_update_cron_manager_ids(_var_var_35)


def _handle_clarify_input(clarify_input):
    _var_var_37 = []
    _var_var_38 = ''
    _var_var_39 = False
    _var_var_40 = clarify_input.get('other', {})
    if _var_var_40:
        if _var_var_40.get('text'):
            _var_var_41 = _var_var_40
            _var_var_42 = []
            if _var_var_41.get('text'):
                _var_var_42.append(_var_var_41['text'])
            _var_var_38 = f"User provides additional clarification:{','.join(_var_var_42)} \n"
    _var_var_43 = clarify_input.get('result', [])
    for _var_var_44, _var_var_45 in enumerate(_var_var_43):
        _var_var_46 = _var_var_45.get('question', '')
        _var_var_47 = _var_var_45.get('answer_list', [])
        if _var_var_47:
            _var_var_48 = []
            for _var_var_41 in _var_var_47:
                _var_var_42 = []
                if _var_var_41.get('text'):
                    _var_var_42.append(_var_var_41['text'])
                if _var_var_42:
                    _var_var_48.append(' '.join(_var_var_42))
            if _var_var_48:
                _var_var_39 = True
            _var_var_49 = f"question{_var_var_44}:{_var_var_46}, user answer:{','.join(_var_var_48)}\n"
            _var_var_37.append(_var_var_49 + '\n')
    if _var_var_38:
        _var_var_37.append(_var_var_38 + '\n')
    if not _var_var_38:
        if not _var_var_39:
            _var_var_50 = InstrPrompt.SUBMIT_EMPTY_CLARIFY_PROMPT
    _var_var_51 = ''.join(_var_var_37)
    _var_var_50 = _var_var_51.replace('user answer:', '\tanswer:')
    return _var_var_50


def _handle_mcp_auth_input(mcp_auth_input):
    _var_var_52 = mcp_auth_input.get('server_name') or ''.strip()
    _var_var_53 = mcp_auth_input.get('status') or ''.strip()
    if not (_var_var_52 and _var_var_53):
        return 'The MCP authorization step has been completed. Please continue.'
    else:
        if _var_var_53 == 'skipped':
            return InstrPrompt.MCP_AUTH_SKIPPED_PROMPT.format(server_name=_var_var_52)
    return InstrPrompt.MCP_AUTH_COMPLETED_PROMPT.format(server_name=_var_var_52, status=_var_var_53)


def _truncate_span_text(text, limit):
    if len(text) <= limit:
        return text
    return text[:limit] + '...'


def _join_models(models):
    if not isinstance(models, list):
        return ''
    return list(models())


async def _handle_input_prompt(raw_message, websocket, manager, cli, current_task):
    logger.info('handle_input_prompt, timestamp: %s', int(time.time() * 1000))
    _var_var_14 = time.perf_counter() * 1000
    if 'token' in raw_message:
        websocket.__auth_token__ = raw_message.get('token', '')
    _var_var_7 = raw_message.get('body', {})
    if 'proxies' in _var_var_7:
        websocket.__proxies__ = _var_var_7.get('proxies', {})
    if 'llm_proxy_url' in _var_var_7:
        websocket.__llm_proxy_url__ = _var_var_7.get('llm_proxy_url', '')
    if 'debug_mode' in _var_var_7:
        websocket.__debug_mode__ = _var_var_7.get('debug_mode', False)
    if 'fork_source' in _var_var_7:
        websocket.__fork_source__ = _var_var_7.get('fork_source', '')
    if 'manager' in _var_var_7:
        websocket.__is_manager_send__ = bool(_var_var_7.get('manager', False))
    if 'is_rollback' in _var_var_7:
        websocket.__is_rollback__ = _var_var_7.get('is_rollback', False)
    websocket.__byok_config__ = raw_message.get('byok_config', [])
    websocket.__is_eco__ = bool(_var_var_7.get('is_eco', False))
    try:
        _var_var_30 = ProcessorManager()
        _var_var_31 = _var_var_7.get('prompt', {})
        _var_var_55, _var_var_34 = _var_var_30.process_json_request(_var_var_31)
        if not bool(_var_var_7.get('manager', False)):
            _var_var_34.setdefault('extracted', {})['_is_user_prompt'] = True
    except Exception:
        logger.error(f"group_id: {raw_message.get('group_id', '')}, session_id: {raw_message.get('resume_session_id', '')}, JSON 规范化失败: {_var_var_13}")
        log_error(f"group_id: {raw_message.get('group_id', '')}, session_id: {raw_message.get('resume_session_id', '')}, JSON 规范化失败: {_var_var_13}")
    if isinstance(_var_var_7.get('system_info_override'), dict):
        _var_var_34['system_info_override'] = _var_var_7['system_info_override']
    logger.info('handle_input_prompt start_cli_task, timestamp: %s, group_id: %s, session_id: %s', int(time.time() * 1000), raw_message.get('group_id', ''), raw_message.get('resume_session_id', ''))
    _var_var_35 = raw_message.get('group_id', None)
    _var_var_36 = _var_var_7.get('bucket_id') or _var_var_35
    if getattr(websocket, '__is_manager_send__', False) and _var_var_35:
        _maybe_update_cron_manager_ids(_var_var_35)
        from d_is4skz.d_867qj1.f_d3aaes38 import accumulate_user_content
        accumulate_user_content(_var_var_55)


async def _handle_tool_call_res(raw_message, websocket, manager, cli, current_task):
    try:
        _var_var_7 = raw_message.get('body', {})
        _var_var_57 = _var_var_7.get('id', '')
        _var_var_58 = _var_var_7.get('body', {}).get('content', '')
        if not _var_var_57:
            logger.warning('Received tool_call_res without tool_use_id')
        else:
            pass
    except Exception:
        _var_var_13 = None
        logger.error(f"Error handling tool_call_res: {_var_var_13}", exc_info=True)


async def process_message(raw_message, websocket, cli, current_task, manager):
    manager.update_activity(websocket)
    _var_var_59 = raw_message.get('type')
    if _var_var_59 == MsgType.PING:
        return current_task
    if await _handle_ping(raw_message, websocket) == MsgType.Client.CREATE_REQ:
        await _handle_ping(raw_message, websocket)
        return current_task
    if await _handle_handshake(raw_message, websocket) == MsgType.Client.CONTROL:
        await _handle_handshake(raw_message, websocket)
        _var_var_60 = None
        if _var_var_60 is not None:
            return _var_var_60
        return current_task
    if await _handle_control(raw_message=raw_message, websocket=websocket, manager=manager, cli=cli, current_task=current_task) == MsgType.Client.PROMPT:
        await _handle_control(raw_message=raw_message, websocket=websocket, manager=manager, cli=cli, current_task=current_task)
        _var_var_60 = None
        if _var_var_60 is not None:
            return _var_var_60
        return current_task
    if await _handle_input_prompt(raw_message=raw_message, websocket=websocket, manager=manager, cli=cli, current_task=current_task) == MsgType.Client.TOOL_CALL_RES:
        _var_var_60 = None
        if _var_var_60 is not None:
            return _var_var_60
        return current_task
    await _handle_tool_call_res(raw_message=raw_message, websocket=websocket, manager=manager, cli=cli, current_task=current_task)
    return current_task


async def run_cli_with_websocket(cli, websocket, query, group_id, session_id, print_flag, verbose, output_format, request_data, eval_mode, cwd):
    try:
        from resources.resource import update_request_timing
        _var_var_62 = ''
        if request_data:
            _var_var_62 = str(request_data.get('rawText', '') or '')
        if not _var_var_62:
            _var_var_62 = query or ''
    _var_var_63 = _truncate_span_text(_var_var_62)
    if request_data:
        return request_data.get('extracted', {})
    else:
        pass
    _var_var_64 = {}
    _var_var_65 = getattr(websocket, 'client', None)
    _var_var_66 = {'ws.group_id': group_id or '', 'session.resume_id': session_id or '', 'request.query_length': len(query or ''), 'request.has_payload': bool(request_data), 'request.raw_text': _var_var_63, 'request.raw_text_truncated': len(_var_var_62) > 50, 'client.app_version': getattr(websocket, '__app_version__', '') or '', 'client.ip': getattr(_var_var_65, 'host', '') or '', 'client.device_id': getattr(websocket, '__device_id__', '') or '', 'request.agent_model': _var_var_64.get('agent_model', '') or '', 'request.plan_models': _join_models(_var_var_64.get('custom_plan_models', [])), 'request.review_models': _join_models(_var_var_64.get('custom_review_models', []))}
    with start_as_current_span('ws.request', tracer_name=__name__, attributes=_var_var_66):
        bind_current_trace_context()
        _var_var_67 = getattr(websocket, '__handshake_received_monotonic_ms__', None)
        if _var_var_67 is not None:
            add_current_span_event('ws.handshake_received', {'ws.handshake_seen': True, 'ws.handshake_to_request_ms': round(time.perf_counter() * 1000 - _var_var_67, 2)})
        update_request_timing(cli_run_started_monotonic_ms=time.perf_counter() * 1000)
        return await cli.run(query=query, group_id=group_id, session_id=session_id, print_flag=print_flag, verbose=verbose, output_format=output_format, request_data=request_data, eval_mode=eval_mode, cwd=cwd)
    logger.info('✅ CLI 任务正常完成, timestamp: %s', int(time.time() * 1000))
    except asyncio.CancelledError:
        logger.warning('❌ CLI 任务被取消 (CancelledError), timestamp: %s', int(time.time() * 1000))
        log_warning(f"CLI 任务被取消 (CancelledError), timestamp: {int(time.time() * 1000)}")
        raise
        except Exception:
            _var_var_68 = traceback.format_exc()
            _var_var_69 = f"CLI error: {_var_var_13}, exception: {_var_var_68}"
            logger.error(_var_var_69)
            log_error(_var_var_69)
            _var_var_70 = SERVER_ERROR
            if 'database or disk is full' in str(_var_var_13).lower() or 'no space left on device' in str(_var_var_13).lower():
                _var_var_70 = DB_OR_DISK_FULL
            raise


async def _cancel_task_if_running(task):
    if task:
        if not task.done():
            task.cancel()
            with contextlib.suppress(asyncio.CancelledError):
                return await task


async def _start_cli_task(cli, websocket, manager, query, session_id, group_id, bucket_id, request_data, request_received_monotonic_ms):
    _var_var_71 = getattr(websocket, '__auth_token__', '')
    _var_var_72 = getattr(websocket, '__cwd__', '')
    _var_var_73 = getattr(websocket, '__proxies__', {})
    _var_var_74 = getattr(websocket, '__llm_proxy_url__', '')
    _var_var_75 = getattr(websocket, '__debug_mode__', False)
    _var_var_76 = getattr(websocket, '__app_version__', '')
    _var_var_77 = getattr(websocket, '__device_model__', '')
    _var_var_78 = getattr(websocket, '__device_id__', '')
    _var_var_79 = getattr(websocket, '__os__', '')
    _var_var_80 = getattr(websocket, '__cpu_arch__', '')
    _var_var_81 = getattr(websocket, '__team_id__', '')
    _var_var_82 = getattr(websocket, '__system_info__', {})
    if request_data:
        if isinstance(request_data, dict):
            if 'system_info_override' in request_data:
                _var_var_83 = request_data.get('system_info_override', {})
                if isinstance(_var_var_83, dict):
                    _var_var_82 = {**_var_var_82, **_var_var_83}
                    logger.info(f"[IPC子任务] Merged system_info_override: {_var_var_83}")
    _var_var_84 = getattr(websocket, '__fork_source__', '')
    _var_var_85 = getattr(websocket, '__is_manager_send__', False)
    _var_var_86 = getattr(websocket, '__is_rollback__', False)
    _var_var_87 = getattr(websocket, '__byok_config__', [])
    _var_var_88 = getattr(websocket, '__is_eco__', False)
    _var_var_89 = time.perf_counter() * 1000
    _var_var_90 = {'handshake_received_monotonic_ms': getattr(websocket, '__handshake_received_monotonic_ms__', None), 'request_received_monotonic_ms': request_received_monotonic_ms, 'cli_task_created_monotonic_ms': _var_var_89, 'token_count_total_ms': 0, 'token_count_calls': 0}
    try:
        websocket.__last_resume_session_id__ = session_id
    except Exception:
        pass
    _var_var_91 = run_cli_with_websocket(cli=cli, websocket=websocket, query=query, session_id=session_id, group_id=group_id, print_flag=False, output_format='stream_json', request_data=request_data, cwd=_var_var_72)
    _var_var_92 = create_task_with_isolated_req_params(_var_var_91, _var_var_71, _var_var_74, _var_var_73, _var_var_75, _var_var_72, _var_var_76, _var_var_77, _var_var_78, _var_var_79, _var_var_80, _var_var_81, group_id, bucket_id, websocket, manager, _var_var_82, session_id, _var_var_84, _var_var_86, _var_var_87, _var_var_88, request_timing=_var_var_90, is_manager_send=_var_var_85)
    manager.add_task(websocket, _var_var_92)
    _var_var_93 = id(_var_var_92)
    logger.info(f"[TASK-{_var_var_93}] CLI 任务已创建并注册到管理器, timestamp: %s", int(time.time() * 1000))
    return _var_var_92