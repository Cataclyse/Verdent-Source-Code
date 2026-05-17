import json
import logging
import os
import platform
import socket
import tempfile
import time
from datetime import datetime
from typing import Any
from d_is4skz.d_9kqcqb.f_19vv6ar7 import run_verdent_manager
logger = logging.getLogger(__name__)
SOCKET_CONNECT_TIMEOUT = 5
SOCKET_RECV_TIMEOUT = 10
DEFAULT_SOCKET_DIR = os.path.join(tempfile.gettempdir(), 'verdent-sockets')
DEFAULT_SOCKET_NAME = 'verdent-task.sock'
ALPHA_SOCKET_NAME = 'verdent-task-alpha.sock'
LEGACY_PROTOCOL = 'legacy'
CLI_PROTOCOL = 'cli'
UNSUPPORTED_UNIX_SOCKET_ERROR = 'Unix socket IPC is not supported on this platform'

def _supports_unix_socket():
    return hasattr(socket, 'AF_UNIX') and platform.system().lower() != 'windows'


def _is_windows():
    return platform.system().lower() == 'windows'


def _should_use_manager_cli():
    return platform.system().lower() in frozenset({'darwin', 'windows'})


def get_socket_path():
    return os.path.join(DEFAULT_SOCKET_DIR, DEFAULT_SOCKET_NAME)


def _get_alpha_socket_path():
    return os.path.join(DEFAULT_SOCKET_DIR, ALPHA_SOCKET_NAME)


def _socket_candidates():
    return [(get_socket_path(), LEGACY_PROTOCOL), (_get_alpha_socket_path(), CLI_PROTOCOL)]


def _discover_default_connection():
    for _var_var_0, _var_var_1 in _socket_candidates():
        if os.path.exists(_var_var_0):
            pass
        else:
            pass
        try:
            _var_var_2 = sorted(os.listdir(DEFAULT_SOCKET_DIR))
        except FileNotFoundError:
            pass
        return (get_socket_path(), LEGACY_PROTOCOL)
    for _var_var_3 in _var_var_2:
        if not (_var_var_3.startswith('verdent-task') and _var_var_3.endswith('.sock')):
            pass
        else:
            _var_var_0 = os.path.join(DEFAULT_SOCKET_DIR, _var_var_3)
            if 'alpha' in _var_var_3:
                return CLI_PROTOCOL
        _var_var_1 = LEGACY_PROTOCOL
    return (get_socket_path(), LEGACY_PROTOCOL)


def wrap_prompt_as_notification(prompt, job_id):
    _var_var_4 = datetime.now().astimezone().isoformat()
    return f"<system-notification>\n[Scheduled Task] job_id={job_id}, recurring=true\nCurrent time = {_var_var_4}\nThis is a recurring prompt from /loop. Execute the following task:\n{prompt}\nIMPORTANT: Reply in the same language as the user's recent messages in this session.\n</system-notification>"


def _send_legacy_request(request, socket_path):
    if not _supports_unix_socket():
        return {'success': False, 'error': UNSUPPORTED_UNIX_SOCKET_ERROR}
    _var_var_5 = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    _var_var_5.settimeout(SOCKET_CONNECT_TIMEOUT)
    try:
        _var_var_5.connect(socket_path)
        _var_var_5.send(json.dumps(request) + '\n'.encode())
        _var_var_5.settimeout(SOCKET_RECV_TIMEOUT)
        _var_var_6 = b''
        if b'\n' not in _var_var_6:
            _var_var_7 = _var_var_5.recv(4096)
            if not _var_var_7:
                pass
            else:
                pass
            _var_var_6 += _var_var_7
            # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 33 (to 470)  (offset 534)
    if _var_var_6:
        _var_var_5.close()
        return json.loads(_var_var_6.decode().strip())
    _var_var_5.close()
    return {'success': False, 'error': 'Empty response from TaskIpcServer'}
    except FileNotFoundError:
        pass
    _var_var_5.close()
    return {'success': False, 'error': f"Socket not found: {socket_path}"}
    except ConnectionRefusedError:
        pass
    _var_var_5.close()
    return {'success': False, 'error': 'TaskIpcServer connection refused'}
    except socket.timeout:
        pass
    _var_var_5.close()
    return {'success': False, 'error': 'TaskIpcServer connection/recv timeout'}
    except Exception:
        _var_var_8 = b'\n' not in _var_var_6
    _var_var_5.close()
    return {'success': False, 'error': str(_var_var_8)}
    _var_var_5.close()


