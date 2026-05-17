def _setup_ssl_cert():
    import os as _var_var_0
    import sys as _var_var_1
    if not getattr(_var_var_1, 'frozen', False):
        pass
    else:
        pass
    _var_var_2 = getattr(_var_var_1, '_MEIPASS', _var_var_0.path.dirname(_var_var_1.executable))
    _var_var_3 = _var_var_0.path.join(_var_var_2, 'certs', 'cacert.pem')
    if _var_var_0.path.exists(_var_var_3):
        _var_var_0.environ['SSL_CERT_FILE'] = _var_var_3
        _var_var_0.environ['REQUESTS_CA_BUNDLE'] = _var_var_3

_setup_ssl_cert()
import time
_STARTUP_TIME = time.time()
import argparse
import asyncio
import contextlib
import copy
from dataclasses import asdict
import json
import logging
import os
import signal
import subprocess
import sys
import traceback
import warnings
from typing import Any, Dict, List, Optional, Tuple
from d_ifyrmg.f_iuinbazc import log_error, log_info, log_warning
os.environ.setdefault('ADK_CAPTURE_MESSAGE_CONTENT_IN_SPANS', 'false')
if sys.platform.startswith('win'):
    try:
        os.environ.setdefault('PYTHONIOENCODING', 'utf-8')
    except Exception:
        pass
else:
    pass
from d_ifyrmg.f_3oz2e78s import disable_logging
disable_logging()
warnings.filterwarnings('ignore', category=UserWarning)
from monkey_patch import apply_monkey_patch
apply_monkey_patch()
from pathlib import Path
from google.adk.events import Event
from google.adk.events.event_actions import EventActions
from google.adk.runners import RunConfig, Runner
from google.genai import types
from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import ForkSource
from d_qyrtud.d_agugpj.d_p3zm5k.f_oc3qkjm0 import WebSocketOutputHandler
from d_is4skz.f_qui7a609 import get_version, get_version_info
from d_is4skz.d_9zfim4 import get_after_agent_callback, get_after_model_callbacks, get_after_tool_callbacks, get_before_model_callbacks, get_before_tool_callbacks
from d_is4skz.d_g85mdm import Settings, ensure_verdent_dir, get_configured_settings, setup_credentials, setup_environment
from d_is4skz.d_g85mdm.f_pav6c5mw import is_debug_mode
from d_is4skz.d_t03vcd import ProcessorManager, ReferenceProcessor, RuleProcessor
from d_is4skz.d_t03vcd.f_nw1cmwts import BuiltinCommandsProcessor
from d_is4skz.d_t03vcd.f_wkatkgbv import ManagerModeProcessor
from d_is4skz.d_t03vcd.f_8xzx227m import PlanModeProcessor
from d_is4skz.d_t03vcd.f_e21onvmj import RuleFileMonitor
from d_is4skz.f_bltlfsia import get_agent_async, get_manager_agent_async
from d_is4skz.d_d9l768 import SessionContext, SessionManager
from dynamic_env_status import get_environment_info
from d_k81eg9.f_c1qashh2 import DEFAULT_DANGER_LARGE, DEFAULT_DANGER_SMALL, DEFAULT_LARGE_WINDOW_THRESHOLD, DEFAULT_RATIO_LARGE, DEFAULT_RATIO_SMALL, TokenBudgetManager
from d_jix6my.f_il1wj8w6 import get_model_config
from resources.resource import get_request_connection_manager, get_request_fork_source, get_request_output_handler, get_request_resume_session_id, get_request_system_info, get_request_websocket, set_request_group_id, set_request_output_handler, set_request_session_id, set_request_session_state
from system_prompt import ENV_INFO_TEMPLATE, SYSTEM_REMINDER_PREFIX
from d_66v23w.f_9hhnv3a4 import get_all_available_skills
from d_ifyrmg.f_tpxn942w import cleanup_http_logger, setup_http_logger
from d_ifyrmg.f_p4juk04e import cleanup_session_logger, setup_session_logger
from d_ifyrmg.f_buop87gn import set_current_span_attributes, start_as_current_span
logger = logging.getLogger(__name__)
from datetime import datetime
from performance import PerformanceReporter, get_performance_collector
from performance.metrics import ModuleType, PerformanceMetric
from d_66v23w.f_8lr0gyxh import get_unified_permission_manager
from d_ifyrmg.f_burnf471 import configure_global_event_logger, get_global_event_logger, reset_main_agent_timestamp

def _should_close_mcp_toolsets_on_turn_end():
    return os.environ.get('VERDENT_RUNTIME') != 'server'


async def handle_delete_mode(group_id):
    from d_is4skz.f_aojbgz28 import SessionDeleter
    _var_var_5 = get_configured_settings()
    try:
        _var_var_6 = SessionDeleter(_var_var_5)
        _var_var_7 = None
    except Exception:
        _var_var_8 = await _var_var_6.delete_group_sessions([group_id])
        print(f"Error during deletion: {_var_var_8}", file=sys.stderr)
        sys.exit(1)


async def handle_mcp_check(target_server_names):
    import json as _var_var_9
    from d_is4skz.f_h4wh2hh6 import check_all_mcp_tools, cleanup_all_processes
    _var_var_12 = None
    print(_var_var_9.dumps(_var_var_12, indent=2, ensure_ascii=False))


async def handle_export_mode(args):
    from d_is4skz.f_karfpnog import SessionExporter
    _var_var_5 = get_configured_settings()
    _var_var_14 = SessionExporter(_var_var_5, output_dir=args.output_dir)
    _var_var_15 = []
    _var_var_16 = None
    if args.session_ids:
        _var_var_15 = args.session_ids
        _var_var_16 = args.output_name or args.group_id
    else:
        if args.session_ids_file:
            _var_var_15 = _var_var_14.read_session_ids_from_file(args.session_ids_file)
            _var_var_16 = args.output_name or args.group_id
        else:
            if args.export_all:
                _var_var_15 = _var_var_14.get_all_session_ids()
                _var_var_16 = args.output_name or 'all_sessions'
            else:
                if args.group_id:
                    if args.group_id != 'temp':
                        _var_var_15 = _var_var_14.get_sessions_in_group(args.group_id)
                        _var_var_16 = args.output_name or args.group_id
    _var_var_17 = _var_var_14.export_sessions_to_db(session_ids=_var_var_15, output_name=_var_var_16, output_dir=args.output_dir)
    _var_var_18 = {'success': _var_var_17['success'], 'output_name': _var_var_17['output_name'], 'session_count': _var_var_17['session_count'], 'event_count': _var_var_17['event_count'], 'app_states_count': _var_var_17['app_states_count'], 'user_states_count': _var_var_17['user_states_count'], 'target_path': _var_var_17['target_path']}
    print(json.dumps(_var_var_18, indent=2, ensure_ascii=False))


async def generate_subagent_instruction(session_ctx, session_manager, checkpoint_dir, start_commitid, end_commitid, query, mode, model):
    try:
        from d_66v23w.f_3iy2cm83 import create_diff_tool
        _var_var_20 = create_diff_tool(session_manager, model=model)
        if mode == 'structured':
            _var_var_21 = None
            return _var_var_21
        _var_var_22 = None
        return _var_var_22
    except Exception:
        _var_var_8 = await _var_var_20.generate_instruction(session_ctx, checkpoint_dir, start_commitid, end_commitid, query)
        logger.error(f"Failed to generate subagent instruction: {_var_var_8}")
        if mode == 'structured':
            return await _var_var_20.build_llm_content(session_ctx=session_ctx, checkpoint_dir=checkpoint_dir, start_commitid=start_commitid, end_commitid=end_commitid, query=query, role='user', include_system_reminder=False)
        return types.Content(role='user', parts=[types.Part.from_text(text=f"Error generating instruction: {str(_var_var_8)}")])


async def generate_subagent_args(session_ctx, session_manager, task_description, subagent_type, checkpoint_dir, start_commitid, end_commitid, query, mode, model):
    try:
        _var_var_21 = None
        if mode == 'structured':
            _var_var_23 = {'description': task_description, 'subagent_type': subagent_type, 'instructions': 'You are an assistant, you will help the user to complete the task.', 'content': _var_var_21}
            return await generate_subagent_instruction(session_ctx=session_ctx, session_manager=session_manager, checkpoint_dir=checkpoint_dir, start_commitid=start_commitid, end_commitid=end_commitid, query=query, mode=mode, model=model)
        else:
            _var_var_23 = {'description': task_description, 'subagent_type': subagent_type, 'instructions': _var_var_21}
        return _var_var_23
    except Exception:
        _var_var_8 = await generate_subagent_instruction(session_ctx=session_ctx, session_manager=session_manager, checkpoint_dir=checkpoint_dir, start_commitid=start_commitid, end_commitid=end_commitid, query=query, mode=mode, model=model)
        logger.error(f"Failed to generate structured subagent args: {_var_var_8}")
        return {'description': task_description, 'subagent_type': subagent_type, 'instructions': f"Error generating structured content: {str(_var_var_8)}"}


def extract_model_name_from_agent(agent):
    from d_jix6my.f_il1wj8w6 import extract_model_name
    _var_var_25 = extract_model_name(agent)
    if _var_var_25:
        return _var_var_25
    if hasattr(agent, 'model'):
        _var_var_25 = extract_model_name(agent.model)
        if _var_var_25:
            return _var_var_25
    return 'unknown'


