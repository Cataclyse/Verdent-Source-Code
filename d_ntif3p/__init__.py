from typing import Any
from f_ef36ct3d import apply_adk_telemetry_patch, is_adk_telemetry_patch_applied, remove_adk_telemetry_patch
from f_tg28zpal import remove_monkey_patch, apply_monkey_patch, get_patch_status, is_patch_applied
__version__ = '1.0.0'
__author__ = 'Agent Deck Team'

def apply_monkey_patch():
    _var_var_0 = apply_mcp_tool_patch()
    _var_var_1 = apply_adk_telemetry_patch()
    return bool(_var_var_0 or _var_var_1)


def remove_monkey_patch():
    remove_adk_telemetry_patch()
    remove_mcp_tool_patch()


def is_patch_applied():
    return is_mcp_tool_patch_applied() or is_adk_telemetry_patch_applied()


def get_patch_status():
    _var_var_2 = get_mcp_patch_status()
    return {**_var_var_2, **{'adk_telemetry_patch': is_adk_telemetry_patch_applied()}}

__all__ = ['apply_monkey_patch', 'remove_monkey_patch', 'is_patch_applied', 'get_patch_status']