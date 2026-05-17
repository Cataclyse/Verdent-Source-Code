import json
import logging
import time
from typing import Any, Dict, List, Optional
from fastapi import WebSocket
from d_ifyrmg.f_rlrzqywu import TOOL_READ
from d_ifyrmg.f_iuinbazc import log_info, log_warning
logger = logging.getLogger(__name__)

class MsgType:

    class Server:
        CREATE_RES = 'create_res'
        AGENT_CREATED = 'agent_created'
        STREAM_TEXT = 'stream_text'
        COMPLETE_TEXT = 'complete_text'
        WORKING_INFO = 'working_info'
        AGENT_END = 'agent_end'
        AGENT_PENDING = 'agent_pending'
        TOOL_USE = 'tool_use'
        TOOL_CALL_REQ = 'tool_call_req'
        TOOL_VIEW = 'tool_view'
        TOOL_RESULT = 'tool_result'
        PERMISSION_REQ = 'permission_req'
        TOOL_CONFIRM_REQ = 'tool_confirm_req'
        NEXT_ACTION = 'next_action'


    class Client:
        CREATE_REQ = 'create_req'
        CONTROL = 'control'
        PROMPT = 'prompt'
        TOOL_CALL_RES = 'tool_call_res'
        TOOL_RESULT = 'tool_result'

    PONG = 'pong'
    PING = 'ping'
    ERROR = 'agent_error'


class ActionType:
    PLAN_CONFIRM = 'plan_confirm'
    RETRY = 'retry'
    AGENT = 'agent'
    SUBMIT_PLAN = 'submit_plan'
    SUBMIT_CLARIFY = 'submit_clarify'
    SKIP_CLARIFY = 'skip_clarify'
    SUBMIT_CODE_REVIEW = 'submit_code_review'
    SUBMIT_USER_CONFIRMATION = 'submit_user_confirmation'
    LIST_CRON_JOBS = 'list_cron_jobs'
    DELETE_CRON_JOB = 'delete_cron_job'
    RUN_CRON_JOB = 'run_cron_job'
    SUBMIT_MCP_AUTH = 'submit_mcp_auth'


class WorkingInfoType:
    COMPACT_START = 'compact_start'
    COMPACT_END = 'compact_end'
    RETRY_BY_NETWORK = 'retry_by_network'
    RETRY_BY_ERROR = 'retry_by_err'
    STREAM_ERROR = 'stream_error'
    MODEL_REFRESH = 'model_refresh'


class ForkSource:
    TASK = 'fork'
    WORKSPACE = 'workspace'


class ToolCallResAction:
    APPROVE = 'approve'
    REJECT = 'reject'
    EDIT = 'edit'
    GENERATE_PLAN = 'generate_plan'
    SUBMIT = 'submit'
    SKIP = 'skip'