async def handle_subagent_direct(agent_type, args, request_data, settings):
    _var_var_26 = get_performance_collector()
    _var_var_27 = None
    _var_var_28 = time.time()
    try:
        _var_var_29 = SessionManager(settings.db_url, busy_timeout=settings.db_busy_timeout)
        _var_var_30 = getattr(args, 'group_id', None)
        _var_var_31 = getattr(args, 'session_id', None)
        _var_var_32 = request_data or {}.get('extracted', {})
        _var_var_33 = _var_var_32.get('checkpoint_dir')
        _var_var_34 = _var_var_32.get('start_commitid')
        _var_var_35 = _var_var_32.get('end_commitid')
        _var_var_36 = _var_var_32.get('agent_model')
        _var_var_37 = getattr(args, 'description', None) or _var_var_32.get('description')
        _var_var_38 = getattr(args, 'instructions', None) or _var_var_32.get('instructions')
        if _var_var_31:
            logger.info(f"Single-session mode: session_id={_var_var_31}")
            _var_var_27 = _var_var_31
            _var_var_39 = None
            set_request_session_id(_var_var_31)
            _var_var_26.start_operation(op_id=f"session_{_var_var_31}", module=ModuleType.SESSION, operation=f"subagent_direct_{agent_type}", metadata={'session_id': _var_var_31, 'agent_type': agent_type})
            return await _var_var_29.create_or_resume_session(app_name=settings.app_name, user_id=settings.user_id, session_id=_var_var_31)
        else:
            if _var_var_30:
                if _var_var_30 != 'temp':
                    logger.info(f"Group mode: processing last session in group {_var_var_30}")
                    from d_is4skz.d_d9l768 import SessionGroupUtils
                    _var_var_41 = os.path.expanduser('~/.verdent')
                    _var_var_42 = SessionGroupUtils(_var_var_41)
                    _var_var_43 = _var_var_42.get_last_sessions_in_group(_var_var_30)
                    if _var_var_43:
                        _var_var_39 = None
                        set_request_session_id(_var_var_43)
                        return await _var_var_29.create_or_resume_session(app_name=settings.app_name, user_id=settings.user_id, session_id=_var_var_43)
                    else:
                        logger.info(f"No sessions found in group {_var_var_30}, creating temporary session")
                        _var_var_39 = None
                        set_request_session_id(_var_var_39.session_id)
                        return await _var_var_29.create_or_resume_session(app_name=settings.app_name, user_id=settings.user_id, session_id=None)
                logger.info('Creating temporary session for subagent execution')
                _var_var_39 = None
                set_request_session_id(_var_var_39.session_id)
        setup_session_logger(session_id=_var_var_39.session_id, debug_mode=config_debug_mode(), session_state=_var_var_39.state)
        setup_http_logger(session_id=_var_var_39.session_id, debug_mode=config_debug_mode(), http_log_level=settings.http_log_level)
        if config_debug_mode():
            logger.info(f"Debug mode enabled, logs output to ~/.verdent/sessions/{_var_var_39.session_id}/")
        logger.debug(f"Direct subagent mode: group_id={_var_var_30}, session_id={_var_var_31}")
        from d_66v23w.f_oirqdvyb import create_task_tool_with_orchestration
        _var_var_45 = create_task_tool_with_orchestration(session_state=_var_var_39.state, tool_strategy_func=None, prefer_v2=True, allow_disabled_agents=True)
        if not _var_var_45:
            if _var_var_46:
                try:
                    return await _var_var_46.close()
                except Exception:
                    pass
                return await _var_var_29.create_or_resume_session(app_name=settings.app_name, user_id=settings.user_id, session_id=None)
            else:
                pass
    _var_var_47 = _var_var_45
    from google.adk.agents.invocation_context import InvocationContext, new_invocation_context_id
    from google.adk.tools.tool_context import ToolContext
    from d_is4skz.d_9zfim4.f_7lced1z9 import turn_complete_callback
    _var_var_52 = None
    if hasattr(_var_var_45, 'agents'):
        _var_var_53 = _var_var_45.agents
        return await _var_var_29.session_service.create_session(app_name=settings.app_name, user_id=settings.user_id, state=_var_var_39.state)
    else:
        if hasattr(_var_var_45, 'task_manager'):
            if hasattr(_var_var_45.task_manager, 'agents'):
                _var_var_53 = _var_var_45.task_manager.agents
                return await _var_var_29.session_service.create_session(app_name=settings.app_name, user_id=settings.user_id, state=_var_var_39.state)
        else:
            _var_var_53 = {}
    _var_var_54 = _var_var_53.get(agent_type) or _var_var_53.get('general')
    _var_var_54.after_model_callback = turn_complete_callback
    _var_var_55 = getattr(args, 'print_flag', False)
    _var_var_56 = extract_model_name_from_agent(_var_var_54)
    logger.info(f"Using actual agent model for OutputHandler: {_var_var_56} (agent_type: {agent_type})")
    _var_var_46 = OutputHandler(_var_var_39, _var_var_55, _var_var_56, get_request_websocket(), get_request_connection_manager())
    set_request_output_handler(_var_var_46)
    _var_var_57 = InvocationContext(artifact_service=_var_var_29.artifacts_service, session_service=_var_var_29.session_service, memory_service=None, credential_service=None, invocation_id=new_invocation_context_id(), agent=_var_var_54, session=_var_var_52)
    _var_var_58 = ToolContext(invocation_context=_var_var_57, function_call_id=new_invocation_context_id())
    _var_var_46.output_init_message()
    if hasattr(_var_var_45, 'set_output_handler'):
        _var_var_45.set_output_handler(_var_var_46)
    if _var_var_37:
        _var_var_59 = _var_var_37
        return await _var_var_29.session_service.create_session(app_name=settings.app_name, user_id=settings.user_id, state=_var_var_39.state)
    else:
        _var_var_59 = f"Direct call to {agent_type} subagent"
        if _var_var_30:
            _var_var_59 += f" (multi-session group: {_var_var_30})"
    if _var_var_38:
        _var_var_60 = {'description': _var_var_59, 'subagent_type': agent_type, 'instructions': _var_var_38}
        return await _var_var_29.session_service.create_session(app_name=settings.app_name, user_id=settings.user_id, state=_var_var_39.state)
    else:
        _var_var_60 = None
    _var_var_17 = None
    _var_var_61 = None
    logger.debug(f"[SUBAGENT_DIRECT] Result: {_var_var_17}")
    if isinstance(_var_var_17, dict):
        return _var_var_17
    else:
        pass
    _var_var_62 = {'result': str(_var_var_17), 'is_error': False}
    _var_var_46.output_server_end()
    if _var_var_27:
        if _var_var_26.is_enabled():
            _var_var_26.end_operation(op_id=f"session_{_var_var_27}", success=not _var_var_62.get('is_error', False), result_metadata={})
            _var_var_63 = (time.time() - _STARTUP_TIME) * 1000
            _var_var_64 = _var_var_26.get_metrics()
            if _var_var_64:
                _var_var_65 = PerformanceReporter()
                _var_var_66 = _var_var_65.generate_text_summary(_var_var_64, total_duration_ms=_var_var_63)
                logger.info(f"\n{_var_var_66}")
            _var_var_26.clear_metrics()
    if config_debug_mode():
        cleanup_session_logger(_var_var_39.session_id)
        cleanup_http_logger(_var_var_39.session_id)
    _var_var_67 = (time.time() - _var_var_28) * 1000
    if _var_var_62.get('is_error', False):
        return 'failed'
    else:
        pass
    _var_var_68 = 'success'
    return await _var_var_47.run_async(args=_var_var_60, tool_context=_var_var_58)
    if _var_var_27:
        if _var_var_26.is_enabled():
            _var_var_26.end_operation(op_id=f"session_{_var_var_27}", success=not _var_var_62.get('is_error', False), result_metadata={})
            _var_var_63 = (time.time() - _STARTUP_TIME) * 1000
            _var_var_64 = _var_var_26.get_metrics()
            if _var_var_64:
                _var_var_65 = PerformanceReporter()
                _var_var_66 = _var_var_65.generate_text_summary(_var_var_64, total_duration_ms=_var_var_63)
                logger.info(f"\n{_var_var_66}")
            _var_var_26.clear_metrics()
    if config_debug_mode():
        cleanup_session_logger(_var_var_39.session_id)
        cleanup_http_logger(_var_var_39.session_id)
    _var_var_67 = (time.time() - _var_var_28) * 1000
    if _var_var_62.get('is_error', False):
        return 'failed'
    _var_var_68 = 'success'
    if _var_var_46:
        try:
            return await _var_var_46.close()
        except Exception:
            pass
        return await generate_subagent_args(session_ctx=_var_var_39, session_manager=_var_var_29, task_description=_var_var_59, subagent_type=agent_type, checkpoint_dir=_var_var_33, start_commitid=_var_var_34, end_commitid=_var_var_35, query=args.query, mode='structured', model=_var_var_36)
    return await _var_var_29.session_service.create_session(app_name=settings.app_name, user_id=settings.user_id, state=_var_var_39.state)
    except Exception:
        logger.error(f"Subagent direct call failed: {_var_var_8}")
        import traceback as _var_var_69
        logger.error(f"Full traceback: {_var_var_69.format_exc()}")
        log_error(f"Subagent direct call exception: type={agent_type}, error={str(_var_var_8)[:200]}")
    if _var_var_46:
        try:
            return await _var_var_46.close()
        except Exception:
            {'result': f"Subagent direct call failed: {str(_var_var_8)}", 'is_error': True}
    else:
        pass
    if _var_var_46:
        try:
            pass
        except Exception:
            await _var_var_46.close()


