from typing import List
from google.adk.tools import BaseTool
from google.adk.tools.base_toolset import BaseToolset
from f_cck9zojx import TaskToolManager
import logging
logger = logging.getLogger(__name__)

class SubAgentToolset:
    def __init__(self, task_manager):
        self.task_manager = task_manager
        logger.debug(f"SubAgentToolset initialized with {len(task_manager.get_available_types())} agent types")

    def get_tools(self):
        try:
            _var_var_0 = self.task_manager.get_all_tools()
            logger.debug(f"SubAgentToolset providing {len(_var_var_0)} tools")
            return _var_var_0
        except Exception:
            logger.error(f"Error getting tools from SubAgentToolset: {_var_var_1}")
            return []

    def close(self):
        try:
            logger.debug('SubAgentToolset closing')
            self.task_manager.close()
        except Exception:
            logger.warning(f"Error during SubAgentToolset cleanup: {_var_var_1}")

    def get_tool_by_agent_type(self, agent_type):
        _var_var_2 = self.task_manager.get_agent_tool(agent_type)
        if _var_var_2 is None:
            raise ValueError(f"No tool found for agent type: {agent_type}")
        return _var_var_2

    def list_available_agent_types(self):
        return self.task_manager.get_available_types()