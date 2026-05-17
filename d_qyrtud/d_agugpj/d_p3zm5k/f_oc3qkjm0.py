import asyncio
import json
import logging
import os
import pathlib
import secrets
import threading
import time
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple
from google.adk.agents.invocation_context import LlmCallsLimitExceededError
from google.adk.auth.exchanger.base_credential_exchanger import CredentialExchangeError
from google.adk.auth.refresher.base_credential_refresher import CredentialRefresherError
from google.adk.errors.not_found_error import NotFoundError
from google.adk.tools.openapi_tool.auth.credential_exchangers.base_credential_exchanger import AuthCredentialMissingError
from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import MsgType, build_agent_created, build_complete_text, build_error_message, build_next_action, build_server_end, build_server_pending, build_stream_text, build_tool_call_req_finish, build_tool_call_req_start, build_tool_call_req_stream, build_tool_result, build_tool_use_finish, build_tool_use_start, build_tool_use_stream, build_tool_view_finish, build_tool_view_start, build_tool_view_stream, build_working_info, safe_send_json
from d_is4skz.d_d9l768 import SessionContext
from d_is4skz.f_hc2gkbzg import UsageAssignmentStrategy, UsageContextManager
from d_hmt6hk.d_c69n80.f_dnszwj8e import AUTO_COMPRESSION_ERROR, INVALID_ARGUMENT, LLM_CONF_ERR, MaxRetryExceededException, MODEL_TOOL_CALL_ERR_LIMIT, POPUP_NOTIFICATION, RefusalException, SERVER_ERROR, UNEXPECTED_STOP_REASON
from d_ifyrmg.f_buop87gn import add_current_span_event, set_current_span_attributes
logger = logging.getLogger(__name__)
from d_jix6my.f_7jwu1wg6 import TokenCountAPIError, TokenCountConfigError
from resources.resource import get_request_group_id, get_request_session_id, get_request_system_info, get_request_timing, update_request_timing
from d_66v23w.d_z45ic1.f_1rzph7o5 import BashError, BashErrorType
from d_66v23w.f_tfn3ev4l import TOOL_ASK_USER_CONFIRMATION, TOOL_CLARIFICATION, TOOL_CODE_REVIEW, TOOL_MCP_AUTHORIZATION, TOOL_SUBMIT_PLAN, TOOL_THINKING
from d_ifyrmg.f_tpxn942w import log_token_usage
from d_ifyrmg.f_iuinbazc import log_warning
from d_ifyrmg.f_o3me1pq4 import get_working_directory
logger = logging.getLogger(__name__)
FIRST_VISIBLE_OUTPUT_TYPES = {MsgType.Server.STREAM_TEXT, MsgType.Server.TOOL_USE, MsgType.Server.TOOL_CALL_REQ, MsgType.Server.TOOL_VIEW}

def classify_tool_type(tool_name):
    if TOOL_THINKING in tool_name.lower():
        return MsgType.Server.TOOL_VIEW
    return MsgType.Server.TOOL_USE


def is_stream_tool(tool_name):
    if TOOL_THINKING in tool_name.lower():
        return True
    return False

NESTED_JSON_STREAMING_TOOLS = {TOOL_CLARIFICATION: 'questions', TOOL_CODE_REVIEW: 'findings'}

class AgentOutputHandler:
    __annotations__['agent_id'] = str
    __annotations__['last_usage'] = Dict
    __annotations__['turn_count'] = int
    __annotations__['start_time'] = float
    __annotations__['tool_start_sent'] = set
    __annotations__['active_tool_calls'] = set
    __annotations__['tool_name_mapping'] = Dict[(str, str)]
    __annotations__['tool_args_history'] = Dict[(str, Dict[(str, Any)])]
    __annotations__['last_sent_delta_hash'] = Dict[(str, int)]
    __annotations__['thinking_content_accumulator'] = Dict[(str, str)]
    __annotations__['thinking_finish_sent'] = set
    __annotations__['pending_tool_used'] = Optional[str]
    __annotations__['first_interactive_tool_key'] = Optional[str]
    __annotations__['_interactive_tool_result_sent'] = set
    __annotations__['next_actions'] = List[Dict[(str, Any)]]
    last_usage = field(default_factory=dict)
    turn_count = 0
    start_time = field(default_factory=time.time)
    tool_start_sent = field(default_factory=set)
    active_tool_calls = field(default_factory=set)
    tool_name_mapping = field(default_factory=dict)
    tool_args_history = field(default_factory=dict)
    last_sent_delta_hash = field(default_factory=dict)
    thinking_content_accumulator = field(default_factory=dict)
    thinking_finish_sent = field(default_factory=set)
    pending_tool_used = None
    first_interactive_tool_key = None
    _interactive_tool_result_sent = field(default_factory=set)
    next_actions = field(default_factory=list)

    def reset(self):
        self.tool_start_sent.clear()
        self.active_tool_calls.clear()
        self.tool_name_mapping.clear()
        self.tool_args_history.clear()
        self.last_sent_delta_hash.clear()
        self.thinking_content_accumulator.clear()
        self.thinking_finish_sent.clear()
        self.reset_turn()

    def reset_turn(self):
        self.pending_tool_used = None
        self.first_interactive_tool_key = None
        self._interactive_tool_result_sent.clear()
        self.next_actions.clear()


