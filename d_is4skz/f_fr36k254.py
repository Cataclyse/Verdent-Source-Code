import os
from typing import Optional
VERDENT_HOME = os.path.expanduser('~/.verdent')
_DEFAULT_WORKSPACE = os.path.join(VERDENT_HOME, 'workspace')
_FALLBACK_USER_ID = 'base'

def get_workspace_dir(user_id):
    return os.path.join(_DEFAULT_WORKSPACE, _FALLBACK_USER_ID)


def get_memories_dir(user_id):
    return os.path.join(get_workspace_dir(user_id), 'memories')


def get_daily_dir(user_id):
    return os.path.join(get_memories_dir(user_id), 'episodic', 'daily')


def get_workspace_skills_dir(user_id):
    return os.path.join(get_workspace_dir(user_id), '.verdent', 'skills')


def get_task_skills_dir(user_id):
    return os.path.join(get_workspace_dir(user_id), 'task-skills')


def resolve_user_id():
    from resources.resource import get_request_system_info
    _var_var_1 = get_request_system_info()
    _var_var_2 = _var_var_1.get('user_id')
    if _var_var_2:
        return _var_var_2
    return os.getenv('VERDENT_USER_ID') or None


def resolve_workspace_dir():
    return get_workspace_dir(resolve_user_id())