from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
import re
from typing import Any, Dict, Optional

class HookType:
    SESSION_START = 'SessionStart'
    USER_PROMPT_SUBMIT = 'UserPromptSubmit'
    PRE_TOOL_USE = 'PreToolUse'
    POST_TOOL_USE = 'PostToolUse'
    SESSION_END = 'SessionEnd'

USER_QUERY_TAG_PATTERN = re.compile('^<user_query>(.*)</user_query>', re.DOTALL | re.IGNORECASE)
MANAGER_WRAP_TAG_PATTERN = re.compile('^<(user_query|task_notification|scheduled_task|memory_import)(?:\\s[^>]*)?>(.*)</\\1>', re.DOTALL | re.IGNORECASE)

def extract_real_user_prompt(user_prompt):
    if not (isinstance(user_prompt, str) and user_prompt):
        return ''
    else:
        _var_var_0 = MANAGER_WRAP_TAG_PATTERN.match(user_prompt)
        if not _var_var_0:
            return user_prompt
    return _var_var_0.group(2).strip()


class HookResult:
    __annotations__['exit_code'] = int
    __annotations__['stdout_json'] = Optional[Dict[(str, Any)]]
    __annotations__['stdout_text'] = Optional[str]
    __annotations__['stderr_text'] = Optional[str]
    stdout_json = None
    stdout_text = None
    stderr_text = None

    def is_blocking_error(self):
        return self.exit_code == 2

    def is_warning(self):
        return self.exit_code not in frozenset({0, 2})

    def message(self):
        return self.stdout_text or self.stderr_text or ''

    def is_success(self):
        return self.exit_code == 0
    is_blocking_error = ('return', bool)()
    is_warning = ('return', bool)()
    message = ('return', str)()
    is_success = ('return', bool)()


class HookConfig:
    __annotations__['hook_type'] = str
    __annotations__['command'] = Optional[str]
    __annotations__['agent_type'] = Optional[str]
    __annotations__['arguments'] = Optional[Dict[(str, Any)]]
    __annotations__['timeout'] = Optional[int]
    __annotations__['matcher'] = Optional[str]
    __annotations__['scope'] = Optional[str]
    command = None
    agent_type = None
    arguments = None
    timeout = None
    matcher = None
    scope = None

    def from_dict(cls, data):
        _var_var_1 = data.copy()
        if 'type' in _var_var_1:
            _var_var_1['hook_type'] = _var_var_1.pop('type')
        return cls(**_var_var_1)
    from_dict = ('data', Dict[(str, Any)], 'return', 'HookConfig')()


class HookGroupConfig:
    __annotations__['matcher'] = Optional[str]
    __annotations__['scope'] = Optional[str]
    __annotations__['mode'] = Optional[str]
    __annotations__['hooks'] = Optional[list]
    matcher = None
    scope = None
    mode = None
    hooks = None

    def from_dict(cls, data):
        return cls(**data)
    from_dict = ('data', Dict[(str, Any)], 'return', 'HookGroupConfig')()


class BuiltinHookContext:
    __annotations__['session_id'] = str
    __annotations__['user_prompt'] = str
    __annotations__['session_state'] = Dict[(str, Any)]
    __annotations__['hook_type'] = str
    __annotations__['session_ctx'] = Any
    __annotations__['session_manager'] = Any
    session_ctx = None
    session_manager = None

    def from_session_context(cls, session_ctx, user_prompt, hook_type, session_manager):
        return cls(session_id=getattr(session_ctx, 'session_id', ''), user_prompt=user_prompt, session_state=getattr(session_ctx, 'state', None) or {}, hook_type=hook_type, session_ctx=session_ctx, session_manager=session_manager)
    from_session_context = str()


class BuiltinHook:
    def name(self):
        pass

    def hook_event(self):
        pass

    def conditions(self):
        pass

    def check_conditions(self, session_state):
        _var_var_2 = self.conditions
        if not _var_var_2:
            return True
        return list(_var_var_2.items()())

    async def execute(self, context):
        pass
    name = ('return', str)()()
    hook_event = ('return', str)()()
    conditions = ('return', Optional[Dict])()
    execute = ('context', BuiltinHookContext, 'return', HookResult)()