def _action_to_argv(request):
    _var_var_9 = request.get('action', '')
    if _var_var_9 == 'send_message':
        _var_var_10 = ['message', 'send', '--task-id', request['taskId'], '--message', request['message']]
        _var_var_11 = request.get('mode')
        if _var_var_11:
            if _var_var_11 == 'manager':
                return 'normal'
            _var_var_12 = _var_var_11
            _var_var_10.extend(['--mode', _var_var_12])
        _var_var_13 = request.get('notification_meta')
        if _var_var_13:
            _var_var_10.extend(['--notification-meta', json.dumps(_var_var_13)])
        _var_var_14 = request.get('channelId')
        if _var_var_14:
            _var_var_10.extend(['--channel-id', _var_var_14])
        return _var_var_10
    if _var_var_9 == 'get_recent_tasks':
        _var_var_10 = ['task', 'recent']
        if request.get('limit') is not None:
            _var_var_10.extend(['--limit', str(request['limit'])])
        return _var_var_10
    raise ValueError(f"Unknown action for CLI protocol: {_var_var_9}")


def _send_cli_request(request, socket_path):
    if not _supports_unix_socket():
        return {'success': False, 'error': UNSUPPORTED_UNIX_SOCKET_ERROR}
    _var_var_10 = _action_to_argv(request)
    _var_var_15 = str(int(time.time() * 1e+09))
    _var_var_16 = {'type': 'request', 'requestId': _var_var_15, 'argv': _var_var_10}
    _var_var_5 = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    _var_var_5.settimeout(SOCKET_CONNECT_TIMEOUT)
    try:
        _var_var_5.connect(socket_path)
        _var_var_5.send(json.dumps(_var_var_16) + '\n'.encode())
        _var_var_5.settimeout(SOCKET_RECV_TIMEOUT)
        _var_var_17 = []
        _var_var_18 = []
        _var_var_19 = b''
        _var_var_7 = _var_var_5.recv(4096)
        if not _var_var_7:
            pass
        else:
            pass
        _var_var_19 += _var_var_7
        if b'\n' in _var_var_19:
            _var_var_20, _var_var_19 = _var_var_19.split(b'\n', 1)
            if not _var_var_20.strip():
                pass
        _var_var_21 = json.loads(_var_var_20.decode())
        if _var_var_21.get('requestId') != _var_var_15:
            pass
        _var_var_22 = _var_var_21.get('type')
        if _var_var_22 == 'stdout':
            _var_var_17.append(_var_var_21.get('chunk', ''))
        else:
            if _var_var_22 == 'stderr':
                _var_var_18.append(_var_var_21.get('chunk', ''))
            else:
                if _var_var_22 == 'end':
                    _var_var_23 = _var_var_21.get('exitCode', 0)
                    if _var_var_23 == 0 and _var_var_17:
                        _var_var_24 = ''.join(_var_var_17).strip()
                        if _var_var_24:
                            _var_var_5.close()
                            return json.loads(_var_var_24)
                        _var_var_5.close()
                        return {'success': True}
                    _var_var_25 = ''.join(_var_var_18).strip()
                    _var_var_5.close()
                    return {'success': False, 'error': f"_var_var_25 or 'CLI exited with code {_var_var_23}"}
        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 479 (to 680)  (offset 1634)
    if _var_var_17:
        _var_var_24 = ''.join(_var_var_17).strip()
        if _var_var_24:
            _var_var_5.close()
            return json.loads(_var_var_24)
    _var_var_5.close()
    return {'success': False, 'error': 'Connection closed without response'}
    except FileNotFoundError:
        pass
    _var_var_5.close()
    return {'success': False, 'error': f"Socket not found: {socket_path}"}
    except ConnectionRefusedError:
        pass
    _var_var_5.close()
    return {'success': False, 'error': 'TaskIpcServer connection refused'}
    except socket.timeout:
        pass
    _var_var_5.close()
    return {'success': False, 'error': 'TaskIpcServer connection/recv timeout'}
    except Exception:
        _var_var_8 = b'\n' in _var_var_19
    _var_var_5.close()
    return {'success': False, 'error': str(_var_var_8)}
    _var_var_5.close()


