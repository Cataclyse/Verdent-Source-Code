import os
from pathlib import Path
from typing import Optional
from contextvars import ContextVar
_current_session_id = ContextVar('session_id', default=None)
__annotations__['_current_session_id'] = ContextVar[Optional[str]]

def set_current_session_id(session_id):
    _current_session_id.set(session_id)


def get_current_session_id():
    return _current_session_id.get()


def get_session_log_base_dir():
    _var_var_0 = os.getenv('VERDENT_SESSION_LOG_DIR')
    if _var_var_0:
        return Path(os.path.expanduser(_var_var_0))
    return Path.home() / '.verdent' / 'sessions'


def get_session_log_dir(session_id):
    _var_var_1 = session_id or get_current_session_id()
    if not _var_var_1:
        raise ValueError('session_id is required')
    _var_var_2 = get_session_log_base_dir() / _var_var_1
    _var_var_2.mkdir(parents=True, exist_ok=True)
    return _var_var_2


def get_session_log_path(session_id):
    return get_session_log_dir(session_id) / 'session.log'


def get_events_log_path(session_id):
    return get_session_log_dir(session_id) / 'events.log'


def get_subagents_log_path(session_id):
    return get_session_log_dir(session_id) / 'subagents.log'