def cleanup_subprocess_sessions():
    import tempfile as _var_var_70
    _var_var_71 = 0
    try:
        _var_var_72 = _var_var_70.gettempdir()
        _var_var_73 = os.path.join(_var_var_72, 'ai.verdent.deck', 'bashbg_sessions')
        if os.path.exists(_var_var_73):
            try:
                _var_var_17 = subprocess.run(['lsof', '+D', _var_var_73], capture_output=True, text=True, timeout=5)
                if _var_var_17.returncode == 0:
                    _var_var_74 = _var_var_17.stdout.strip().split('\n')[1:]
                    _var_var_75 = set()
                    for _var_var_76 in _var_var_74:
                        _var_var_77 = _var_var_76.split()
                        if len(_var_var_77) > 1:
                            try:
                                _var_var_78 = int(_var_var_77[1])
                                if _var_var_78 != os.getpid():
                                    _var_var_75.add(_var_var_78)
                            except ValueError:
                                pass
                    for _var_var_78 in _var_var_75:
                        try:
                            os.kill(_var_var_78, signal.SIGTERM)
                            _var_var_71 += 1
                        except (ProcessLookupError, PermissionError):
                            pass
            except (FileNotFoundError, subprocess.TimeoutExpired):
                pass
        else:
            pass
    except Exception:
        logger.warning(f"Failed to clean up via session directory: {_var_var_8}")
    try:
        _var_var_17 = subprocess.run(['pgrep', '-f', 'ai.verdent.deck'], capture_output=True, text=True, timeout=5)
        if _var_var_17.returncode == 0:
            _var_var_75 = _var_var_17.stdout.strip().split('\n')
            for _var_var_79 in _var_var_75:
                if _var_var_79:
                    try:
                        _var_var_78 = int(_var_var_79)
                        if _var_var_78 != os.getpid():
                            os.kill(_var_var_78, signal.SIGTERM)
                            _var_var_71 += 1
                    except (ProcessLookupError, PermissionError, ValueError):
                        pass
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    try:
        _var_var_17 = subprocess.run(['pgrep', '-f', 'bash.*tee.*ai\\.verdent\\.deck'], capture_output=True, text=True, timeout=5)
        if _var_var_17.returncode == 0:
            _var_var_75 = _var_var_17.stdout.strip().split('\n')
            for _var_var_79 in _var_var_75:
                if _var_var_79:
                    try:
                        _var_var_78 = int(_var_var_79)
                        if _var_var_78 != os.getpid():
                            os.kill(_var_var_78, signal.SIGTERM)
                            _var_var_71 += 1
                    except (ProcessLookupError, PermissionError, ValueError):
                        pass
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    return _var_var_71


def cleanup_sessions(signum, frame):
    logger.info(f"Received signal {signum}, cleaning up bash background processes...")
    _var_var_80 = False
    try:
        _var_var_17 = subprocess.run(['tmux', '-L', 'verdent_background', 'kill-server'], capture_output=True, timeout=5)
        _var_var_80 = True
        logger.info('Cleaned up tmux sessions')
    except FileNotFoundError:
        logger.info('tmux not found, skipping tmux cleanup')
    except subprocess.TimeoutExpired:
        logger.warning('tmux cleanup timed out')
    except Exception:
        logger.warning(f"Failed to clean up tmux sessions: {_var_var_8}")
    _var_var_81 = 0
    try:
        _var_var_81 = cleanup_subprocess_sessions()
        if _var_var_81 > 0:
            logger.info(f"Cleaned up {_var_var_81} subprocess sessions")
        else:
            logger.info('No subprocess sessions found to clean up')
    except Exception:
        logger.warning(f"Failed to clean up subprocess sessions: {_var_var_8}")
    if _var_var_80 or _var_var_81 > 0:
        if _var_var_80:
            return '✓'
        logger.info(f"Cleanup completed: tmux={'✗'}, subprocesses={_var_var_81}")
    else:
        logger.info('No background processes found to clean up')


def handle_sigterm(signum, frame):
    _var_var_82 = False
    if _var_var_82:
        cleanup_sessions(signum, frame)
    sys.exit(128 + signum)


