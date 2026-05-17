from dataclasses import dataclass
from typing import List, Literal, Optional

class SkillConfig:
    __annotations__['name'] = str
    __annotations__['description'] = str
    __annotations__['path'] = str
    __annotations__['content'] = str
    __annotations__['user_invocable'] = bool
    __annotations__['disable_model_invocation'] = bool
    __annotations__['context'] = Literal[('inline', 'fork')]
    __annotations__['agent'] = Optional[str]
    __annotations__['allowed_tools'] = Optional[List[str]]
    __annotations__['model'] = Optional[str]
    user_invocable = True
    disable_model_invocation = False
    context = 'inline'
    agent = None
    allowed_tools = None
    model = None