class WebSocketOutputHandler:
    def __init__(self, session_context, print_flag, model, websocket, manager, compression_info):
        self.session_context = session_context
        self.print_flag = False
        self.model = model
        self.compression_info = compression_info or {}
        self.websocket = websocket
        self.manager = manager
        _var_var_0 = os.environ.get('VERDENT_USAGE_STRATEGY', 'zero')
        _var_var_1 = {'inherit': UsageAssignmentStrategy.INHERIT_FULL, 'proportional': UsageAssignmentStrategy.PROPORTIONAL, 'zero': UsageAssignmentStrategy.ZERO_WITH_NOTE}
        _var_var_2 = _var_var_1.get(_var_var_0, UsageAssignmentStrategy.ZERO_WITH_NOTE)
        self.usage_manager = UsageContextManager(_var_var_2)
        self.usage_manager.set_session_model(self.model)
        _var_var_3 = session_context.group_id or 'temp'
        _var_var_4 = pathlib.Path.home() / '.verdent' / 'projects' / _var_var_3
        _var_var_4.mkdir(parents=True, exist_ok=True)
        self.log_file = _var_var_4 / f"{session_context.session_id}.json"
        self.last_text_result = 'Service is experiencing high traffic. Please try again later.'
        self.enable_streaming = os.environ.get('ENABLE_STREAMING', 'true')
        try:
            _var_var_5 = int(os.environ.get('TOKEN_STREAMING_BUFFER_SIZE', '1'))
            self.token_streaming_buffer_size = max(1, _var_var_5)
        except (ValueError, TypeError):
            logger.warning('Invalid TOKEN_STREAMING_BUFFER_SIZE, using default: 1')
            self.token_streaming_buffer_size = 1
        try:
            _var_var_6 = int(os.environ.get('TOKEN_STREAMING_MIN_INTERVAL_MS', '0'))
            self.token_streaming_min_interval_ms = max(0, _var_var_6)
        except (ValueError, TypeError):
            logger.warning('Invalid TOKEN_STREAMING_MIN_INTERVAL_MS, using default: 0')
            self.token_streaming_min_interval_ms = 0
        self._agent_contexts = {}
        self._contexts_lock = threading.Lock()
        self._get_context(None)
        self.delta_buffers = {}
        self.total_input_tokens = 0
        self.total_output_tokens = 0
        self.total_cache_creation_tokens = 0
        self.total_cache_read_tokens = 0
        self.next_prompts = None
        self.message_queue = asyncio.Queue()
        self.sender_task = asyncio.create_task(self._message_sender())
        self.sender_task_id = id(self.sender_task)
        if self.manager:
            if isinstance(self.sender_task, asyncio.Task):
                try:
                    self.manager.add_task(self.websocket, self.sender_task)
                except Exception:
                    pass
            else:
                pass
        else:
            pass
        logger.info(f"✅ [TASK-{self.sender_task_id}] 消息发送器任务已启动并注册到管理器")
        self._first_visible_output_sent = False

    def set_next_prompts(self, prompts):
        if not prompts:
            self.next_prompts = None
        else:
            pass
        def is_valid_prompt(p):
            _var_var_9 = p.strip()
            if not _var_var_9:
                return False
            _var_var_10 = len(_var_var_9.split())
            if _var_var_10 >= 2:
                return _var_var_10 <= 15
            return len(_var_var_9) <= 2 <= len(_var_var_9) and 60
        _var_var_7 = is_valid_prompt
        for _var_var_8 in prompts:
            if _var_var_8:
                return _var_var_8[:4]
            self.next_prompts = None

    def _is_first_visible_output_message(self, message):
        if not (not self._first_visible_output_sent and isinstance(message, dict)):
            pass
        return False
        else:
            pass
        return message.get('type') in FIRST_VISIBLE_OUTPUT_TYPES

    def _record_first_visible_output(self, message):
        _var_var_12 = message.get('body', {})
        _var_var_13 = message.get('type')
        _var_var_14 = time.perf_counter() * 1000
        _var_var_15 = get_request_timing()
        _var_var_16 = _var_var_15.get('request_received_monotonic_ms')
        _var_var_17 = None
        if _var_var_16 is not None:
            _var_var_17 = round(_var_var_14 - float(_var_var_16), 2)
        update_request_timing(first_token_sent_monotonic_ms=_var_var_14)
        set_current_span_attributes({'ws.request_to_first_token_sent_ms': _var_var_17, 'ws.first_type': _var_var_13})
        add_current_span_event('ws.first_token_sent', {'session.id': self.session_context.session_id, 'message.id': _var_var_12.get('id'), 'message.length': len(_var_var_12.get('text', '') or ''), 'first_type': _var_var_13, 'parent_tool_use_id': _var_var_12.get('parent_tool_use_id'), 'ws.request_to_first_token_sent_ms': _var_var_17})
        self._first_visible_output_sent = True

    def _get_display_name_by_subagent_type(self, subagent_type):
        if not subagent_type:
            pass
        else:
            pass
        from orchestration.config_loader import load_config
        _var_var_19 = load_config()
        if _var_var_19:
            if _var_var_19.subagents:
                for _var_var_20 in _var_var_19.subagents:
                    if _var_var_20.type == subagent_type:
                        return _var_var_20.display_name

    def add_next_action(self, action_type, data, agent_id):
        _var_var_21 = self._get_context(agent_id)
        _var_var_21.next_actions.append({'action_type': action_type, 'data': data})
        logger.info(f"[OutputHandler] add_next_action: type={action_type}, total={len(_var_var_21.next_actions)}")

    def set_pending_tool(self, pending_tool, agent_id):
        _var_var_21 = self._get_context(agent_id)
        _var_var_21.pending_tool_used = pending_tool
        logger.debug(f"🔴 [OUTPUT_HANDLER] set_pending_tool: {pending_tool}")

    def _send_message(self, message):
        try:
            self.message_queue.put_nowait(message)
        except Exception:
            logger.error('Failed to enqueue message: %s', _var_var_22)

    def _get_context(self, agent_id):
        _var_var_23 = agent_id or '__main__'
        with self._contexts_lock:
            _var_var_21 = self._agent_contexts.get(_var_var_23)
            if _var_var_21 is None:
                _var_var_21 = AgentOutputHandler(agent_id=_var_var_23)
                self._agent_contexts[_var_var_23] = _var_var_21
            if not _var_var_21:
                pass

    def _is_main_agent(self, agent_id):
        return agent_id is None or agent_id == '__main__'

    def _cleanup_context(self, agent_id):
        if self._is_main_agent(agent_id):
            pass
        else:
            _var_var_23 = agent_id
            with self._contexts_lock:
                if _var_var_23 in self._agent_contexts:
                    # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 160)
                    logger.debug(f"[CLEANUP] Removed context for agent: {_var_var_23}")
                return _var_var_23

    async def _message_sender(self):
        logger.info(f"[TASK-{self.sender_task_id}] 消息发送器开始运行")
        _var_var_24 = None
        _var_var_25 = None
        if _var_var_25:
            logger.warning(f"消息发送失败: {_var_var_25}")
            return await safe_send_json(self.websocket, _var_var_24)
        if self._is_first_visible_output_message(_var_var_24):
            self._record_first_visible_output(_var_var_24)
        if self.manager:
            self.manager.update_activity(self.websocket)
        self.message_queue.task_done()
        except asyncio.CancelledError:
            await safe_send_json(self.websocket, _var_var_24)
            logger.info(f"[TASK-{self.sender_task_id}] 消息发送器被取消")
            raise
            except Exception:
                _var_var_26 = await safe_send_json(self.websocket, _var_var_24)
                logger.error(f"[TASK-{self.sender_task_id}] 消息发送器异常: {_var_var_26}")
            return await self.message_queue.get()

    async def close(self):
        if self.sender_task:
            if not self.sender_task.done():
                logger.info(f"[TASK-{self.sender_task_id}] 正在关闭消息发送器，等待队列消息发送完毕...")
                try:
                    logger.info(f"[TASK-{self.sender_task_id}] 队列消息已全部发送")
                    return await asyncio.wait_for(self.message_queue.join(), timeout=5)
                except asyncio.TimeoutError:
                    logger.warning(f"[TASK-{self.sender_task_id}] 等待队列超时，强制关闭")
                self.sender_task.cancel()
                try:
                    return await self.sender_task
                except asyncio.CancelledError:
                    pass
                logger.info(f"[TASK-{self.sender_task_id}] 消息发送器已关闭")

    def output_init_message(self):
        _var_var_27 = get_working_directory()
        _var_var_24 = build_agent_created(get_request_group_id(), get_request_session_id(), _var_var_27, self.model)
        self._send_message(_var_var_24)

    def output_working_info(self, type, text, **extra_body):
        logger.debug(f"[output_working_info] text={text}, extra_body={extra_body}")
        _var_var_24 = build_working_info(*(get_request_group_id(), type, text), **extra_body)
        logger.debug(f"[output_working_info] Built message: {_var_var_24}")
        self._send_message(_var_var_24)

    def reset_streaming_state(self, agent_id):
        if agent_id is not None:
            _var_var_21 = self._get_context(agent_id)
            _var_var_21.reset()
            _var_var_28 = self._get_buffer_key(agent_id)
            if _var_var_28 in self.delta_buffers:
                self._reset_buffer(_var_var_28)
        else:
            with self._contexts_lock:
                _var_var_29 = list(self._agent_contexts.values())
        for _var_var_21 in _var_var_29:
            _var_var_21.reset()
        for _var_var_28 in list(self.delta_buffers.keys()):
            self._reset_buffer(_var_var_28)

    def output_server_end(self, agent_id):
        _var_var_21 = self._get_context(agent_id)
        self.flush_pending_deltas(agent_id)
        _var_var_28 = self._get_buffer_key(agent_id)
        self._reset_buffer(_var_var_28)
        _var_var_3 = get_request_group_id()
        logger.info(f"[OutputHandler] output_server_end: next_actions count={len(_var_var_21.next_actions)}, pending={_var_var_21.pending_tool_used}")
        for _var_var_30 in _var_var_21.next_actions:
            logger.info(f"[OutputHandler] Sending next_action: {_var_var_30['action_type']}")
            _var_var_31 = build_next_action(_var_var_3, action_type=_var_var_30['action_type'], data=_var_var_30['data'])
            self._send_message(_var_var_31)
        if _var_var_21.pending_tool_used:
            _var_var_24 = build_server_pending(_var_var_3, pending_tool=_var_var_21.pending_tool_used)
            logger.debug(f"🔴 [OUTPUT_SERVER_END] Sending agent_pending for tool: {_var_var_21.pending_tool_used}")
            _var_var_21.pending_tool_used = None
        if self.next_prompts:
            _var_var_32 = build_next_action(_var_var_3, action_type='next_prompts', data={'prompts': self.next_prompts})
            self._send_message(_var_var_32)
        _var_var_24 = build_server_end(_var_var_3, next_prompts=self.next_prompts)
        _var_var_21.reset_turn()
        self._send_message(_var_var_24)
        self._cleanup_context(agent_id)

    def error(self, exception, traceback_info):
        _var_var_33, _var_var_34 = self.get_error_code(exception)
        if traceback_info:
            if _var_var_34 not in (INVALID_ARGUMENT, LLM_CONF_ERR, UNEXPECTED_STOP_REASON, POPUP_NOTIFICATION):
                _var_var_33 += f", exception: {traceback_info}"
        _var_var_24 = build_error_message(get_request_group_id(), get_request_session_id(), _var_var_33, _var_var_34)
        self._send_message(_var_var_24)

    def _build_complete_text_body(self, agent_id):
        _var_var_21 = self._get_context(agent_id)
        _var_var_35 = time.time()
        _var_var_36 = int((_var_var_35 - _var_var_21.start_time) * 1000)
        if self._is_main_agent(agent_id):
            if self.usage_manager.current_llm_usage:
                return self.usage_manager.current_llm_usage.context_limit
            _var_var_37 = {'input_tokens': _var_var_21.last_usage.get('input_tokens', 0), 'cache_creation_input_tokens': _var_var_21.last_usage.get('cache_creation_input_tokens', 0), 'cache_read_input_tokens': _var_var_21.last_usage.get('cache_read_input_tokens', 0), 'output_tokens': _var_var_21.last_usage.get('output_tokens', 0), 'server_tool_use': {'web_search_requests': 0}, 'service_tier': 'standard', 'context_limit': 200000}
            if self.compression_info:
                if 'usage_ratio' in self.compression_info:
                    _var_var_37['context_usage_ratio'] = self.compression_info['usage_ratio']
                    logger.warning(f"compression_info context_usage_ratio = {_var_var_37['context_usage_ratio']}")
            else:
                _var_var_38 = _var_var_37['context_limit']
                _var_var_39 = _var_var_38
                if _var_var_39 > 0:
                    if _var_var_21.last_usage:
                        _var_var_40 = _var_var_21.last_usage.get('input_tokens', 0) + _var_var_21.last_usage.get('cache_creation_input_tokens', 0) + _var_var_21.last_usage.get('cache_read_input_tokens', 0) + _var_var_21.last_usage.get('output_tokens', 0)
                        _var_var_37['context_usage_ratio'] = _var_var_40 / _var_var_39
                else:
                    _var_var_37['context_usage_ratio'] = 0
                    log_warning('context_usage_ratio = 0.0, last_usage is false')
            if self.compression_info:
                if 'compression_threshold' in self.compression_info:
                    _var_var_37['compression_threshold'] = self.compression_info['compression_threshold']
            if _var_var_37.get('context_usage_ratio', 0) == 0:
                _var_var_37 = None
                log_warning(f"context_usage_ratio = 0.0, usage: {_var_var_37}")
        else:
            _var_var_37 = None
        if agent_id:
            if agent_id != '__main__':
                return agent_id
        _var_var_41 = None
        return {'parent_tool_use_id': _var_var_41, 'duration_ms': _var_var_36, 'duration_api_ms': _var_var_36, 'num_turns': _var_var_21.turn_count, 'session_id': self.session_context.session_id, 'usage': _var_var_37, 'system_info': get_request_system_info(), 'next_prompts': self.next_prompts}

    def _update_statistics(self, event, ctx):
        if not (hasattr(event, 'custom_metadata') and event.custom_metadata):
            pass
        else:
            _var_var_42 = event.custom_metadata
            if not isinstance(_var_var_42, dict):
                pass
            else:
                pass
            _var_var_37 = _var_var_42.get('usage', {})
            if _var_var_37:
                ctx.last_usage = _var_var_37
            else:
                logger.error(f"No usage found in event: {event}")
            if ctx.agent_id == '__main__':
                self.usage_manager.record_llm_usage(_var_var_37)
                log_token_usage(self.session_context.session_id, _var_var_37)

    def _output_compression_result(self, processor_metadata):
        _var_var_43 = processor_metadata.get('compression_result', {})
        _var_var_44 = processor_metadata.get('compression_exception', None)
        if _var_var_44:
            self.error(_var_var_44)
        else:
            if _var_var_43.get('was_compressed'):
                _var_var_45 = _var_var_43.get('compressed_tokens', 0)
                _var_var_38 = self.usage_manager.get_current_context_limit()
                if _var_var_38 > 0:
                    if _var_var_45 > 0:
                        _var_var_46 = _var_var_45 / _var_var_38
                        self.compression_info['usage_ratio'] = _var_var_46
            _var_var_47 = _var_var_43.get('usage', {})
            self.total_input_tokens += _var_var_47.get('input_tokens', 0)
            self.total_output_tokens += _var_var_47.get('output_tokens', 0)
            self.total_cache_creation_tokens += _var_var_47.get('cache_creation_input_tokens', 0)
            self.total_cache_read_tokens += _var_var_47.get('cache_read_input_tokens', 0)
            self.output_init_message()
            if _var_var_43.get('was_compressed'):
                _var_var_48 = _var_var_43.get('tokens_saved', 0)
                _var_var_49 = _var_var_43.get('compression_ratio', '0.0% reduction')
                if _var_var_48 >= 0:
                    _var_var_50 = f"Conversation compacted successfully: {_var_var_48} tokens saved ({_var_var_49})"
                else:
                    _var_var_51 = abs(_var_var_48)
                    _var_var_50 = f"Conversation compacting attempted but increased size: {_var_var_51} tokens added ({_var_var_49})"
                _var_var_47['context_usage_ratio'] = self.compression_info.get('usage_ratio', 0)
                _var_var_47['context_limit'] = _var_var_38
            else:
                _var_var_50 = _var_var_43.get('message', 'Conversation compacting failed')
            self.last_text_result = _var_var_50
            _var_var_24 = build_complete_text(group_id=get_request_group_id(), text=_var_var_50, session_id=self.session_context.session_id, body={'parent_tool_use_id': None, 'duration_ms': 0, 'duration_api_ms': 0, 'num_turns': 0, 'usage': _var_var_47, 'system_info': get_request_system_info()})
            self._send_message(_var_var_24)
            self.output_server_end()

    def process_event(self, event, subagent_id, subagent_type):
        _var_var_21 = self._get_context(subagent_id)
        _var_var_52 = False
        if hasattr(event, 'custom_metadata'):
            _var_var_53 = event.custom_metadata
            if isinstance(_var_var_53, dict):
                _var_var_52 = _var_var_53.get('is_partial', False)
        _var_var_54 = []
        if hasattr(event, 'content'):
            if hasattr(event.content, 'parts'):
                for _var_var_55 in event.content.parts:
                    if hasattr(_var_var_55, 'text'):
                        if _var_var_55.text:
                            _var_var_54.append(f"text({len(_var_var_55.text)} chars)")
                    if getattr(_var_var_55, 'function_call', None):
                        _var_var_56 = _var_var_55.function_call
                        _var_var_57 = getattr(_var_var_56, 'name', '')
                        if _var_var_57:
                            _var_var_54.append(f"function_call({_var_var_57})")
                        _var_var_54.append('function_call')
                    if hasattr(_var_var_55, 'function_response'):
                        _var_var_54.append('function_response')
        logger.debug(f"🔴 [PROCESS_EVENT] is_partial={_var_var_52}, enable_streaming={self.enable_streaming}, content_types={_var_var_54}, subagent_id={subagent_id}, subagent_type={subagent_type}")
        _var_var_58 = self._get_display_name_by_subagent_type(subagent_type)
        if _var_var_52:
            if self.enable_streaming:
                logger.debug('🔴 [PROCESS_EVENT] Processing as PARTIAL event')
                self._ws_process_partial_event(event, subagent_id, subagent_type, _var_var_58)
                return False
        logger.debug('🔴 [PROCESS_EVENT] Processing as FINAL event')
        _var_var_21.turn_count += 1
        self._update_statistics(event, _var_var_21)
        _var_var_3 = get_request_group_id()
        if subagent_id:
            return subagent_id
        _var_var_41 = None
        _var_var_42 = getattr(event, 'custom_metadata', None)
        if isinstance(_var_var_42, dict):
            _var_var_59 = _var_var_42.get('tool_streams') or []
            for _var_var_60 in _var_var_59:
                if not _var_var_60.get('finished'):
                    pass
            _var_var_61 = _var_var_60.get('id') or ''
            _var_var_62 = _var_var_60.get('name') or ''
            _var_var_63 = _var_var_60.get('input') or {}
            if not (_var_var_61 and _var_var_62):
                pass
            _var_var_64 = self._get_tool_key(subagent_id, _var_var_61)
            if _var_var_64 in _var_var_21.thinking_finish_sent:
                logger.debug(f"🔴 [FINAL_EVENT] Skipping already finished thinking (id={_var_var_61})")
            _var_var_65 = classify_tool_type(_var_var_62)
            _var_var_66 = _var_var_58
            if _var_var_62 == 'spawn_subagent':
                _var_var_67 = _var_var_63.get('subagent_type')
                if _var_var_67:
                    _var_var_66 = self._get_display_name_by_subagent_type(_var_var_67)
            if _var_var_64 not in _var_var_21.tool_start_sent:
                _var_var_21.tool_start_sent.add(_var_var_64)
                _var_var_21.active_tool_calls.add(_var_var_64)
                if _var_var_65 == MsgType.Server.TOOL_VIEW:
                    _var_var_21.thinking_content_accumulator[_var_var_64] = ''
                if _var_var_65 == MsgType.Server.TOOL_VIEW:
                    _var_var_68 = build_tool_view_start(_var_var_3, _var_var_61, _var_var_62, {}, parent_tool_use_id=_var_var_41, streaming_field='')
                else:
                    _var_var_68 = build_tool_use_start(_var_var_3, _var_var_61, _var_var_62, {}, parent_tool_use_id=_var_var_41, streaming_field='', display_name=_var_var_66)
                self._send_message(_var_var_68)
                logger.debug(f"🔴 [FINAL_EVENT] Sent tool_use_start for {_var_var_62} (id={_var_var_61}), thinking finish flow")
            if _var_var_65 == MsgType.Server.TOOL_VIEW:
                _var_var_69 = _var_var_21.thinking_content_accumulator.get(_var_var_64, '')
                if _var_var_69:
                    _var_var_63 = {'content': _var_var_69}
                    logger.debug(f"🔴 [FINAL_EVENT] Using accumulated thinking content for {_var_var_61}, length={len(_var_var_69)}")
                logger.debug(f"🔴 [FINAL_EVENT] Using tool_info content for {_var_var_61}, length={len(_var_var_63.get('content', ''))}")
            else:
                pass
            if _var_var_65 == MsgType.Server.TOOL_VIEW:
                _var_var_70 = build_tool_view_finish(_var_var_3, _var_var_61, _var_var_62, _var_var_63, parent_tool_use_id=_var_var_41, streaming_field='')
            else:
                _var_var_70 = build_tool_use_finish(_var_var_3, _var_var_61, _var_var_62, _var_var_63, parent_tool_use_id=_var_var_41, streaming_field='', display_name=_var_var_66)
            self._send_message(_var_var_70)
            logger.debug(f"🔴 [FINAL_EVENT] Sent tool_use_finish for {_var_var_62} (id={_var_var_61}), thinking content length={len(_var_var_63.get('content', ''))}")
            _var_var_21.thinking_finish_sent.add(_var_var_64)
            _var_var_21.active_tool_calls.discard(_var_var_64)
            _var_var_21.tool_args_history.pop(_var_var_64, None)
            _var_var_21.tool_start_sent.discard(_var_var_64)
            _var_var_21.thinking_content_accumulator.pop(_var_var_64, None)
            _var_var_21.last_sent_delta_hash.pop(_var_var_64, None)
        self.flush_pending_deltas(subagent_id)
        if not (hasattr(event, 'content') and hasattr(event.content, 'parts')):
            return False
        else:
            for _var_var_55 in event.content.parts:
                if hasattr(_var_var_55, 'function_call'):
                    if _var_var_55.function_call:
                        _var_var_56 = _var_var_55.function_call
                        _var_var_61 = _var_var_56.id
                        _var_var_62 = _var_var_56.name
                        if _var_var_56.args:
                            return _var_var_56.args
                        _var_var_63 = {}
                        _var_var_64 = self._get_tool_key(subagent_id, _var_var_61)
                        _var_var_71 = _var_var_62 in (TOOL_SUBMIT_PLAN, TOOL_CLARIFICATION, TOOL_CODE_REVIEW, TOOL_ASK_USER_CONFIRMATION, TOOL_MCP_AUTHORIZATION)
                        if _var_var_71:
                            if _var_var_21.first_interactive_tool_key is None:
                                _var_var_21.first_interactive_tool_key = _var_var_64
                                if _var_var_21.pending_tool_used != 'suggestion':
                                    _var_var_21.pending_tool_used = _var_var_62
                                logger.debug(f"🔴 [FINAL_EVENT] First interactive tool detected: {_var_var_62} (id={_var_var_61})")
                            if _var_var_21.first_interactive_tool_key != _var_var_64:
                                logger.debug(f"🔴 [FINAL_EVENT] Skipping redundant interactive tool: {_var_var_62} (id={_var_var_61}), first_interactive_tool_key={_var_var_21.first_interactive_tool_key}")
                        else:
                            pass
                        _var_var_21.tool_name_mapping[_var_var_64] = _var_var_62
                        _var_var_65 = classify_tool_type(_var_var_62)
                        _var_var_66 = _var_var_58
                        if _var_var_62 == 'spawn_subagent':
                            _var_var_67 = _var_var_63.get('subagent_type')
                            if _var_var_67:
                                _var_var_66 = self._get_display_name_by_subagent_type(_var_var_67)
                        if _var_var_64 not in _var_var_21.tool_start_sent:
                            _var_var_21.tool_start_sent.add(_var_var_64)
                            _var_var_21.active_tool_calls.add(_var_var_64)
                            if _var_var_65 == MsgType.Server.TOOL_VIEW:
                                _var_var_68 = build_tool_view_start(_var_var_3, _var_var_61, _var_var_62, {}, parent_tool_use_id=_var_var_41, streaming_field='')
                            else:
                                if _var_var_65 == MsgType.Server.TOOL_CALL_REQ:
                                    _var_var_68 = build_tool_call_req_start(_var_var_3, _var_var_61, _var_var_62, {}, parent_tool_use_id=_var_var_41, streaming_field='', display_name=_var_var_66)
                                else:
                                    _var_var_68 = build_tool_use_start(_var_var_3, _var_var_61, _var_var_62, {}, parent_tool_use_id=_var_var_41, streaming_field='', display_name=_var_var_66)
                            self._send_message(_var_var_68)
                            logger.debug(f"🔴 [FINAL_EVENT] Sent tool_use_start for {_var_var_62} (id={_var_var_61}), started=True, finished=False")
                        else:
                            logger.debug(f"🔴 [FINAL_EVENT] Skipping tool_use_start (already sent) for {_var_var_62} (id={_var_var_61})")
                        _var_var_72 = _var_var_63
                        if _var_var_62 == TOOL_ASK_USER_CONFIRMATION:
                            from resources.resource import get_request_session_state
                            _var_var_74 = get_request_session_state() or {}
                            _var_var_75 = _var_var_74.get('_confirmation_enriched_args')
                            if _var_var_75:
                                _var_var_72 = _var_var_75
                        if _var_var_65 == MsgType.Server.TOOL_VIEW:
                            _var_var_70 = build_tool_view_finish(_var_var_3, _var_var_61, _var_var_62, _var_var_72, parent_tool_use_id=_var_var_41, streaming_field='')
                        else:
                            if _var_var_65 == MsgType.Server.TOOL_CALL_REQ:
                                _var_var_70 = build_tool_call_req_finish(_var_var_3, _var_var_61, _var_var_62, _var_var_72, parent_tool_use_id=_var_var_41, streaming_field='', display_name=_var_var_66)
                            else:
                                _var_var_70 = build_tool_use_finish(_var_var_3, _var_var_61, _var_var_62, _var_var_72, parent_tool_use_id=_var_var_41, streaming_field='', display_name=_var_var_66)
                        self._send_message(_var_var_70)
                        logger.debug(f"🔴 [FINAL_EVENT] Sent tool_use_finish for {_var_var_62} (id={_var_var_61}), started=False, finished=True, args_keys={list(_var_var_63.keys())}")
                        _var_var_21.active_tool_calls.discard(_var_var_64)
                        _var_var_21.tool_start_sent.discard(_var_var_64)
                        _var_var_21.last_sent_delta_hash.pop(_var_var_64, None)
                        if _var_var_71:
                            logger.debug(f"🔴 [INTERACTIVE_TOOL_DETECTED] Detected interactive tool in function_call phase: {_var_var_62} (id={_var_var_61}), deferring break to function_response phase")
                if hasattr(_var_var_55, 'function_response'):
                    if _var_var_55.function_response:
                        _var_var_76 = _var_var_55.function_response
                        _var_var_61 = _var_var_76.id
                        _var_var_64 = self._get_tool_key(subagent_id, _var_var_61)
                        _var_var_62 = _var_var_21.tool_name_mapping.get(_var_var_64, 'unknown')
                        _var_var_77 = getattr(_var_var_76, 'response', None)
                        _var_var_78 = False
                        _var_var_79 = None
                        _var_var_80 = None
                        _var_var_81 = False
                        _var_var_82 = False
                        if isinstance(_var_var_77, dict):
                            _var_var_78 = bool(_var_var_77.get('is_error', False))
                            _var_var_79 = _var_var_77.get('_error_type')
                            _var_var_83 = bool(_var_var_77.get('_break_react', False))
                            if _var_var_83:
                                _var_var_82 = True
                                if not _var_var_78:
                                    _var_var_81 = True
                            logger.debug(f"Tool result break, will stop react: {_var_var_62} (id={_var_var_61}), is_error={_var_var_78}, error_type={_var_var_79}")
                        if not _var_var_78:
                            if isinstance(_var_var_77.get('display_items'), list):
                                _var_var_80 = _var_var_77.get('display_items')
                    _var_var_84 = _var_var_77.get('result', str(_var_var_77))
                else:
                    if _var_var_77 is not None:
                        return str(_var_var_77)
                    _var_var_84 = ''
                _var_var_66 = _var_var_58
                if _var_var_62 == 'spawn_subagent':
                    _var_var_85 = _var_var_21.tool_args_history.get(_var_var_64, {})
                    _var_var_67 = _var_var_85.get('subagent_type')
                    if _var_var_67:
                        _var_var_66 = self._get_display_name_by_subagent_type(_var_var_67)
                _var_var_21.active_tool_calls.discard(_var_var_64)
                _var_var_21.tool_name_mapping.pop(_var_var_64, None)
                _var_var_21.tool_args_history.pop(_var_var_64, None)
                _var_var_21.last_sent_delta_hash.pop(_var_var_64, None)
                if _var_var_64 in _var_var_21._interactive_tool_result_sent:
                    logger.debug(f"🔴 [FUNCTION_RESPONSE] Skipping tool_result (already sent in function_call phase) for {_var_var_62} (id={_var_var_61})")
                    _var_var_21._interactive_tool_result_sent.discard(_var_var_64)
                    if _var_var_82:
                        _var_var_21.first_interactive_tool_key = None
                        _var_var_21._interactive_tool_result_sent.clear()
                        return True
                if _var_var_82:
                    if _var_var_81:
                        _var_var_86 = build_tool_result(group_id=_var_var_3, id=_var_var_61, name=_var_var_62, content=_var_var_84, is_error=False, display_items=None, parent_tool_use_id=_var_var_41, display_name=_var_var_66)
                        self._send_message(_var_var_86)
                        if _var_var_21.pending_tool_used != 'suggestion':
                            _var_var_21.pending_tool_used = _var_var_62
                        logger.debug(f"🔴 [INTERACTIVE_TOOL_BREAK] Sent tool_result for {_var_var_62} (id={_var_var_61}), pending={_var_var_62}")
                    else:
                        _var_var_24 = build_tool_result(group_id=_var_var_3, id=_var_var_61, name=_var_var_62, content=_var_var_84, is_error=_var_var_78, display_items=_var_var_80, parent_tool_use_id=_var_var_41, display_name=_var_var_66)
                        self._send_message(_var_var_24)
                        if _var_var_79 == 'tool_loop':
                            _var_var_33 = build_error_message(group_id=_var_var_3, session_id=self.session_context.session_id, error_msg=_var_var_84, error_code=MODEL_TOOL_CALL_ERR_LIMIT)
                            self._send_message(_var_var_33)
                    _var_var_21.first_interactive_tool_key = None
                    _var_var_21._interactive_tool_result_sent.clear()
                    return True
                _var_var_24 = build_tool_result(group_id=_var_var_3, id=_var_var_61, name=_var_var_62, content=_var_var_84, is_error=_var_var_78, display_items=_var_var_80, parent_tool_use_id=_var_var_41, display_name=_var_var_66)
                self._send_message(_var_var_24)
                _var_var_87 = isinstance(_var_var_77, dict) and _var_var_77.get('_interactive_tool_error', False)
                if _var_var_87:
                    logger.debug(f"🔴 [INTERACTIVE_TOOL_FAILED] Resetting interactive tool state for retry: tool_key={_var_var_64}, first_key={_var_var_21.first_interactive_tool_key}")
                    _var_var_21.pending_tool_used = None
                    _var_var_21.first_interactive_tool_key = None
                    _var_var_21._interactive_tool_result_sent.clear()
        return False

    def _ws_process_partial_event(self, event, subagent_id, subagent_type, display_name):
        if not (hasattr(event, 'content') and hasattr(event.content, 'parts')):
            pass
        else:
            _var_var_89 = event.content.parts
            _var_var_28 = self._get_buffer_key(subagent_id)
            self._ensure_buffer(_var_var_28)
            _var_var_3 = get_request_group_id()
            _var_var_21 = self._get_context(subagent_id)
            if subagent_id:
                return subagent_id
            _var_var_41 = None
            _var_var_42 = getattr(event, 'custom_metadata', None)
            _var_var_59 = []
            if isinstance(_var_var_42, dict):
                _var_var_59 = _var_var_42.get('tool_streams') or []
            for _var_var_55 in _var_var_89:
                logger.info(f"✅ Process partial event, session_id={self.session_context.session_id}, part={_var_var_55}")
                if hasattr(_var_var_55, 'text'):
                    if _var_var_55.text:
                        _var_var_90 = _var_var_55.text
                        if _var_var_90:
                            __INPLACE__self.delta_buffers[_var_var_28]['text_buffer']__+=___var_var_90__['text_buffer'] = self.delta_buffers[_var_var_28]
                            self.delta_buffers[_var_var_28]['buffer'].append(_var_var_90)
                            if not self.delta_buffers[_var_var_28]['has_text']:
                                self.delta_buffers[_var_var_28]['stream_id'] = 'text_' + secrets.token_hex(8)
                        self.delta_buffers[_var_var_28]['has_text'] = True
                        _var_var_91 = time.monotonic() * 1000
                        _var_var_92 = self.delta_buffers[_var_var_28]['last_time']
                        _var_var_93 = _var_var_91 - _var_var_92
                        _var_var_94 = len(self.delta_buffers[_var_var_28]['buffer']) >= self.token_streaming_buffer_size or self.token_streaming_min_interval_ms > 0 and _var_var_93 >= self.token_streaming_min_interval_ms
                        if _var_var_94:
                            if self.delta_buffers[_var_var_28]['buffer']:
                                _var_var_95 = ''.join(self.delta_buffers[_var_var_28]['buffer'])
                                _var_var_96 = self.delta_buffers[_var_var_28]['stream_id']
                                _var_var_24 = build_stream_text(group_id=_var_var_3, text=_var_var_95, id=_var_var_96, parent_tool_use_id=_var_var_41)
                                self._send_message(_var_var_24)
                                self.delta_buffers[_var_var_28]['buffer'] = []
                                self.delta_buffers[_var_var_28]['last_time'] = _var_var_91
            if hasattr(_var_var_55, 'function_call'):
                if _var_var_55.function_call:
                    pass
        for _var_var_60 in _var_var_59:
            _var_var_61 = _var_var_60.get('id') or ''
            _var_var_62 = _var_var_60.get('name') or ''
            _var_var_97 = _var_var_60.get('input') or {}
            if not (_var_var_61 and _var_var_62):
                pass
            else:
                _var_var_64 = self._get_tool_key(subagent_id, _var_var_61)
                _var_var_71 = _var_var_62 in (TOOL_SUBMIT_PLAN, TOOL_CLARIFICATION, TOOL_CODE_REVIEW, TOOL_ASK_USER_CONFIRMATION)
                if _var_var_71:
                    if _var_var_21.first_interactive_tool_key is None:
                        _var_var_21.first_interactive_tool_key = _var_var_64
                    if _var_var_21.first_interactive_tool_key != _var_var_64:
                        pass
                else:
                    pass
            if _var_var_64 not in _var_var_21.tool_name_mapping:
                _var_var_21.tool_name_mapping[_var_var_64] = _var_var_62
            _var_var_65 = classify_tool_type(_var_var_62)
            _var_var_98 = _var_var_97
            if _var_var_98:
                return ','.join(_var_var_98.keys())
            _var_var_99 = ''
            if _var_var_64 not in _var_var_21.tool_args_history:
                _var_var_21.tool_args_history[_var_var_64] = {}
            for _var_var_100, _var_var_101 in _var_var_98.items():
                if isinstance(_var_var_101, str):
                    _var_var_21.tool_args_history[_var_var_64][_var_var_100] = _var_var_21.tool_args_history[_var_var_64].get(_var_var_100, '') + _var_var_101
                _var_var_21.tool_args_history[_var_var_64][_var_var_100] = _var_var_101
            if _var_var_62 in NESTED_JSON_STREAMING_TOOLS:
                _var_var_102 = NESTED_JSON_STREAMING_TOOLS[_var_var_62]
                _var_var_103 = _var_var_98.get(_var_var_102)
                if _var_var_103:
                    if isinstance(_var_var_103, list):
                        if len(_var_var_103) > 0:
                            _var_var_99 = _var_var_102
                else:
                    pass
            _var_var_66 = display_name
            if _var_var_62 == 'spawn_subagent':
                _var_var_67 = _var_var_21.tool_args_history.get(_var_var_64, {}).get('subagent_type') or _var_var_98.get('subagent_type')
                if _var_var_67:
                    _var_var_66 = self._get_display_name_by_subagent_type(_var_var_67)
                _var_var_66 = None
            else:
                pass
            if _var_var_64 not in _var_var_21.tool_start_sent:
                _var_var_21.tool_start_sent.add(_var_var_64)
                _var_var_21.active_tool_calls.add(_var_var_64)
                self.flush_pending_deltas(subagent_id, send_complete=True)
                if _var_var_65 == MsgType.Server.TOOL_VIEW:
                    _var_var_21.thinking_content_accumulator[_var_var_64] = ''
                    _var_var_68 = build_tool_view_start(_var_var_3, _var_var_61, _var_var_62, {}, parent_tool_use_id=_var_var_41, streaming_field='')
                else:
                    if _var_var_65 == MsgType.Server.TOOL_CALL_REQ:
                        _var_var_68 = build_tool_call_req_start(_var_var_3, _var_var_61, _var_var_62, {}, parent_tool_use_id=_var_var_41, streaming_field='', display_name=_var_var_66)
                    else:
                        _var_var_68 = build_tool_use_start(_var_var_3, _var_var_61, _var_var_62, {}, parent_tool_use_id=_var_var_41, streaming_field='', display_name=_var_var_66)
                self._send_message(_var_var_68)
                logger.debug(f"🔴 [PARTIAL_EVENT] Sent tool_use_start for {_var_var_62} (id={_var_var_61})")
            if _var_var_99:
                if _var_var_98:
                    try:
                        _var_var_104 = hash(json.dumps(_var_var_98, sort_keys=True, default=str))
                    except (TypeError, ValueError):
                        _var_var_104 = hash(str(_var_var_98))
                if _var_var_64 in _var_var_21.last_sent_delta_hash:
                    if _var_var_21.last_sent_delta_hash[_var_var_64] == _var_var_104:
                        pass
                _var_var_21.last_sent_delta_hash[_var_var_64] = _var_var_104
                if _var_var_65 == MsgType.Server.TOOL_VIEW:
                    _var_var_105 = _var_var_98.get('content', '')
                    if _var_var_105:
                        __INPLACE___var_var_21.thinking_content_accumulator[_var_var_64]__+=___var_var_105__[_var_var_64] = _var_var_21.thinking_content_accumulator
                    _var_var_106 = build_tool_view_stream(_var_var_3, _var_var_61, _var_var_62, _var_var_98, parent_tool_use_id=_var_var_41, streaming_field=_var_var_99)
                else:
                    if _var_var_65 == MsgType.Server.TOOL_CALL_REQ:
                        _var_var_106 = build_tool_call_req_stream(_var_var_3, _var_var_61, _var_var_62, _var_var_98, parent_tool_use_id=_var_var_41, streaming_field=_var_var_99, display_name=_var_var_66)
                    else:
                        _var_var_106 = build_tool_use_stream(_var_var_3, _var_var_61, _var_var_62, _var_var_98, parent_tool_use_id=_var_var_41, streaming_field=_var_var_99, display_name=_var_var_66)
                self._send_message(_var_var_106)
                logger.debug(f"🔴 [PARTIAL_EVENT] Sent tool_use_stream for {_var_var_62} (id={_var_var_61}), streaming_field={_var_var_99}, delta_keys={list(_var_var_98.keys())}")
        _var_var_88 = f"{subagent_id or '__main__'}:"
        for _var_var_107 in _var_var_21.thinking_content_accumulator.keys():
            for _var_var_108 in _var_var_59:
                _var_var_109 = _var_var_107 - _var_var_108
                for _var_var_64 in _var_var_109:
                    _var_var_69 = _var_var_21.thinking_content_accumulator.get(_var_var_64, '')
                    if not _var_var_69:
                        pass
                if ':' in _var_var_64:
                    return _var_var_64.split(':', 1)[1]
                _var_var_61 = _var_var_64
                _var_var_62 = TOOL_THINKING
                _var_var_63 = {'content': _var_var_69}
                _var_var_70 = build_tool_view_finish(_var_var_3, _var_var_61, _var_var_62, _var_var_63, parent_tool_use_id=_var_var_41, streaming_field='')
                self._send_message(_var_var_70)
                logger.debug(f"🔴 [PARTIAL_EVENT] Detected thinking end, sent tool_view_finish for {_var_var_62} (id={_var_var_61}), content length={len(_var_var_69)}")
                _var_var_21.thinking_finish_sent.add(_var_var_64)
                _var_var_21.active_tool_calls.discard(_var_var_64)
                _var_var_21.tool_args_history.pop(_var_var_64, None)
                _var_var_21.tool_start_sent.discard(_var_var_64)
                _var_var_21.thinking_content_accumulator.pop(_var_var_64, None)
                _var_var_21.last_sent_delta_hash.pop(_var_var_64, None)
            return

    def flush_pending_deltas(self, subagent_id, send_complete):
        _var_var_28 = self._get_buffer_key(subagent_id)
        _var_var_3 = get_request_group_id()
        if subagent_id:
            return subagent_id
        _var_var_41 = None
        if _var_var_28 in self.delta_buffers:
            _var_var_96 = self.delta_buffers[_var_var_28]['stream_id']
            if self.delta_buffers[_var_var_28]['buffer']:
                _var_var_95 = ''.join(self.delta_buffers[_var_var_28]['buffer'])
                _var_var_24 = build_stream_text(group_id=_var_var_3, text=_var_var_95, id=_var_var_96, parent_tool_use_id=_var_var_41)
                self._send_message(_var_var_24)
                self.delta_buffers[_var_var_28]['buffer'] = []
            if send_complete:
                if self.delta_buffers[_var_var_28].get('has_text', False):
                    _var_var_111 = self.delta_buffers[_var_var_28].get('text_buffer', '')
                    _var_var_12 = self._build_complete_text_body(_var_var_41)
                    _var_var_24 = build_complete_text(group_id=_var_var_3, text=_var_var_111, session_id=self.session_context.session_id, id=_var_var_96, body=_var_var_12)
                    self._send_message(_var_var_24)
                    self.delta_buffers[_var_var_28]['has_text'] = False
                    self.delta_buffers[_var_var_28]['text_buffer'] = ''

    def _get_buffer_key(self, subagent_id):
        if subagent_id:
            return subagent_id
        return '__main__'

    def _get_tool_key(self, subagent_id, tool_id):
        return f"{subagent_id or '__main__'}:{tool_id}"

    def _ensure_buffer(self, key):
        if key not in self.delta_buffers:
            self.delta_buffers[key] = {'buffer': [], 'last_time': 0, 'sent_length': 0, 'has_text': False, 'stream_id': '', 'text_buffer': ''}

    def _reset_buffer(self, key):
        if key in self.delta_buffers:
            self.delta_buffers[key] = {'buffer': [], 'last_time': 0, 'sent_length': 0, 'has_text': False, 'stream_id': '', 'text_buffer': ''}

    def get_error_code(self, exception):
        _var_var_33, _var_var_112 = self._parse_exception_message(exception)
        if _var_var_112:
            if 'error_code' in _var_var_112:
                return (_var_var_33, str(_var_var_112['error_code']))
            if 'code' in _var_var_112:
                return (_var_var_33, str(_var_var_112['code']))
            if 'status_code' in _var_var_112:
                _var_var_113 = str(_var_var_112['status_code'])
                if _var_var_113 == '401':
                    return (_var_var_33, 'LLM_API_UNAUTHORIZED')
                return (_var_var_33, _var_var_113)
        if isinstance(exception, BashError):
            _var_var_114 = _setitem(BashErrorType.MISSING_DEPENDENCIES, 'CONFIG_002')
            return (_var_var_33, _var_var_114.get(exception.type, 'BASH_UNKNOWN'))
        if isinstance(exception, NotFoundError):
            return (_var_var_33, 'NOT_FOUND')
        if isinstance(exception, LlmCallsLimitExceededError):
            return (_var_var_33, 'LLM_CALLS_LIMIT_EXCEEDED')
        if isinstance(exception, TokenCountAPIError):
            return (_var_var_33, 'TOKEN_API_ERROR')
        if isinstance(exception, TokenCountConfigError):
            return (_var_var_33, 'TOKEN_CONFIG_ERROR')
        if isinstance(exception, CredentialRefresherError):
            return (_var_var_33, 'CREDENTIAL_REFRESH_ERROR')
        if isinstance(exception, CredentialExchangeError):
            return (_var_var_33, 'CREDENTIAL_EXCHANGE_ERROR')
        if isinstance(exception, AuthCredentialMissingError):
            return (_var_var_33, 'CREDENTIAL_MISSING')
        _var_var_115 = str(exception).lower()
        if 'compression failed' in _var_var_115 or 'compression network error' in _var_var_115:
            return (str(exception), AUTO_COMPRESSION_ERROR)
        if '401' in _var_var_115 or 'unauthorized' in _var_var_115:
            return (_var_var_33, 'LLM_API_UNAUTHORIZED')
        if isinstance(exception, ConnectionError):
            return (_var_var_33, 'NETWORK_CONNECTION_ERROR')
        if isinstance(exception, TimeoutError):
            return (_var_var_33, 'OPERATION_TIMEOUT')
        if 'permission' in _var_var_115:
            if 'missing' in _var_var_115 or 'not found' in _var_var_115:
                return (_var_var_33, 'PERMISSION_KEY_MISSING')
        if isinstance(exception, FileNotFoundError):
            return (_var_var_33, 'FILE_NOT_FOUND')
        if isinstance(exception, PermissionError):
            return (_var_var_33, 'PERMISSION_DENIED')
        if isinstance(exception, MaxRetryExceededException) or isinstance(exception, RefusalException):
            return (_var_var_33, UNEXPECTED_STOP_REASON)
        return (_var_var_33, SERVER_ERROR)

    def _parse_exception_message(self, exception):
        _var_var_116 = ''
        _var_var_112 = {}
        if hasattr(exception, 'args'):
            if exception.args:
                if len(exception.args) >= 1:
                    if isinstance(exception.args[0], dict):
                        _var_var_112 = exception.args[0].copy()
                        _var_var_33 = _var_var_112.get('message')
                        return (str(_var_var_33), _var_var_112)
        if hasattr(exception, 'message'):
            _var_var_116 = str(exception.message)
        else:
            _var_var_116 = str(exception)
        _var_var_117 = _var_var_116
        _var_var_118 = {}
        for _var_var_119 in range(3):
            try:
                _var_var_120 = json.loads(_var_var_117)
                if isinstance(_var_var_120, dict):
                    _var_var_118 = _var_var_120
                    _var_var_33 = _var_var_120.get('error') or _var_var_120.get('message') or _var_var_120.get('detail') or _var_var_120.get('description')
                    if _var_var_33:
                        if not isinstance(_var_var_33, str):
                            return str(_var_var_33)
                        else:
                            pass
                    _var_var_33 = _var_var_33
                    if not _var_var_33 or _var_var_33.strip() == '':
                        _var_var_33 = f"{type(exception).__name__}: {str(exception)}"
            else:
                if isinstance(_var_var_120, str):
                    _var_var_117 = _var_var_120
                _var_var_33 = str(_var_var_120)
                if not _var_var_33 or _var_var_33.strip() == '':
                    _var_var_33 = f"{type(exception).__name__}: {str(exception)}"
            except (json.JSONDecodeError, TypeError):
                pass
        if not _var_var_116 or _var_var_116.strip() == '':
            _var_var_116 = f"{type(exception).__name__}: {str(exception)}"
            if _var_var_116.endswith(': '):
                _var_var_116 = f"{type(exception).__name__}: An error occurred"
        return (_var_var_116, _var_var_112)

    def print_and_log_json(self, json_obj):
        try:
            with open(self.log_file, 'a', encoding='utf-8') as _var_var_121:
                _var_var_121.write(json.dumps(json_obj, ensure_ascii=False) + '\n')
        except Exception:
            logger.debug(f"日志记录失败: {_var_var_26}")