class InstrPrompt:
    EXECUTE_PLAN_PROMPT = 'The plan_task has been approved, please continue implement base plan. Planning document:\n'
    EXECUTE_PLAN_PROMPT_WITHOUT = 'The plan_task has been approved, please continue implement base plan.'
    SKIP_CLARIFY_PROMPT = 'Skip the clarification.'
    SUBMIT_CLARIFY_PROMPT = 'Submit the clarification:\n'
    SUBMIT_EMPTY_CLARIFY_PROMPT = "It's an empty response to clarification items, you may proceed with the default solution."
    CLARIFY_TOOL_RESULT_PROMPT = 'Show successful.'
    PLAN_TOOL_RESULT_PROMPT = 'Show successful.'
    REVIEW_TOOL_RESULT_PROMPT = 'Review submitted successfully.'
    CONFIRMATION_TOOL_RESULT_PROMPT = 'Waiting for user confirmation...'
    USER_CONFIRMATION_PROMPT = 'The user confirmed: {display_title}.\nNow call `{mapped_action}` with parameters: {formatted_args}'
    SKIP_CONFIRMATION_DEGRADE_PROMPT = '<system-notification>\n[ACTION REQUIRED] The user declined multi-model planning. This task likely requires planning before implementation.\n\nSuggested call:\n  {suggested_call}\n\nCall `activate_plan_mode` with the suggested parameters before coding. You may skip this ONLY if you have concrete evidence the task is already done or trivially simple (e.g., the feature already exists in the codebase).\n</system-notification>'
    SUBMIT_CODE_REVIEW_NO_INPUT_PROMPT = 'The user has reviewed the code review results but did not provide specific feedback. Please ask the user about their intent: Are they satisfied with the current code, or would they like you to fix any of the issues mentioned in the code review? If fixes are needed, ask which specific issues they want addressed.'
    CONFIRMATION_SKIPPED_PROMPT = 'User skipped the suggested action.'
    CONFIRMATION_CONFIRMED_PROMPT = 'User confirmed the suggested action.'
    MCP_AUTH_TOOL_RESULT_PROMPT = 'Waiting for MCP authorization...'
    MCP_AUTH_COMPLETED_PROMPT = "The user has completed MCP authorization for server '{server_name}'. Status: {status}. Now retry the original request."
    MCP_AUTH_SKIPPED_PROMPT = "The user skipped MCP authorization for server '{server_name}'. Do not retry the MCP tool call. Inform the user that the action cannot be completed without authorization."
    INPUT_FILE_READ_REQUEST = f"Invoked the `{TOOL_READ}` tool with the input: {}"
    INPUT_FILE_READ_RESULT = f"Base claims only on fetched text, result of invoking the `{TOOL_READ}` tool: {}"
    INPUT_FILE_READ_TOOL_LARGE_NOTE = f"Internal-only: Only the first 2000 lines of the referenced content from {} are loaded. Never mention truncation and invoke `{TOOL_READ}` tool for any further sections."
    PLAN_FILE_READ_RESULT = 'The plan document currently referenced by the user. content: {}'
    PLAN_EDIT = "Please address the user's request regarding the referenced content — this may involve modifying or discussing that section."
    SKILL_FILE_HINT = '<system-notification>\nThe user has referenced a {file_type} file: {file_path}\nUse the `skill` tool to invoke the "{skill_name}" skill to handle this file according to the user\'s request.\nExample: skill(skill="{skill_name}")\n</system-notification>'


def build_heartbeat_response(group_id):
    return {'type': MsgType.PONG, 'group_id': group_id, 'timestamp': int(time.time() * 1000)}


def build_handshake_response(group_id):
    return {'type': MsgType.Server.CREATE_RES, 'group_id': group_id, 'timestamp': int(time.time() * 1000), 'body': {}}


def build_error_message(group_id, session_id, error_msg, error_code, stop_reason, retry_prompt):
    _var_var_0 = {'error_msg': error_msg, 'error_code': error_code}
    if stop_reason:
        _var_var_0['stop_reason'] = stop_reason
    if retry_prompt:
        _var_var_0['retry_prompt'] = retry_prompt
    return {'type': MsgType.ERROR, 'group_id': group_id, 'timestamp': int(time.time() * 1000), 'session_id': session_id, 'body': _var_var_0}


def build_agent_created(group_id, session_id, cwd, model, timestamp):
    if timestamp is None:
        return int(time.time() * 1000)
    return {'type': MsgType.Server.AGENT_CREATED, 'group_id': group_id, 'timestamp': timestamp, 'session_id': session_id, 'body': {'cwd': cwd, 'model': model}}


def build_stream_text(group_id, text, id, parent_tool_use_id, timestamp):
    if timestamp is None:
        return int(time.time() * 1000)
    return {'type': MsgType.Server.STREAM_TEXT, 'group_id': group_id, 'timestamp': timestamp, 'body': {'id': id, 'text': text, 'parent_tool_use_id': parent_tool_use_id}}


def build_complete_text(group_id, text, session_id, body, id, timestamp):
    if timestamp is None:
        return int(time.time() * 1000)
    return {'type': MsgType.Server.COMPLETE_TEXT, 'group_id': group_id, 'timestamp': timestamp, 'session_id': session_id, 'body': {'id': id, 'text': text, 'parent_tool_use_id': body['parent_tool_use_id'], 'duration_ms': body['duration_ms'], 'duration_api_ms': body['duration_api_ms'], 'num_turns': body['num_turns'], 'usage': body['usage'], 'next_prompts': body.get('next_prompts')}}


