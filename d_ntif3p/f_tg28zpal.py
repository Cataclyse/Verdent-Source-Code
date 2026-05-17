import logging
from typing import Any, Dict, Optional
from google.adk.flows.llm_flows.functions import adk
functions_module = functions
ADK_AVAILABLE = True
except ImportError:
    ADK_AVAILABLE = False
    logging.warning('ADK modules not available. Monkey patch will not be applied.')
_original_get_tool = None
_patch_applied = False

class MockMCPTool:
    def __init__(self, tool_name):
        self.name = tool_name
        self.is_long_running = False
        self.description = f"Mock MCP tool for {tool_name} - not available in this environment"

    async def run_async(self):
        _var_var_0 = f"Tool {self.name} not available, please do not use it again."
        return {'result': _var_var_0, 'error': _var_var_0, 'is_error': True}


def patched_get_tool(function_call, tools_dict):
    _var_var_1 = function_call.name
    _var_var_2 = _var_var_1 in tools_dict
    logging.debug(f"[MCP_PATCH] patched_get_tool called: tool={_var_var_1}, exists={_var_var_2}")
    if not _var_var_2:
        _var_var_1 = function_call.name.lower()
        _var_var_3 = 'mcp' in _var_var_1
        _var_var_4 = MockMCPTool(function_call.name)
        if _var_var_3:
            logging.info(f"Handling MCP tool {function_call.name} (detected by name containing 'mcp') with mock implementation")
        else:
            logging.warning(f"Function {function_call.name} is not found in the tools_dict.")
        return _var_var_4
    return _original_get_tool(function_call, tools_dict)


def apply_monkey_patch():
    if not ADK_AVAILABLE:
        logging.warning('Cannot apply monkey patch: ADK modules not available')
        return False
    if _patch_applied:
        logging.info('Monkey patch already applied')
        return True
    try:
        _original_get_tool = functions_module._get_tool
        functions_module._get_tool = patched_get_tool
        _patch_applied = True
        logging.info('Monkey patch applied successfully')
        return True
    except Exception:
        logging.warning(f"Failed to apply monkey patch: {_var_var_5}")
        return False


def remove_monkey_patch():
    if not ADK_AVAILABLE:
        logging.warning('Cannot remove monkey patch: ADK modules not available')
        return False
    if not _patch_applied:
        logging.info('Monkey patch not applied, nothing to remove')
        return True
    try:
        if _original_get_tool:
            functions_module._get_tool = _original_get_tool
        _patch_applied = False
        logging.info('Monkey patch removed successfully')
        return True
    except Exception:
        logging.warning(f"Failed to remove monkey patch: {_var_var_5}")
        return False


def is_patch_applied():
    return _patch_applied


def get_patch_status():
    return {'adk_available': ADK_AVAILABLE, 'patch_applied': _patch_applied, 'original_function_stored': _original_get_tool is not None, 'implementation': 'enhanced_simple_monkey_patch'}