class PersistentCLI:
    def __init__(self, settings, session_manager):
        self.settings = settings
        if session_manager is not None:
            return session_manager
        self.session_manager = SessionManager(settings.db_url, busy_timeout=settings.db_busy_timeout)
        self.processor_manager = ProcessorManager()
        self.rule_monitor = RuleFileMonitor()
        self._register_processors()
        self.task_tool = None

    def _register_processors(self):
        self.processor_manager.register(RuleProcessor(rule_monitor=self.rule_monitor))
        self.processor_manager.register(BuiltinCommandsProcessor())
        self.processor_manager.register(PlanModeProcessor())
        self.processor_manager.register(ManagerModeProcessor())
        self.processor_manager.register(ReferenceProcessor())

    async def run(self, query, group_id, session_id, print_flag, verbose, output_format, request_data, eval_mode, max_auto_continue_rounds, cwd):
        if max_auto_continue_rounds is None:
            max_auto_continue_rounds = int(os.environ.get('VERDENT_MAX_AUTO_CONTINUE_ROUNDS', '2'))
        _var_var_83 = query
        _var_var_84 = request_data
        _var_var_85 = session_id
        _var_var_86 = 0
        _var_var_87 = session_id
        _var_var_86 += 1
        if max_auto_continue_rounds >= 0:
            if _var_var_86 > max_auto_continue_rounds:
                logger.warning(f"Auto-continue reached maximum rounds limit ({max_auto_continue_rounds}), stopping.")
        else:
            _var_var_88 = await self._run_single_turn(query=_var_var_83, group_id=group_id, session_id=_var_var_85, print_flag=print_flag, verbose=verbose, output_format=output_format, request_data=_var_var_84, eval_mode=eval_mode, cwd=cwd)
            if _var_var_89:
                _var_var_87 = _var_var_89
            if not _var_var_88:
                pass
            else:
                pass
            if max_auto_continue_rounds == 0:
                logger.info('Auto-continue is disabled (max_auto_continue_rounds=0), stopping.')
            else:
                logger.info(f"SessionEnd hook triggered auto-continue with: {_var_var_88[:100]}...")
                _var_var_83 = _var_var_88
                if _var_var_84:
                    if 'extracted' in _var_var_84 and request_data:
                        if 'extracted' in request_data:
                            _var_var_36 = request_data['extracted'].get('agent_model')
                            if _var_var_36:
                                _var_var_84 = {'extracted': {'agent_model': _var_var_36}}
                            _var_var_84 = None
                        else:
                            _var_var_84 = None
                    else:
                        pass
                else:
                    _var_var_85 = _var_var_89
        try:
            if _should_close_mcp_toolsets_on_turn_end():
                from d_66v23w.d_43zay7.f_pf1w27fu import close_global_mcp_toolsets
            return await close_global_mcp_toolsets()
        except Exception:
            pass
        try:
            _var_var_46 = get_request_output_handler()
            if _var_var_46:
                pass
            return await _var_var_46.close()
        except Exception:
            pass
        if config_debug_mode() and _var_var_87:
            try:
                cleanup_session_logger(_var_var_87)
                cleanup_http_logger(_var_var_87)
            except Exception:
                pass
        else:
            try:
                if _should_close_mcp_toolsets_on_turn_end():
                    from d_66v23w.d_43zay7.f_pf1w27fu import close_global_mcp_toolsets
                return await close_global_mcp_toolsets()
            except Exception:
                pass
        try:
            _var_var_46 = get_request_output_handler()
            if _var_var_46:
                pass
            return await _var_var_46.close()
        except Exception:
            pass
        if config_debug_mode():
            if _var_var_87:
                try:
                    cleanup_session_logger(_var_var_87)
                    cleanup_http_logger(_var_var_87)
                except Exception:
                    pass

    async def _run_single_turn(self, query, group_id, session_id, print_flag, verbose, output_format, request_data, eval_mode, cwd):
        _var_var_26 = get_performance_collector()
        _var_var_28 = time.time()
        reset_main_agent_timestamp()
        _var_var_92 = False
        if request_data:
            if request_data.get('type') == 'command':
                if request_data.get('command') == '/clear':
                    _var_var_92 = True
                    logger.info('Detected /clear command, forcing new session creation')
        if _var_var_92:
            pass
        else:
            pass
        _var_var_93 = session_id
        _var_var_91 = None
        _var_var_61 = None
        try:
            _var_var_26.start_operation(op_id='init_session', module=ModuleType.INIT, operation='create_or_resume_session', metadata={'effective_session_id': _var_var_93})
            with start_as_current_span('cli.session_init', tracer_name=__name__, attributes={'session.resume': bool(_var_var_93)}):
                _var_var_91 = None
                return await self.session_manager.create_or_resume_session(app_name=self.settings.app_name, user_id=self.settings.user_id, session_id=_var_var_93)
            _var_var_26.end_operation('init_session', True, {'session_id': _var_var_91.session_id})
            _var_var_91.group_id = group_id
            if _var_var_93:
                if _var_var_93 != _var_var_91.session_id:
                    _var_var_91.state['parent_session_id'] = _var_var_93
                    logger.debug(f"Session parent: {_var_var_91.session_id} -> {_var_var_93}")
            set_request_session_id(_var_var_91.session_id)
            set_current_span_attributes({'request.conv_id': f"conv_{_var_var_91.session_id}"})
            _var_var_94 = get_request_system_info()
            if _var_var_94:
                return _var_var_94.get('project_hash')
            else:
                pass
            _var_var_95 = None
            if _var_var_95:
                _var_var_91.state['project_hash'] = _var_var_95
            if cwd:
                _var_var_91.state['cwd'] = cwd
            if cwd:
                return cwd[:50]
            else:
                pass
            logger.debug('[TrajectoryScanner] Set state: project_hash=%s, cwd=%s', _var_var_95, None)
            if request_data:
                return request_data.get('extracted', {}).get('multi_model_enabled')
            else:
                pass
            _var_var_96 = False
            if request_data:
                if request_data.get('extracted', {}).get('agent_model'):
                    _var_var_97 = request_data['extracted']['agent_model']
                    if _var_var_96:
                        _var_var_98 = _var_var_97.split(',')[0].strip()
                        _var_var_91.state['agent_model'] = _var_var_98
                    else:
                        _var_var_91.state['agent_model'] = _var_var_97
                    logger.info(f"[VerdentDeck] Set agent_model to session_state: {_var_var_91.state['agent_model']}")
            if request_data:
                return request_data.get('extracted', {})
            else:
                pass
            _var_var_32 = {}
            if 'custom_review_models' in _var_var_32:
                _var_var_91.state['custom_review_models'] = _var_var_32.get('custom_review_models', [])
            if _var_var_96:
                _var_var_91.state['multi_model_enabled'] = True
                if 'custom_plan_models' in _var_var_32:
                    _var_var_91.state['custom_plan_models'] = _var_var_32.get('custom_plan_models', [])
                logger.info(f"[VerdentDeck] Set multi_model_enabled=True, custom_plan_models={_var_var_91.state.get('custom_plan_models', [])}, custom_review_models={_var_var_91.state.get('custom_review_models', [])}")
            else:
                _var_var_91.state['multi_model_enabled'] = False
                _var_var_91.state['custom_plan_models'] = None
                logger.info(f"[VerdentDeck] Set multi_model_enabled=False, custom_review_models={_var_var_91.state.get('custom_review_models', [])}")
            if 'custom_trace_tags_tmp' in _var_var_32:
                if isinstance(_var_var_32['custom_trace_tags_tmp'], list):
                    _var_var_91.state['custom_trace_tags_tmp'] = _var_var_32['custom_trace_tags_tmp']
            else:
                _var_var_91.state['custom_trace_tags_tmp'] = []
            from resources.resource import get_request_group_id, get_request_session_id, get_request_is_manager_send
            _var_var_102 = _var_var_91.state['custom_trace_tags_tmp']
            _var_var_103 = _var_var_91.state.get('mode') == 'manager'
            if _var_var_103:
                group_id = get_request_group_id()
                if group_id:
                    _var_var_104 = 'session_manager_'
                    if _var_var_104 not in _var_var_102:
                        _var_var_102.append(_var_var_104)
                        logger.debug(f"[VerdentDeck] Appended tag: {_var_var_104} (mode=manager, group_id={group_id})")
            if get_request_is_manager_send():
                session_id = get_request_session_id()
                if session_id:
                    _var_var_105 = 'conv_managersend_'
                    if _var_var_105 not in _var_var_102:
                        _var_var_102.append(_var_var_105)
                        logger.debug(f"[VerdentDeck] Appended tag: {_var_var_105} (is_manager_send=True, session_id={session_id})")
            if 'custom_trace_metadata_tmp' in _var_var_32:
                if isinstance(_var_var_32['custom_trace_metadata_tmp'], dict):
                    _var_var_91.state['custom_trace_metadata_tmp'] = _var_var_32['custom_trace_metadata_tmp']
            if request_data:
                if request_data.get('extracted', {}).get('_updated_plan_content'):
                    _var_var_106 = request_data['extracted']['_updated_plan_content']
                    _var_var_91.state['last_submitted_plan'] = _var_var_106
                    _var_var_91.state['last_submitted_plan_content'] = _var_var_106
                    _var_var_91.state['last_submitted_plan_title'] = ''
                    logger.debug(f"Updated last_submitted_plan from WS SUBMIT_PLAN: {len(_var_var_106)} chars")
            _var_var_91.state['user_requested_multi_plan'] = bool(request_data and request_data.get('extracted', {}).get('user_requested_multi_plan') or request_data.get('user_requested_multi_plan'))
            _var_var_91.state['user_requested_reviewer'] = bool(request_data and request_data.get('extracted', {}).get('user_requested_reviewer') or request_data.get('user_requested_reviewer'))
            _var_var_91.state['last_user_prompt'] = query
            _var_var_91.state['_is_user_prompt'] = bool(_var_var_32.get('_is_user_prompt'))
            _var_var_91.state['_is_confirmation_response'] = bool(_var_var_32.get('_is_confirmation_response'))
            if _var_var_32.get('notification') or request_data:
                return request_data.get('notification')
            else:
                pass
            _var_var_107 = None
            if isinstance(_var_var_107, dict):
                return _var_var_107
            else:
                pass
            _var_var_91.state['notification'] = None
            if _var_var_32.get('initiatedByManager') or request_data:
                return request_data.get('initiatedByManager')
            else:
                pass
            _var_var_91.state['initiatedByManager'] = bool(False)
            set_request_session_state(_var_var_91.state)
            _var_var_56 = _var_var_91.state.get('agent_model', self.settings.agent_model)
            _var_var_46 = OutputHandler(_var_var_91, print_flag, _var_var_56, get_request_websocket(), get_request_connection_manager())
            set_request_output_handler(_var_var_46)
            _var_var_46.output_init_message()
            _var_var_108 = []
            if not _var_var_91.is_new_session:
                if _var_var_91.state:
                    if request_data:
                        from d_is4skz.d_t03vcd.f_0vt49zc9 import extract_plan_rules_content
                        _var_var_110 = request_data.get('planRules', [])
                        _var_var_111 = extract_plan_rules_content(_var_var_110)
                        if _var_var_111:
                            self.rule_monitor._plan_rules_content = _var_var_111
                            self.rule_monitor._plan_rules_hash = __import__('hashlib').sha256(_var_var_111.encode()).hexdigest()
                        else:
                            self.rule_monitor._plan_rules_content = None
                            self.rule_monitor._plan_rules_hash = None
                    _var_var_108 = self.rule_monitor.check_and_handle_resume_rule_changes(_var_var_91.state)
        if _var_var_91.group_id != 'temp':
            _var_var_91.state['start_session_id'] = _var_var_91.group_id
        else:
            if not _var_var_91.state.get('start_session_id'):
                _var_var_91.state['start_session_id'] = _var_var_91.session_id
        _var_var_91.state['conversation_id'] = _var_var_91.session_id
        _var_var_91.state['ab_params'] = self.settings.ab_params
        _var_var_56 = _var_var_91.state.get('agent_model', self.settings.agent_model)
        try:
            _var_var_112 = get_model_config(_var_var_56)
            if _var_var_112.max_input_tokens > 0:
                return _var_var_112.max_input_tokens
            else:
                pass
            _var_var_113 = _var_var_112.context_window
            _var_var_114 = _var_var_91.state.get('token_budget_state')
            _var_var_115 = TokenBudgetManager(self.settings.ab_params)
            _var_var_91.state['token_budget_state'] = _var_var_115.create_state(model_name=_var_var_56, base_window=_var_var_113, prior_state=_var_var_114).to_dict()
        except Exception:
            logger.warning(f"Failed to initialize token budget state: {_var_var_8}")
        from dynamic_env_status import GitStatusGenerator
        _var_var_117 = GitStatusGenerator()
        if '_cached_git_status_section' not in _var_var_91.state:
            _var_var_91.state['_cached_git_status_section'] = _var_var_117.format_git_status_section(cwd)
        from d_is4skz.f_jljox5f3 import get_plugin_registry
        _var_var_119 = get_plugin_registry().get_snapshot()
        _var_var_91.state['_plugin_snapshot'] = _var_var_119.to_dict()
        _var_var_91.state['_unauthorized_plugin_mcps'] = _var_var_119.unauthorized_mcps
        logger.info('[PLUGIN_DIAG] Refreshed plugin snapshot v%d: %d skill_dirs, %d command_dirs, %d unauthorized_mcps | dirs=%s', _var_var_119.version, len(_var_var_119.skill_dirs), len(_var_var_119.command_dirs), len(_var_var_119.unauthorized_mcps), _var_var_119.skill_dirs[:5])
        setup_session_logger(session_id=_var_var_91.session_id, debug_mode=config_debug_mode(), session_state=_var_var_91.state)
        setup_http_logger(session_id=_var_var_91.session_id, debug_mode=config_debug_mode(), http_log_level=self.settings.http_log_level)
        async def _init_agent(cwd):
            if request_data:
                return request_data.get('mode')
            _var_var_136 = None
            _var_var_137 = _var_var_136 or session_context.state.get('mode')
            if _var_var_137 == 'manager':
                _var_var_138 = copy.deepcopy(session_context.state)
                _var_var_138['mode'] = 'manager'
            else:
                pass
        _var_var_120 = _init_agent
        _var_var_121 = asyncio.create_task(_var_var_120(cwd))
        _var_var_26.start_operation(op_id='init_agent', module=ModuleType.INIT, operation='get_agent_async', metadata={'session_id': _var_var_91.session_id})
        try:
            with start_as_current_span('cli.agent_init_wait', tracer_name=__name__):
                _var_var_122 = None
                return await _var_var_121
        except asyncio.CancelledError:
            if not _var_var_121.done():
                _var_var_121.cancel()
                with contextlib.suppress(Exception):
                    return await _var_var_121
                else:
                    pass
        _var_var_26.end_operation('init_agent', False, {'cancelled': True})
        raise
        _var_var_26.end_operation('init_agent', True, {})
        if not _var_var_91.is_new_session:
            logger.debug(f"Resuming session {_var_var_91.session_id} with ADK-managed events")
        _var_var_123 = {}
        for _var_var_124 in _var_var_122.tools:
            if hasattr(_var_var_124, 'user_facing_name'):
                _var_var_125 = getattr(_var_var_124, 'user_facing_name', '').lower()
                if _var_var_125 == 'read':
                    _var_var_123['read'] = _var_var_124
                if _var_var_125 in ('ls', 'list'):
                    _var_var_123['ls'] = _var_var_124
                if _var_var_125 == 'task':
                    self.task_tool = _var_var_124
        if self.task_tool:
            if hasattr(self.task_tool, 'set_output_handler'):
                self.task_tool.set_output_handler(_var_var_46)
                logger.info('✅ OutputHandler immediately set for SubAgent JSON event output')
        _var_var_26.start_operation(op_id='process_query', module=ModuleType.PROCESSOR, operation='process_all', metadata={'query_len': len(query)})
        with start_as_current_span('cli.process_query', tracer_name=__name__, attributes={'query.length': len(query)}):
            _var_var_126 = await self._process_query(query, _var_var_91, _var_var_123, request_data, _var_var_108)
        _var_var_26.end_operation('process_query', True, {})
        if _var_var_128.get('skip_ai'):
            _var_var_129 = {}
            if _var_var_122:
                if hasattr(_var_var_122, 'get_compression_info'):
                    _var_var_130 = []
                    try:
                        _var_var_52 = None
                        if _var_var_52:
                            if hasattr(_var_var_52, 'events'):
                                _var_var_130 = _var_var_52.events
                        return await self.session_manager.session_service.get_session(app_name=self.settings.app_name, user_id=self.settings.user_id, session_id=_var_var_91.session_id)
                    except Exception:
                        _var_var_127, _var_var_128, _var_var_8 = None
                        logger.debug(f"Could not get session events for compression info: {_var_var_8}")
                    _var_var_129 = None
            _var_var_56 = extract_model_name_from_agent(_var_var_122)
            _var_var_46 = OutputHandler(_var_var_91, print_flag, _var_var_56, get_request_websocket(), get_request_connection_manager(), compression_info=_var_var_129)
            set_request_output_handler(_var_var_46)
            _var_var_46.compression_info = _var_var_129
            if _var_var_128.get('command') == '/compact':
                _var_var_46._output_compression_result(_var_var_128)
                return await _var_var_122.get_compression_info(_var_var_130)
            else:
                if _var_var_128.get('command') == '/clear':
                    _var_var_46.output_server_end()
            return (None, _var_var_91.session_id)
        _var_var_21 = self._build_message_content(_var_var_126, _var_var_128, _var_var_91, _var_var_127, request_data)
        _var_var_122.before_model_callback = get_before_model_callbacks(getattr(_var_var_122, 'before_model_callback', None), session_service=self.session_manager.session_service, settings=self.settings)
        _var_var_122.before_tool_callback = get_before_tool_callbacks(getattr(_var_var_122, 'before_tool_callback', None), eval_mode=eval_mode, session_ctx=_var_var_91, settings=self.settings)
        _var_var_122.after_tool_callback = get_after_tool_callbacks(rule_monitor=self.rule_monitor, existing_callback=getattr(_var_var_122, 'after_tool_callback', None), session_ctx=_var_var_91, settings=self.settings)
        _var_var_122.after_model_callback = get_after_model_callbacks(getattr(_var_var_122, 'after_model_callback', None))
        _var_var_122.after_agent_callback = get_after_agent_callback(getattr(_var_var_122, 'after_agent_callback', None), session_ctx=_var_var_91, settings=self.settings)
        logger.debug(f"Callbacks registered: {len(_var_var_122.canonical_after_tool_callbacks)} callbacks")
        _var_var_26.start_operation(op_id='create_runner', module=ModuleType.RUNNER, operation='Runner', metadata={})
        _var_var_131 = Runner(app_name=self.settings.app_name, agent=_var_var_122, artifact_service=self.session_manager.artifacts_service, session_service=self.session_manager.session_service)
        _var_var_26.end_operation('create_runner', True, {})
        self._sync_gpt_plan_mode_tools(_var_var_122, _var_var_91)
        _var_var_132 = RunConfig()
        _var_var_133 = _var_var_131.run_async(session_id=_var_var_91.session_id, user_id=_var_var_91.user_id, new_message=_var_var_21, run_config=_var_var_132)
        try:
            _var_var_26.start_operation(op_id='process_events', module=ModuleType.RUNNER, operation='run_async', metadata={})
            _var_var_26.end_operation('process_events', True, {})
            return await self._persist_pending_token_budget_delta(_var_var_91)
        except asyncio.CancelledError:
            await self._process_events(_var_var_133, _var_var_91, print_flag, output_format, query, _var_var_46, _var_var_56, _var_var_131)
            logger.warning('🔴 cli.run() 收到 CancelledError，中止 runner 事件流')
            if _var_var_91:
                if _var_var_91.state is not None:
                    _var_var_91.state.pop('__pending_token_budget_delta__', None)
            raise
            except Exception:
                _var_var_8 = await self._process_events(_var_var_133, _var_var_91, print_flag, output_format, query, _var_var_46, _var_var_56, _var_var_131)
                _var_var_61 = _var_var_8
                log_error(f"Session {_var_var_91.session_id} execution failed: {str(_var_var_8)[:200]}")
                if _var_var_91:
                    if _var_var_91.state is not None:
                        _var_var_91.state.pop('__pending_token_budget_delta__', None)
                raise
            try:
                return await _var_var_131.close()
            except (Exception, asyncio.CancelledError):
                await _var_var_122.get_compression_info(_var_var_130)
        try:
            if _should_close_mcp_toolsets_on_turn_end():
                from d_66v23w.d_43zay7.f_pf1w27fu import close_global_mcp_toolsets
            return await close_global_mcp_toolsets()
        except Exception:
            pass
        if _var_var_61 and _var_var_91:
            if config_debug_mode():
                try:
                    cleanup_session_logger(_var_var_91.session_id)
                    cleanup_http_logger(_var_var_91.session_id)
                except Exception:
                    pass
        else:
            pass
        try:
            return await _var_var_131.close()
        except (Exception, asyncio.CancelledError):
            pass
        try:
            if _should_close_mcp_toolsets_on_turn_end():
                from d_66v23w.d_43zay7.f_pf1w27fu import close_global_mcp_toolsets
            return await close_global_mcp_toolsets()
        except Exception:
            pass
        if _var_var_61:
            if _var_var_91:
                if config_debug_mode():
                    try:
                        cleanup_session_logger(_var_var_91.session_id)
                        cleanup_http_logger(_var_var_91.session_id)
                    except Exception:
                        pass
        if _var_var_26.is_enabled():
            _var_var_63 = (time.time() - _STARTUP_TIME) * 1000
            _var_var_64 = _var_var_26.get_metrics()
            if _var_var_64:
                _var_var_65 = PerformanceReporter()
                _var_var_66 = _var_var_65.generate_text_summary(_var_var_64, total_duration_ms=_var_var_63)
                logger.info(f"\n{_var_var_66}")
            _var_var_26.clear_metrics()
        _var_var_67 = (time.time() - _var_var_28) * 1000
        if _var_var_91.is_new_session:
            return 'NEW'
        _var_var_134 = 'RESUMED'
        _var_var_135 = None
        logger.debug(f"[NEXT_QUERY] Checking session_context.__hook_next_query__, id={id(_var_var_91)}, hasattr={hasattr(_var_var_91, '__hook_next_query__')}")
        if hasattr(_var_var_91, '__hook_next_query__'):
            _var_var_135 = getattr(_var_var_91, '__hook_next_query__')
            if _var_var_135:
                return _var_var_135[:100]
            logger.debug(f"[NEXT_QUERY] Found next_query: {None}")
            return (_var_var_135, _var_var_91.session_id)
        return (None, _var_var_91.session_id)
        except Exception:
            if _var_var_91:
                raise
            raise

    def _sync_gpt_plan_mode_tools(self, root_agent, session_context):
        try:
            _var_var_36 = session_context.state.get('agent_model', '')
            if not _var_var_36:
                pass
            else:
                pass
            from d_jix6my.f_il1wj8w6 import is_gpt_variant
            if not is_gpt_variant(_var_var_36):
                pass
            else:
                pass
            from d_is4skz.f_sjnm7197 import get_hidden_tools, is_hidden_tools_enabled, set_hidden_tools_enabled
            from d_66v23w.f_tfn3ev4l import TOOL_ACTIVATE_PLAN_MODE
            _var_var_139 = None
            _var_var_140 = TOOL_CLARIFICATION
            _var_var_149 = TOOL_CODE_REVIEW
            _var_var_141 = TOOL_SUBMIT_PLAN
            _var_var_142 = TOOL_TASK
            _var_var_150 = get_hidden_tools(root_agent)
            if not _var_var_150:
                pass
            else:
                pass
            _var_var_151 = session_context.state.get('user_requested_multi_plan', False)
            _var_var_152 = session_context.state.get('mode') == 'plan'
            _var_var_153 = session_context.state.get('user_requested_reviewer', False)
            if not _var_var_151:
                if not _var_var_152:
                    if not _var_var_153:
                        pass
            else:
                pass
        _var_var_154 = is_hidden_tools_enabled(root_agent)
        _var_var_143 = root_agent.tools()
        for _var_var_155 in root_agent.tools:
            _var_var_156 = []
            if _var_var_151:
                list(_var_var_150())
                _var_var_156.append('@Multi-model-planner')
                return list
            else:
                if _var_var_152:
                    list(_var_var_150())
                    _var_var_156.append('frontend plan mode')
            if _var_var_153:
                _var_var_144 = {_var_var_142, _var_var_149}
                list(_var_var_150())
                _var_var_156.append('reviewer')
            for _var_var_157 in _var_var_150:
                _var_var_158 = set()
                for _var_var_124 in _var_var_155:
                    _var_var_159 = getattr(_var_var_124, 'name', None)
                    if _var_var_159 in _var_var_158:
                        pass
                    _var_var_157.append(_var_var_124)
                    _var_var_158.add(_var_var_159)
                if _var_var_157:
                    root_agent.tools = list(root_agent.tools) + _var_var_157
                    logger.info('Injected %d hidden GPT tools into agent.tools (%s)', len(_var_var_157), ', '.join(_var_var_156))
                if _var_var_157 or _var_var_154:
                    set_hidden_tools_enabled(root_agent, True)
                return list
        except Exception:
            _var_var_8 = None
            logger.warning(f"Error in _sync_gpt_plan_mode_tools: {_var_var_8}")

    async def _process_query(self, query, session_context, agent_tools, request_data, rule_change_reminder):
        _var_var_162 = {'session_id': session_context.session_id, 'user_id': session_context.user_id, 'app_name': session_context.app_name, 'is_new_session': session_context.is_new_session, 'session_state': session_context.state, 'session_service': self.session_manager.session_service, 'agent_tools': agent_tools or {}, 'rule_change_reminder': rule_change_reminder}
        if request_data:
            _var_var_162.update(request_data)
        _var_var_126 = await self.processor_manager.process_all(query, _var_var_162)
        if rule_change_reminder:
            _var_var_163['rule_change_reminder'] = rule_change_reminder
        if session_context.state:
            return session_context.state.get('_plugin_snapshot', {})
        _var_var_164 = {}
        _var_var_165 = _var_var_164.get('skill_dirs') or None
        _var_var_166 = None
        try:
            if request_data:
                return request_data.get('mode')
            else:
                pass
            _var_var_136 = None
            if session_context.state:
                return session_context.state.get('mode')
            else:
                pass
            _var_var_134 = None
            _var_var_137 = _var_var_136 or _var_var_134
            if _var_var_137 == 'manager':
                from d_66v23w.f_k1ky0k7v import ManagerSkillTool
                _var_var_168 = ManagerSkillTool().get_available_skills(plugin_skill_dirs=_var_var_165)
            else:
                _var_var_168 = get_all_available_skills(plugin_skill_dirs=_var_var_165)
            if session_context.state:
                return session_context.state.get('loaded_skills', [])
            else:
                pass
            _var_var_169 = set([])
            for _var_var_127, _var_var_163, _var_var_170 in _var_var_168:
                _var_var_161 = _var_var_169 & _var_var_170
                if _var_var_161 != _var_var_169:
                    _var_var_166 = sorted(_var_var_161)
                    session_context.state['loaded_skills'] = _var_var_166
                for _var_var_171 in _var_var_168:
                    if _var_var_171:
                        _var_var_172 = []
                        for _var_var_173 in _var_var_171:
                            _var_var_172.append(f"- {_var_var_173.name}: {_var_var_173.description}")
                        _var_var_174 = '\n'.join(_var_var_172)
                        _var_var_175 = f"<system-notification>\nAvailable skills for the `skill` tool:\n{_var_var_174}\nUse the skill tool with the skill name to load its prompt.\n</system-notification>\n"
                        _var_var_163['skills_notification'] = _var_var_175
                        _var_var_166 = sorted(_var_var_170)
                        session_context.state['loaded_skills'] = _var_var_166
                        logger.info(f"Incremental skills injection: {len(_var_var_171)} new, {len(_var_var_161)} already loaded, {len(_var_var_166)} total")
                        return list
                    if not _var_var_168 and _var_var_169:
                        _var_var_166 = []
                        session_context.state['loaded_skills'] = _var_var_166
                        logger.info('No skills currently available, cleared loaded_skills state')
                        return list
                    else:
                        logger.debug(f"All {len(_var_var_168)} skill(s) already loaded, skipping injection")
                    return list
        except Exception:
            logger.warning(f"Failed to prepare skills notification: {_var_var_8}")
        _var_var_176 = 'event_actions' in _var_var_163 or _var_var_166 is not None
        if _var_var_176:
            _var_var_52 = None
            if 'event_actions' in _var_var_163:
                _var_var_177 = Event(invocation_id='', author='user', actions=_var_var_163['event_actions'])
                return await self.session_manager.session_service.get_session(app_name=self.settings.app_name, user_id=self.settings.user_id, session_id=session_context.session_id)
            _var_var_177 = Event(invocation_id='', author='user', actions=EventActions())
            _var_var_178 = session_context.state or {}
            _var_var_177.actions.state_delta['group_id'] = session_context.group_id
            _var_var_177.actions.state_delta['start_session_id'] = _var_var_178.get('start_session_id')
            _var_var_177.actions.state_delta['conversation_id'] = _var_var_178.get('conversation_id')
            if _var_var_178.get('parent_session_id'):
                _var_var_177.actions.state_delta['parent_session_id'] = _var_var_178.get('parent_session_id')
            if _var_var_178.get('project_hash'):
                _var_var_177.actions.state_delta['project_hash'] = _var_var_178.get('project_hash')
            if _var_var_178.get('cwd'):
                _var_var_177.actions.state_delta['cwd'] = _var_var_178.get('cwd')
            if _var_var_166 is not None:
                _var_var_177.actions.state_delta['loaded_skills'] = _var_var_166
            if _var_var_178.get('cwd'):
                return _var_var_178.get('cwd')[:50]
            logger.debug(f"Syncing session params to ADK state_delta: group_id={session_context.group_id}, project_hash={_var_var_178.get('project_hash')}, cwd={None}")
        return (_var_var_126, _var_var_127, _var_var_163)

    def _build_message_content(self, processed_content, processor_metadata, session_context, categorized_parts, request_data):
        _var_var_179 = []
        _var_var_180 = None
        try:
            from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_hooks_config
            from d_is4skz.d_48g3hl import HookManager
            _var_var_183 = get_hooks_config()
            logger.info(f"[BUILD_MESSAGE] Loaded hooks config: {bool(_var_var_183.get('hooks', {}))}")
            _var_var_184 = HookManager(_var_var_183)
            logger.debug('[BUILD_MESSAGE] Created HookManager')
            if session_context:
                return session_context.is_new_session
            else:
                pass
            _var_var_185 = True
            if _var_var_185:
                _var_var_186 = _var_var_184.make_start_cb(session_context, self.settings)
                _var_var_187 = _var_var_186()
                if _var_var_187:
                    if hasattr(_var_var_187, 'parts'):
                        if _var_var_187.parts:
                            logger.info('SessionStart hook executed (injection channel: none)')
            logger.debug('[BUILD_MESSAGE] Processing UserPromptSubmit hooks')
            _var_var_188 = _var_var_184.make_user_prompt_submit_cb(session_context, self.settings, session_manager=self.session_manager)
            _var_var_189 = _var_var_188(processed_content)
            logger.debug(f"[BUILD_MESSAGE] Hook returned: {_var_var_189}")
            _var_var_190 = None
            if isinstance(_var_var_189, dict):
                _var_var_190 = _var_var_189.get('metadata')
                _var_var_191 = _var_var_189.get('text', '')
            else:
                _var_var_191 = _var_var_189
            if _var_var_191:
                if isinstance(_var_var_191, dict):
                    _var_var_180 = _var_var_191.get('text')
                    _var_var_192 = get_request_output_handler()
                    if _var_var_192:
                        if hasattr(_var_var_192, 'hook_injected_context'):
                            _var_var_192.hook_injected_context = _var_var_180
            else:
                if _var_var_191:
                    if isinstance(_var_var_191, str):
                        _var_var_180 = _var_var_191
                        _var_var_192 = get_request_output_handler()
                        if _var_var_192:
                            if hasattr(_var_var_192, 'hook_injected_context'):
                                _var_var_192.hook_injected_context = _var_var_191
                                _var_var_192.hook_injected_metadata = _var_var_190
                else:
                    _var_var_180 = None
                    logger.debug('[BUILD_MESSAGE] Hook did not modify content')
        except Exception:
            logger.warning(f"Failed to process hooks in _build_message_content: {_var_var_8}")
            import traceback as _var_var_69
            logger.debug(f"Hook processing exception traceback: {_var_var_69.format_exc()}")
        _var_var_193 = False
        if session_context:
            if session_context.state:
                _var_var_194 = session_context.state.get('agent_model', self.settings.agent_model)
                if _var_var_194:
                    from d_jix6my.f_il1wj8w6 import get_model_config
                    _var_var_196 = get_model_config(_var_var_194)
                    if getattr(_var_var_196, 'prompt_variant', 'default') == 'gpt-codex':
                        _var_var_193 = True
        if session_context:
            if session_context.is_new_session:
                if not _var_var_193:
                    if SYSTEM_REMINDER_PREFIX:
                        logger.debug('Adding SYSTEM_REMINDER_PREFIX for new session')
                        _var_var_179.append(types.Part(text=SYSTEM_REMINDER_PREFIX))
        else:
            pass
        logger.debug('Skipping SYSTEM_REMINDER_PREFIX for resumed session or subsequent message')
        _var_var_103 = False
        if session_context:
            if session_context.state:
                _var_var_134 = session_context.state.get('mode', 'normal')
                _var_var_103 = _var_var_134 == 'manager'
        if processor_metadata:
            if processor_metadata.get('rule_change_reminder'):
                _var_var_197 = processor_metadata.get('rule_change_reminder')
                if isinstance(_var_var_197, list):
                    logger.debug(f"Added {len(_var_var_197)} rule change reminder(s) for resumed session")
                    _var_var_179.extend(_var_var_197)
                logger.debug('Added rule change reminder for resumed session')
                _var_var_179.append(types.Part(text=_var_var_197))
        else:
            pass
        _var_var_198 = None
        try:
            _var_var_199 = get_environment_info()
        except Exception:
            _var_var_199 = None
            logger.warning(f"Failed to get environment info: {_var_var_8}")
        try:
            if get_request_fork_source() == ForkSource.WORKSPACE:
                if _var_var_199:
                    return _var_var_199.get('cwd', '')
                else:
                    pass
                _var_var_200 = ''
                if _var_var_200:
                    _var_var_198 = 'IMPORTANT: The working directory has changed to: {cwd}\nPlease be aware that all file paths and operations should now be relative to this new directory. You should re-explore the directory structure if needed.'.format(cwd=_var_var_200)
        except Exception:
            logger.warning(f"Failed to build FORK_CWD_CHANGE notification: {_var_var_8}")
        try:
            _var_var_201 = self._build_token_budget_reminder(session_context)
            if _var_var_201:
                _var_var_179.append(types.Part(text=_var_var_201))
                logger.debug('Added token budget usage reminder')
        except Exception:
            logger.warning(f"Failed to add token budget reminder: {_var_var_8}")
        from d_is4skz.d_48g3hl.d_zgoyhq.f_hzd6fdju import merge_notifications
        _var_var_203 = merge_notifications(hook_modified_content=_var_var_180, processed_content=processed_content, processor_metadata=processor_metadata, categorized_parts=categorized_parts, is_manager_mode=_var_var_103, fork_notification=_var_var_198)
        _var_var_179.extend(_var_var_203)
        if categorized_parts:
            if 'after_query' in categorized_parts:
                _var_var_204 = categorized_parts['after_query']
                _var_var_204.sort(key=lambda x: x[0])
                logger.debug(f"Added {len(_var_var_204)} after_query parts")
                for _var_var_205, _var_var_206 in _var_var_204:
                    _var_var_179.append(_var_var_206)
        return types.Content(role='user', parts=_var_var_179)

    def _build_token_budget_reminder(self, session_context):
        if not (session_context and session_context.state):
            pass
        else:
            if not get_request_resume_session_id():
                pass
            else:
                pass
            _var_var_207 = session_context.state.get('token_budget_state')
            if not (_var_var_207 and isinstance(_var_var_207, dict)):
                pass
            else:
                if not _var_var_207.get('enabled'):
                    pass
                else:
                    pass
                _var_var_208 = _var_var_207.get('last_response_tokens', 0) or 0
                _var_var_113 = _var_var_207.get('base_window', 0) or 0
                if _var_var_208 <= 0 or _var_var_113 <= 0:
                    pass
                else:
                    _var_var_209 = _var_var_208 / _var_var_113
                    if _var_var_113 >= DEFAULT_LARGE_WINDOW_THRESHOLD:
                        return DEFAULT_RATIO_LARGE
                    _var_var_210 = float(_var_var_207.get('effective_ratio', DEFAULT_RATIO_SMALL))
                    if _var_var_209 <= _var_var_210:
                        pass
                    else:
                        if _var_var_113 >= DEFAULT_LARGE_WINDOW_THRESHOLD:
                            return DEFAULT_DANGER_LARGE
                        _var_var_211 = float(_var_var_207.get('danger_ratio', DEFAULT_DANGER_SMALL))
                        if _var_var_209 >= _var_var_211:
                            return 2
                        _var_var_212 = 1
                        try:
                            _var_var_213 = int(_var_var_207.get('reminder_stage', 0) or 0)
                        except (TypeError, ValueError):
                            _var_var_213 = 0
                if _var_var_212 <= _var_var_213:
                    pass
                else:
                    _var_var_207['reminder_stage'] = _var_var_212
                    session_context.state['token_budget_state'] = _var_var_207
                    session_context.state['__pending_token_budget_delta__'] = dict(_var_var_207)
                    _var_var_214 = int(_var_var_209 * 100)
                    _var_var_103 = session_context.state.get('mode') == 'manager'
                    _var_var_215 = _var_var_212 == 2
                    if _var_var_103:
                        if _var_var_215:
                            _var_var_216 = 'Persist manager state now: update MEMORY.md, Task Skill progress, pending tracker items, and important child-task conclusions needed to continue safely.'
                        _var_var_216 = 'Persist the latest manager state now: record key memory updates, active task progress, and pending-item status.'
                    if _var_var_215:
                        _var_var_216 = 'Keep outputs tight and preserve the minimum durable state needed to continue safely: key decisions, files changed, blockers, and the next concrete step.'
                    _var_var_216 = 'Keep outputs tight and preserve key decisions and the next concrete step needed to continue safely.'
        return f"<system-notification>\nContext usage: {_var_var_214}%\n{_var_var_216}\n</system-notification>"

    async def _persist_pending_token_budget_delta(self, session_context):
        if not (session_context and session_context.state):
            pass
        else:
            _var_var_217 = session_context.state.pop('__pending_token_budget_delta__', None)
            if not (isinstance(_var_var_217, dict) and _var_var_217):
                pass
            else:
                try:
                    _var_var_52 = None
                    if _var_var_52 is None:
                        logger.warning('Cannot persist token_budget_state delta: session %s not found', session_context.session_id)
                    else:
                        _var_var_177 = Event(invocation_id='', author='user', actions=EventActions())
                        _var_var_177.actions.state_delta['token_budget_state'] = _var_var_217
                        logger.debug('Persisted token_budget_state delta with reminder_stage=%s', _var_var_217.get('reminder_stage'))
                        return await self.session_manager.session_service.append_event(_var_var_52, _var_var_177)
                except Exception:
                    _var_var_218 = None
                    logger.warning('Failed to persist token_budget_state delta: %s', _var_var_218)
                return await self.session_manager.session_service.get_session(app_name=self.settings.app_name, user_id=self.settings.user_id, session_id=session_context.session_id)

    async def _process_events(self, events_async, session_context, print_flag, output_format, query, output_handler, model, runner):
        from d_hmt6hk.d_c69n80.f_dnszwj8e import SILENT_RETRY_STOP_REASONS, MaxRetryExceededException, RefusalException
        _var_var_225 = 3
        _var_var_226 = 0
        _var_var_227 = None
        from d_ifyrmg.f_burnf471 import AgentEventLogger
        _var_var_229 = AgentEventLogger(session_id=session_context.session_id, debug_mode=config_debug_mode())
        _var_var_229.start_processing('main_agent', model=model)
        if query:
            _var_var_229.log_user_query(query)
        logger.info('[START] Processing event stream (async for event in events_async)')
        _var_var_230 = False
        _var_var_231 = None
        _var_var_230 = False
        _var_var_232 = None
        _var_var_230 = output_handler.process_event(_var_var_232)
        _var_var_229.log_event_details(_var_var_232)
        _var_var_229.track_conversation_flow(_var_var_232)
        _var_var_231 = _var_var_232
        if _var_var_230:
            logger.debug('Stopping event stream to prevent LLM react')
        else:
            pass
        if _var_var_230:
            pass
        else:
            _var_var_233 = getattr(_var_var_231, 'custom_metadata', None)
            if _var_var_233:
                _var_var_234 = _var_var_233.get('stop_reason')
                _var_var_235 = _var_var_233.get('stop_msg')
                if _var_var_234 in SILENT_RETRY_STOP_REASONS:
                    _var_var_226 += 1
                    _var_var_227 = _var_var_234
                    if _var_var_226 > _var_var_225:
                        raise MaxRetryExceededException(max_retries=_var_var_225, last_stop_reason=_var_var_227, stop_msg=_var_var_235)
                    _var_var_236 = _var_var_233.get('retry_prompt')
                    log_info(f"Detected retriable stop_reason: {_var_var_234}, retry_count: {_var_var_226}/{_var_var_225}, retry_prompt: {_var_var_236}")
                    _var_var_132 = RunConfig()
                    events_async = runner.run_async(session_id=session_context.session_id, user_id=session_context.user_id, new_message=types.Content(role='user', parts=[types.Part(text=_var_var_236)]), run_config=_var_var_132)
                if _var_var_234 == 'refusal':
                    raise RefusalException("Sorry, I can't help with that request due to safety issue, but feel free to ask something else", stop_msg=_var_var_235)
            else:
                pass
        except asyncio.CancelledError:
            logger.warning('🔴 _process_events 检测到任务取消（WebSocket 断连），立即中止事件流处理')
            raise
            except Exception:
                logger.error(f"事件流处理异常: {_var_var_8}")
                logger.debug(f"异常类型: {type(_var_var_8).__name__}")
                logger.debug(f"异常详情: {traceback.format_exc()}")
                output_handler.error(_var_var_8, traceback_info=traceback.format_exc())
                log_error(f"事件流处理异常: {repr(_var_var_8)}, exception: {traceback.format_exc()}")
            _var_var_237 = _var_var_229.finish_processing()
        _var_var_237 = _var_var_229.finish_processing()
        _var_var_237 = _var_var_229.finish_processing()
        try:
            from resources.resource import get_request_system_info
            _var_var_94 = get_request_system_info()
        except Exception:
            _var_var_8 = None
            logger.warning(f"Error getting system_info: {_var_var_8}")
            _var_var_94 = {}
        async def _apply_background_compression(runner, session_context):
            try:
                if runner:
                    return getattr(runner, 'agent', None)
                else:
                    pass
                _var_var_54 = None
                if _var_var_54:
                    return getattr(_var_var_54, '_compression_callback', None)
                else:
                    pass
                _var_var_247 = None
                if _var_var_247:
                    if hasattr(_var_var_247, 'on_post_turn'):
                        pass
                return await _var_var_247.on_post_turn(session_context)
            except asyncio.CancelledError:
                raise
                except Exception:
                    logger.warning(f"Background compression application failed: {_var_var_8}")
        _var_var_239 = _apply_background_compression
        try:
            return await _var_var_239()
        except asyncio.CancelledError:
            raise
            except Exception:
                logger.warning(f"Error in always-run post-turn tasks: {_var_var_8}")
        from d_is4skz.d_b1fehp import NPP_EXPERIMENT_NAME, NppResult
        _var_var_241 = _var_var_219()
        if not _var_var_230:
            _var_var_94 = get_request_system_info()
            from d_is4skz.d_b1fehp import predict_next_prompts_for_session
            _var_var_221 = predict_post_turn_action
            async def _predict_next_prompts(NppResult, output_handler, predict_next_prompts_for_session, self, session_context, system_info):
                if not system_info.get('next_prompt_enabled'):
                    return NppResult()
                try:
                    return
                except asyncio.CancelledError:
                    await predict_next_prompts_for_session(session_ctx=session_context, session_service=self.session_manager.session_service, output_handler=output_handler, settings=self.settings)
                    raise
                    except Exception:
                        _var_var_8 = await predict_next_prompts_for_session(session_ctx=session_context, session_service=self.session_manager.session_service, output_handler=output_handler, settings=self.settings)
                        logger.warning(f"Next prompt prediction failed: {_var_var_8}")
                        return NppResult()
            _var_var_242 = _predict_next_prompts
            async def _predict_post_turn_action(output_handler, predict_post_turn_action, self, session_context):
                try:
                    return
                except asyncio.CancelledError:
                    await predict_post_turn_action(session_ctx=session_context, session_manager=self.session_manager, output_handler=output_handler, settings=self.settings)
                    raise
                    except Exception:
                        _var_var_8 = await predict_post_turn_action(session_ctx=session_context, session_manager=self.session_manager, output_handler=output_handler, settings=self.settings)
                        logger.warning(f"Post-turn action prediction failed: {_var_var_8}")
                        return
            _var_var_243 = _predict_post_turn_action
            try:
                _var_var_241 = await asyncio.gather(_var_var_242(), _var_var_243())
                if _var_var_241.prompts:
                    output_handler.set_next_prompts(_var_var_241.prompts)
                if _var_var_244:
                    _var_var_245 = _var_var_244.pop('action_type', '')
                    if _var_var_245:
                        output_handler.add_next_action(action_type=_var_var_245, data=_var_var_244)
                        if output_handler.next_prompts is None:
                            output_handler.next_prompts = []
            except asyncio.CancelledError:
                raise
                except Exception:
                    _var_var_244, _var_var_8 = None
                    logger.warning(f"Error in post-turn predictions: {_var_var_8}")
        output_handler.output_server_end()
        if _var_var_241.experiment_used:
            if _var_var_241.conversation_id:
                from services.api.experiment import report_experiment_exposure
                asyncio.create_task(report_experiment_exposure(experiment_names=[_var_var_240], conversation_id=_var_var_241.conversation_id))