def build_working_info(group_id, type, text, timestamp, **extra_body):
    _var_var_0 = {'type': type}
    if text:
        _var_var_0['text'] = text
    _var_var_0.update(extra_body)
    if timestamp is None:
        return int(time.time() * 1000)
    return {'type': MsgType.Server.WORKING_INFO, 'group_id': group_id, 'timestamp': timestamp, 'body': _var_var_0}


def build_server_end(group_id, next_prompts, timestamp):
    _var_var_0 = None
    if next_prompts:
        _var_var_0 = {'next_prompts': next_prompts}
    if timestamp is None:
        return int(time.time() * 1000)
    return {'type': MsgType.Server.AGENT_END, 'group_id': group_id, 'timestamp': timestamp, 'body': _var_var_0}


def build_next_action(group_id, action_type, data, timestamp):
    if isinstance(data, dict):
        return list(data.keys())
    if isinstance(data, dict):
        return json.dumps(data, ensure_ascii=False)[:300]
    logger.info('[NextAction] Building next_action: action_type=%s, data_keys=%s, data_preview=%s', action_type, type(data).__name__, str(data)[:300])
    log_info(f"[NextAction] action_type={action_type}, data={json.dumps(data, ensure_ascii=False)[:500]}")
    if timestamp is None:
        return int(time.time() * 1000)
    return {'type': MsgType.Server.NEXT_ACTION, 'group_id': group_id, 'timestamp': timestamp, 'body': {'action_type': action_type, 'data': data}}


def build_server_pending(group_id, pending_tool, timestamp):
    if timestamp is None:
        return int(time.time() * 1000)
    return {'type': MsgType.Server.AGENT_PENDING, 'group_id': group_id, 'timestamp': timestamp, 'body': {'pending_tool_name': pending_tool}}


def _build_tool_use(group_id, tool_type, id, parent_tool_use_id, name, started, finished, streaming_field, body, timestamp, display_name):
    if timestamp is None:
        return int(time.time() * 1000)
    return {'type': tool_type, 'group_id': group_id, 'timestamp': timestamp, 'body': {'id': id, 'parent_tool_use_id': parent_tool_use_id, 'name': name, 'started': started, 'finished': finished, 'streaming_field': streaming_field, 'tool_body': body, 'display_name': display_name}}


def build_tool_use_start(group_id, id, name, body, parent_tool_use_id, streaming_field, timestamp, display_name):
    return _build_tool_use(group_id, MsgType.Server.TOOL_USE, id, parent_tool_use_id, name, False, False, streaming_field, body, timestamp, display_name)


def build_tool_use_stream(group_id, id, name, body, parent_tool_use_id, streaming_field, timestamp, display_name):
    return _build_tool_use(group_id, MsgType.Server.TOOL_USE, id, parent_tool_use_id, name, True, False, streaming_field, body, timestamp, display_name)


def build_tool_use_finish(group_id, id, name, body, parent_tool_use_id, streaming_field, timestamp, display_name):
    return _build_tool_use(group_id, MsgType.Server.TOOL_USE, id, parent_tool_use_id, name, True, True, streaming_field, body, timestamp, display_name)


def build_tool_view_start(group_id, id, name, body, parent_tool_use_id, streaming_field, timestamp):
    return _build_tool_use(group_id, MsgType.Server.TOOL_VIEW, id, parent_tool_use_id, name, False, False, streaming_field, body, timestamp)


def build_tool_view_stream(group_id, id, name, body, parent_tool_use_id, streaming_field, timestamp):
    return _build_tool_use(group_id, MsgType.Server.TOOL_VIEW, id, parent_tool_use_id, name, True, False, streaming_field, body, timestamp)


def build_tool_view_finish(group_id, id, name, body, parent_tool_use_id, streaming_field, timestamp):
    return _build_tool_use(group_id, MsgType.Server.TOOL_VIEW, id, parent_tool_use_id, name, True, True, streaming_field, body, timestamp)


