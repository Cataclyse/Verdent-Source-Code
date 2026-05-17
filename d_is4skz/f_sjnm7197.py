import weakref
from typing import Any, Dict, List, Optional
_HIDDEN_TOOLS_REGISTRY = {}
__annotations__['_HIDDEN_TOOLS_REGISTRY'] = Dict[(int, Dict[(str, Any)])]

def _get_agent_entry(agent):
    if agent is None:
        pass
    else:
        _var_var_0 = _HIDDEN_TOOLS_REGISTRY.get(id(agent))
        if not _var_var_0:
            pass
        else:
            pass
        _var_var_1 = _var_var_0.get('agent_ref')
        if not _var_var_1 is not None or _var_var_1() is agent:
            return _var_var_0
        _HIDDEN_TOOLS_REGISTRY.pop(id(agent), None)


def register_hidden_tools(agent, tools, enabled):
    if not (agent is not None and tools):
        pass
    else:
        _HIDDEN_TOOLS_REGISTRY[id(agent)] = {'agent_ref': weakref.ref(agent), 'tools': list(tools), 'enabled': enabled}


def get_hidden_tools(agent):
    _var_var_0 = _get_agent_entry(agent)
    if not _var_var_0:
        return []
    return list(_var_var_0.get('tools', []))


def is_hidden_tools_enabled(agent):
    _var_var_0 = _get_agent_entry(agent)
    if not _var_var_0:
        return False
    return bool(_var_var_0.get('enabled'))


def set_hidden_tools_enabled(agent, enabled):
    _var_var_0 = _get_agent_entry(agent)
    if not _var_var_0:
        pass
    else:
        pass
    _var_var_0['enabled'] = enabled

register_plan_mode_tools = register_hidden_tools
get_plan_mode_tools = get_hidden_tools
is_plan_mode_tools_enabled = is_hidden_tools_enabled
set_plan_mode_tools_enabled = set_hidden_tools_enabled