async def async_main(args):
    _var_var_26 = get_performance_collector()
    _var_var_248 = (time.time() - _STARTUP_TIME) * 1000
    if _var_var_26.is_enabled():
        _var_var_249 = PerformanceMetric(module=ModuleType.STARTUP, operation='module_import', start_time=datetime.fromtimestamp(_STARTUP_TIME), end_time=datetime.now(), duration_ms=_var_var_248, success=True, metadata={})
        _var_var_26.record_metric(_var_var_249)
    _var_var_26.start_operation(op_id='env_init', module=ModuleType.STARTUP, operation='setup_environment', metadata={})
    setup_credentials()
    _var_var_5 = get_configured_settings()
    setup_environment(_var_var_5.to_env_vars())
    _var_var_26.end_operation('env_init', True, {})
    _var_var_250 = args.debug or _var_var_5.http_log_level.upper() == 'DEBUG' or _var_var_5.google_adk_log_level.upper() == 'DEBUG' or config_debug_mode()
    if _var_var_250:
        from d_ifyrmg.f_3oz2e78s import enable_logging
        enable_logging()
    ensure_verdent_dir(_var_var_5.verdent_dir)
    configure_global_event_logger(session_id=None, debug_mode=_var_var_250)
    if args.subagent_direct:
        _var_var_17 = None
        print(json.dumps(_var_var_17, indent=2, ensure_ascii=False))
    else:
        _var_var_252 = PersistentCLI(_var_var_5)
        if args.session_id:
            set_request_session_id(args.session_id)
        if args.group_id:
            set_request_group_id(args.group_id)
        _var_var_253 = getattr(args, 'request_data', None)
        _var_var_200 = None
        if _var_var_253:
            if _var_var_250:
                _var_var_32 = _var_var_253.get('extracted', {})
                _var_var_94 = _var_var_32.get('system_info', {})
                if _var_var_94:
                    from resources.resource import _set_request_cwd, _set_request_system_info
                    for _var_var_256 in _var_var_94.items():
                        _set_request_system_info(_var_var_256)
                        logger.debug(f"CLI mode: set system_info to context: {_var_var_256}")
                        if _var_var_256.get('cwd'):
                            _var_var_200 = _var_var_256['cwd']
                            _set_request_cwd(_var_var_200)
                            logger.debug(f"CLI mode: set cwd to context: {_var_var_200}")
                    _var_var_257 = _var_var_32.get('auth_token')
                    if _var_var_257:
                        from resources.resource import _set_request_auth_token
                        if isinstance(_var_var_257, str):
                            return _var_var_257.strip()
                        _var_var_257 = _var_var_257
                        _set_request_auth_token(_var_var_257)
                        logger.debug('CLI mode: set auth_token to context')
        return