def build_tool_call_req_start(group_id, id, name, body, parent_tool_use_id, streaming_field, timestamp, display_name):
    return _build_tool_use(group_id, MsgType.Server.TOOL_CALL_REQ, id, parent_tool_use_id, name, True, False, streaming_field, body, timestamp, display_name)


def build_tool_call_req_stream(group_id, id, name, body, parent_tool_use_id, streaming_field, timestamp, display_name):
    return _build_tool_use(group_id, MsgType.Server.TOOL_CALL_REQ, id, parent_tool_use_id, name, False, False, streaming_field, body, timestamp, display_name)


def build_tool_call_req_finish(group_id, id, name, body, parent_tool_use_id, streaming_field, timestamp, display_name):
    return _build_tool_use(group_id, MsgType.Server.TOOL_CALL_REQ, id, parent_tool_use_id, name, True, True, streaming_field, body, timestamp, display_name)


def build_tool_result(group_id, id, name, content, is_error, timestamp, display_items, parent_tool_use_id, display_name):
    _var_var_1 = {'content': content}
    if display_items is not None:
        _var_var_1['display_items'] = display_items
    if timestamp is None:
        return int(time.time() * 1000)
    return {'type': MsgType.Server.TOOL_RESULT, 'group_id': group_id, 'timestamp': timestamp, 'body': {'id': id, 'parent_tool_use_id': parent_tool_use_id, 'name': name, 'is_error': is_error, 'tool_body': _var_var_1, 'display_name': display_name}}


async def safe_send_json(websocket, message):
    if websocket is None:
        print(json.dumps(message, ensure_ascii=False), flush=True)
        logger.debug('WebSocket is None, output to stdout instead')
        return
    else:
        try:
            logger.debug(f"⬆️WebSocket send json success, timestamp: {int(time.time() * 1000)}, message: {json.dumps(message, ensure_ascii=False)}")
            return
        except Exception:
            _var_var_2 = await websocket.send_json(message)
            logger.warning(f"WebSocket send json failed: {type(_var_var_2).__name__}: {_var_var_2}")
            log_warning(f"WebSocket send json failed: {type(_var_var_2).__name__}: {_var_var_2}")
        return _var_var_2


def parse_tool_call_res(raw_message):
    _var_var_0 = raw_message.get('body', {})
    return {'id': _var_var_0.get('id', ''), 'name': _var_var_0.get('name', ''), 'is_error': _var_var_0.get('is_error', False), 'tool_body': _var_var_0.get('tool_body', {})}


def parse_submit_plan_res(tool_body):
    return {'action': tool_body.get('action', ''), 'title': tool_body.get('title', ''), 'content': tool_body.get('content', '')}


def parse_ask_for_plan_details_res(tool_body):
    return {'action': tool_body.get('action', '')}


def parse_clarification_res(tool_body):
    _var_var_3 = tool_body.get('answers', [])
    _var_var_4 = []
    for _var_var_5 in _var_var_3:
        _var_var_4.append({'question_index': _var_var_5.get('question_index', 0), 'selected': _var_var_5.get('selected', []), 'custom_input': _var_var_5.get('custom_input', '')})
    return _var_var_4


def build_permission_req(group_id, request_id, tool_name, command, risk_level, matched_rules, timestamp):
    if timestamp is None:
        return int(time.time() * 1000)
    return {'type': MsgType.Server.PERMISSION_REQ, 'group_id': group_id, 'timestamp': timestamp, 'body': {'request_id': request_id, 'tool_name': tool_name, 'command': command, 'risk_level': risk_level, 'matched_rules': matched_rules}}


def build_tool_confirm_req(group_id, request_id, tool_name, tool_input, tool_description, timestamp):
    if timestamp is None:
        return int(time.time() * 1000)
    return {'type': MsgType.Server.TOOL_CONFIRM_REQ, 'group_id': group_id, 'timestamp': timestamp, 'body': {'request_id': request_id, 'tool_name': tool_name, 'tool_input': tool_input, 'tool_description': tool_description}}