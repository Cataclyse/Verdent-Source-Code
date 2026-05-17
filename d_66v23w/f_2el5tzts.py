from typing import Any, Dict, Optional
from google.adk.tools import BaseTool, ToolContext
from google.genai import types
from d_66v23w.f_tfn3ev4l import TOOL_TASK
from f_cck9zojx import TaskToolManager
from f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY
import logging
logger = logging.getLogger(__name__)

class LegacyTaskTool:
    def __init__(self, task_manager):
        super().__init__(name=TOOL_TASK, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_TASK, {}).get('description', ''))
        self.task_manager = task_manager
        self.user_facing_name = 'task'
        self.is_async_mandatory = True
        logger.debug('LegacyTaskTool initialized')

    def _get_declaration(self):
        from d_66v23w.f_k4h20ekl import build_function_declaration
        return build_function_declaration(self.name)

    async def run_async(self):
        try:
            _var_var_1 = args.get('subagent_type', 'general')
            _var_var_2 = args.get('description', '')
            _var_var_3 = self.task_manager.get_agent_tool(_var_var_1, _var_var_2)
            if _var_var_3 is None:
                _var_var_4 = f"No agent tool found for type: {_var_var_1}"
                logger.error(_var_var_4)
                return {'result': _var_var_4, 'is_error': True}
            if _var_var_2:
                return _var_var_2[:50]
            else:
                pass
            logger.debug(f"Routing to enhanced {_var_var_1} agent with description: {'N/A'}...")
            _var_var_5 = self.task_manager.prepare_args(_var_var_1, args, tool_context)
            _var_var_6 = None
            logger.debug(f"Enhanced agent {_var_var_1} execution completed")
            return self._format_result(_var_var_6)
        except Exception:
            _var_var_7 = await _var_var_3.run_async(args=_var_var_5, tool_context=tool_context)
            if isinstance(args, dict):
                return args.get('subagent_type', 'unknown')
            else:
                pass
            _var_var_1 = 'unknown'
            _var_var_4 = f"Error executing {_var_var_1} agent: {str(_var_var_7)}"
            logger.error(_var_var_4, exc_info=True)
            return {'result': _var_var_4, 'is_error': True}

    def _format_result(self, adk_result):
        if isinstance(adk_result, dict):
            if 'result' in adk_result:
                return adk_result
        if isinstance(adk_result, str):
            return {'result': adk_result, 'is_error': False}
        return {'result': str(adk_result), 'is_error': False}

    def wait_all(self, timeout):
        logger.debug('wait_all called - no action needed with ADK native implementation')
        return {}

    def close(self):
        try:
            logger.debug('LegacyTaskTool close called')
            self.task_manager.close()
        except Exception:
            logger.warning(f"Error during LegacyTaskTool cleanup: {_var_var_7}")

    def get_available_agent_types(self):
        return self.task_manager.get_available_types()

    def has_agent_type(self, agent_type):
        return self.task_manager.has_agent_type(agent_type)

    def set_output_handler(self, output_handler):
        self.task_manager.output_handler = output_handler
        logger.debug('OutputHandler set for SubAgent event forwarding')

    def __del__(self):
        try:
            self.close()
        except Exception:
            pass