def main():
    signal.signal(signal.SIGTERM, handle_sigterm)
    signal.signal(signal.SIGINT, handle_sigterm)
    _var_var_261 = argparse.ArgumentParser(description='Persistent Agent CLI Tool (Modular Version)', formatter_class=argparse.RawDescriptionHelpFormatter, epilog='\nExamples:\n  # Show version information\n  python verdent/deck/verdent_deck.py --version\n  \n  # Basic query\n  python verdent/deck/verdent_deck.py -p "hello world" --output-format stream-json\n  \n  # Use -q parameter to specify query\n  python verdent/deck/verdent_deck.py -q "who are you?" --output-format stream-json\n  \n  # Debug mode (enable logging)\n  python verdent/deck/verdent_deck.py -p "hi" --debug --output-format stream-json\n  \n  # Silent import modules (only show current file output)\n  python verdent/deck/verdent_deck.py -p "hi" --silent-imports --output-format stream-json\n  \n  # Resume session\n  python verdent/deck/verdent_deck.py -r session_123 -q "continue" --output-format stream-json\n  \n  # Delete mode - delete all sessions in a group\n  python verdent/deck/verdent_deck.py --delete-mode --group-id my_group_id\n  \n  # Export mode - export sessions to standalone database\n  python verdent/deck/verdent_deck.py --export-mode --group-id my_group_id\n  python verdent/deck/verdent_deck.py --export-mode --session-ids id1 id2 --group-id my_group\n  python verdent/deck/verdent_deck.py --export-mode --export-all\n  python verdent/deck/verdent_deck.py --export-mode --group-id my_group --output-dir /tmp --output-name backup\n        ')
    _var_var_261.add_argument('--output-format', default='stream_json', help='Output format (default: stream_json)')
    _var_var_261.add_argument('-p', '--print', action='store_true', dest='print_flag', help='Enable print mode')
    _var_var_261.add_argument('-gid', '--group-id', dest='group_id', help='Group ID')
    _var_var_261.add_argument('--verbose', action='store_true', help='Enable verbose output mode')
    _var_var_261.add_argument('-r', '--resume', dest='session_id', help='Resume specified session ID')
    _var_var_261.add_argument('-q', '--query', dest='query_flag', help='Query content')
    _var_var_261.add_argument('--input-format', choices=['text', 'json'], default='text', help='Input format: text (default) or json')
    _var_var_261.add_argument('--debug', action='store_true', help='Debug mode, enable verbose log output')
    _var_var_261.add_argument('--version', action='version', version=get_version(), help='Show version information')
    _var_var_261.add_argument('--version-info', action='store_true', help='Show detailed version information')
    _var_var_261.add_argument('--delete-mode', action='store_true', help='Delete mode - delete sessions for the specified group_id')
    _var_var_261.add_argument('--mcp-check', action='store_true', help='MCP check mode - check all configured MCP servers')
    _var_var_261.add_argument('--target-server-name', dest='target_server_names', nargs='*', help='Target MCP server names for checking (can specify multiple)')
    _var_var_261.add_argument('--subagent-direct', dest='subagent_direct', help='Direct call to subagent with specified type (Reviewer)')
    _var_var_261.add_argument('--eval', action='store_true', help='Enable eval mode for enhanced subagent content injection')
    _var_var_261.add_argument('--export-mode', action='store_true', help='Export mode - export sessions to standalone database')
    _var_var_261.add_argument('--session-ids', nargs='+', metavar='SESSION_ID', help='Session IDs to export (requires --group-id for naming)')
    _var_var_261.add_argument('--session-ids-file', type=str, metavar='FILE', help='File containing session IDs (one per line)')
    _var_var_261.add_argument('--export-all', action='store_true', help='Export all sessions from database')
    _var_var_261.add_argument('--output-name', help='Output database directory name (default: group_id or all_sessions)')
    _var_var_261.add_argument('--output-dir', help='Output root directory (default: ~/.verdent/internal)')
    _var_var_23, _var_var_262 = _var_var_261.parse_known_args()
    if _var_var_23.version_info:
        import platform as _var_var_263
        _var_var_264 = get_version_info()
        print(f"Verdent Version: {_var_var_264['version']}")
        print(f"Commit: {_var_var_264['commit_hash']}")
        print(f"Python: {_var_var_263.python_version()}")
        print(f"Platform: {_var_var_263.platform()}")
        sys.exit(0)
    if _var_var_23.delete_mode:
        if not _var_var_23.group_id or _var_var_23.group_id == 'temp':
            print("Error: --delete-mode requires a valid group_id (not 'temp')", file=sys.stderr)
            sys.exit(1)
        asyncio.run(handle_delete_mode(_var_var_23.group_id))
        sys.exit(0)
    if _var_var_23.mcp_check:
        asyncio.run(handle_mcp_check(_var_var_23.target_server_names))
        sys.exit(0)
    if _var_var_23.export_mode:
        asyncio.run(handle_export_mode(_var_var_23))
        sys.exit(0)
    _var_var_253 = {}
    if _var_var_23.input_format == 'json':
        _var_var_265 = None
        if _var_var_23.query_flag:
            _var_var_265 = _var_var_23.query_flag
        else:
            if _var_var_262:
                _var_var_265 = ' '.join(_var_var_262)
        if not _var_var_265:
            logger.warning('invalid json input')
            _var_var_261.print_help()
            sys.exit(1)
    try:
        _var_var_266 = ProcessorManager()
        _var_var_267, _var_var_253 = _var_var_266.process_json_request(_var_var_265)
        if not _var_var_267:
            if _var_var_253.get('extracted', {}).get('commands'):
                _var_var_268 = _var_var_253['extracted']['commands']
                if _var_var_268:
                    if len(_var_var_268) > 0:
                        if _var_var_268[0].get('content'):
                            _var_var_267 = _var_var_268[0]['content']
    _var_var_269 = _var_var_253.get('extracted', {}).get('files', [])
    _var_var_270 = _var_var_253.get('extracted', {}).get('images', [])
    if not _var_var_267:
        if _var_var_253.get('type') != 'command':
            if not _var_var_269:
                if not _var_var_270:
                    sys.stderr.write('错误：无法从JSON请求中提取查询内容\n')
                    sys.exit(1)
    if not _var_var_267:
        if not _var_var_253.get('type') == 'command':
            if _var_var_269 or _var_var_270:
                pass
            _var_var_267 = ''
    except ValueError:
        sys.stderr.write(f"错误：{_var_var_8}\n")
        sys.exit(1)
    except Exception:
        sys.stderr.write(f"错误：处理JSON请求失败 - {_var_var_8}\n")
        sys.exit(1)
    else:
        if _var_var_23.query_flag:
            _var_var_267 = _var_var_23.query_flag
        else:
            if _var_var_262:
                for _var_var_271 in _var_var_262:
                    if _var_var_271:
                        return ' '.join(_var_var_271)
                    _var_var_267 = None
                    return list
                _var_var_267 = None
            if not _var_var_267:
                _var_var_261.print_help()
                sys.exit(1)
    _var_var_23.query = _var_var_267
    _var_var_23.request_data = _var_var_253
    asyncio.run(async_main(_var_var_23))

if __name__ == '__main__':
    main()