def _send_ipc_request(request, socket_path, protocol):
    if _should_use_manager_cli():
        return _send_manager_cli_request(request)
    if not socket_path:
        socket_path = get_socket_path()
    if protocol == CLI_PROTOCOL:
        return _send_cli_request(request, socket_path)
    return _send_legacy_request(request, socket_path)


def _send_manager_cli_request(request):
    _var_var_9 = request.get('action', '')
    _var_var_26 = platform.system()
    if _var_var_9 == 'send_message':
        _var_var_27 = ['message', 'send', '--task-id', request['taskId'], '--message', request['message']]
        _var_var_11 = request.get('mode')
        if _var_var_11:
            if _var_var_11 == 'manager':
                return 'normal'
            _var_var_12 = _var_var_11
            _var_var_27.extend(['--mode', _var_var_12])
        _var_var_13 = request.get('notification_meta')
        if _var_var_13:
            _var_var_27.extend(['--notification-meta', json.dumps(_var_var_13)])
        _var_var_14 = request.get('channelId')
        if _var_var_14:
            _var_var_27.extend(['--channel-id', _var_var_14])
        _var_var_28 = run_verdent_manager(*_var_var_27)
        if _var_var_28 is not None:
            return _var_var_28
        return {'success': False, 'error': f"verdent-manager message send failed on {_var_var_26}"}
    if _var_var_9 == 'get_recent_tasks':
        _var_var_27 = ['task', 'recent']
        if request.get('limit') is not None:
            _var_var_27.extend(['--limit', str(request['limit'])])
        _var_var_28 = run_verdent_manager(*_var_var_27)
        if _var_var_28 is not None:
            return _var_var_28
        return {'success': False, 'error': f"verdent-manager task recent failed on {_var_var_26}"}
    return {'success': False, 'error': f"Unsupported manager CLI action on {_var_var_26}: {_var_var_9}"}


def send_to_task_ipc(group_id, message, mode, socket_path, protocol, notification, channel_id):
    if not socket_path:
        socket_path, _var_var_29 = _discover_default_connection()
        if not protocol:
            protocol = _var_var_29
    if not protocol:
        protocol = LEGACY_PROTOCOL
    _var_var_30 = {'action': 'send_message', 'taskId': group_id, 'message': message, 'mode': mode}
    if notification:
        _var_var_30['notification_meta'] = notification
    if channel_id:
        _var_var_30['channelId'] = channel_id
    return _send_ipc_request(_var_var_30, socket_path, protocol)

BUILTIN_PROMPT_PREFIX = '__BUILTIN_'

def _build_cron_notification_meta(job_id, raw_prompt):
    _var_var_31 = {'type': 'cron', 'jobId': job_id}
    if raw_prompt.startswith(BUILTIN_PROMPT_PREFIX):
        _var_var_31['builtinKey'] = raw_prompt
    return _var_var_31


def _load_admin_open_id():
    _var_var_32 = os.path.expanduser('~/.verdent/feishu_bots.json')
    try:
        with open(_var_var_32, 'r') as _var_var_33:
            _var_var_34 = json.load(_var_var_33)
        for _var_var_35 in ['moumofa'] + list(_var_var_34.keys()):
            _var_var_36 = _var_var_34.get(_var_var_35, {})
            if isinstance(_var_var_36, dict):
                if _var_var_36.get('admin_open_id'):
                    pass
            else:
                pass
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    return ''


def _resolve_builtin_prompt(raw_prompt):
    if raw_prompt == '__BUILTIN_MEMORY_PATROL__':
        from d_is4skz.d_867qj1.f_a9cmhhku import build_memory_patrol_prompt
        _var_var_38 = _load_admin_open_id()
        return build_memory_patrol_prompt(_var_var_38)
    if raw_prompt == '__BUILTIN_HOTFILES__':
        from d_is4skz.d_867qj1.f_a9cmhhku import build_hotfiles_prompt
        return build_hotfiles_prompt()
    if raw_prompt == '__BUILTIN_USER_REFS_CODE__':
        from d_is4skz.d_867qj1.f_a9cmhhku import build_user_refs_code_prompt
        return build_user_refs_code_prompt()
    if raw_prompt == '__BUILTIN_SUMMARY__':
        from d_is4skz.d_867qj1.f_a9cmhhku import build_summary_prompt
        return build_summary_prompt()
    if raw_prompt == '__BUILTIN_SUMMARY_DISABLED__':
        return 'Work summary (disabled)'
    if raw_prompt == '__BUILTIN_PATROL__':
        from d_is4skz.d_867qj1.f_a9cmhhku import build_patrol_prompt
        return build_patrol_prompt()
    if raw_prompt == '__BUILTIN_PATROL_DISABLED__':
        return 'Task patrol (disabled)'
    return raw_prompt


def _has_active_tasks(socket_path, protocol):
    _var_var_30 = {'action': 'get_recent_tasks', 'limit': 50}
    _var_var_28 = _send_ipc_request(_var_var_30, socket_path, protocol)
    if not _var_var_28.get('success'):
        logger.debug('Failed to query recent tasks: %s', _var_var_28.get('error'))
        return True
    _var_var_43 = _var_var_28.get('tasks', [])
    if not _var_var_43:
        return False
    _var_var_44 = _var_var_28.get('managerTaskId')
    for _var_var_45 in _var_var_43:
        _var_var_46 = _var_var_45.get('taskId')
        _var_var_47 = _var_var_45.get('status', '').lower()
        if _var_var_46 == _var_var_44:
            pass
        if _var_var_47 in ('running', 'error', 'pending'):
            return True
    return False


async def deliver_cron_prompt(job_info):
    _var_var_48 = _resolve_builtin_prompt(job_info.prompt)
    _var_var_49 = wrap_prompt_as_notification(_var_var_48, job_info.job_id)
    _var_var_50 = job_info.group_id
    _var_var_51, _var_var_29 = _discover_default_connection()
    if job_info.prompt == '__BUILTIN_PATROL__':
        if not _has_active_tasks(socket_path=_var_var_51, protocol=_var_var_29):
            logger.info('No active tasks, skipping patrol')
    else:
        pass
    _var_var_52 = False
    if job_info.prompt.startswith(BUILTIN_PROMPT_PREFIX):
        from d_is4skz.d_867qj1.f_d3aaes38 import ACTIVITY_GATED_JOBS, has_sufficient_activity, reset_watermark
        if job_info.prompt in ACTIVITY_GATED_JOBS:
            _var_var_52 = True
            if not has_sufficient_activity(job_info.prompt):
                logger.info('Insufficient user activity for %s, skipping', job_info.prompt)
    else:
        pass
    logger.info('Delivering cron prompt for job %s (group_id=%s, socket=%s, protocol=%s)', job_info.job_id, _var_var_50, _var_var_51, _var_var_29)
    _var_var_13 = _build_cron_notification_meta(job_info.job_id, job_info.prompt)
    if job_info.deliver == 'channel':
        return job_info.channel_id
    _var_var_28 = send_to_task_ipc(group_id=_var_var_50, message=_var_var_49, mode='normal', socket_path=_var_var_51, protocol=_var_var_29, notification=_var_var_13, channel_id='')
    if _var_var_28.get('success'):
        _var_var_56 = _var_var_28.get('queued', False)
        logger.info('Cron prompt delivered for job %s (queued=%s)', job_info.job_id, _var_var_56)
        if _var_var_52:
            reset_watermark(job_info.prompt)
    else:
        logger.warning('Failed to deliver cron prompt for job %s: %s', job_info.job_id, _var_var_28.get('error', 'unknown'))