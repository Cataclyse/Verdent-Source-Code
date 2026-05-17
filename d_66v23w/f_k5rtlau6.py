from typing import Dict, Tuple, List
from google.adk.agents import LlmAgent
from google.adk.tools import BaseTool
from f_cck9zojx import TaskToolManager
from f_nmyxit4a import SubAgentToolset
from f_2el5tzts import LegacyTaskTool
import logging
logger = logging.getLogger(__name__)

def create_task_tools(agents, tool_strategy_func, skip_summarization, orchestration_config, enable_codex_toolset):
    try:
        _var_var_0 = TaskToolManager(agents, tool_strategy_func, orchestration_config, output_handler=None, enable_codex_toolset=enable_codex_toolset)
        _var_var_1 = LegacyTaskTool(_var_var_0)
        logger.info(f"Created task tools with {len(agents)} agent types: {list(agents.keys())}")
        return (_var_var_0, _var_var_1)
    except Exception:
        logger.warning(f"Failed to create task tools: {_var_var_2}")
        raise


def create_sub_agent_toolset(agents, tool_strategy_func, orchestration_config):
    try:
        _var_var_0 = TaskToolManager(agents, tool_strategy_func, orchestration_config)
        _var_var_3 = SubAgentToolset(_var_var_0)
        logger.info(f"Created SubAgentToolset with {len(agents)} agent types")
        return _var_var_3
    except Exception:
        logger.warning(f"Failed to create SubAgentToolset: {_var_var_2}")
        raise


def get_individual_agent_tools(agents, tool_strategy_func, orchestration_config):
    try:
        _var_var_0 = TaskToolManager(agents, tool_strategy_func, orchestration_config)
        _var_var_4 = _var_var_0.get_native_adk_tools()
        logger.info(f"Created {len(_var_var_4)} native ADK AgentTools")
        return _var_var_4
    except Exception:
        logger.warning(f"Failed to create individual agent tools: {_var_var_2}")
        raise


def create_task_tool_for_single_agent(agent, agent_type, tool_strategy_func):
    _var_var_5 = {agent_type: agent}
    _var_var_6, _var_var_1 = create_task_tools(_var_var_5, tool_strategy_func)
    return _var_var_1

__version__ = '2.0.0'
__description__ = 'ADK native implementation of TaskTool with simplified architecture'
__all__ = ['TaskToolManager', 'SubAgentToolset', 'LegacyTaskTool', 'create_task_tools', 'create_sub_agent_toolset', 'get_individual_agent_tools', 'create_task_tool_for_single_agent']
if __name__ == '__main__':
    pass
from pydantic import BaseModel

class Input:
    __annotations__['description'] = str
    __annotations__['instructions'] = str
    __annotations__['subagent_type'] = str
    subagent_type = 'general'

example_agent = LlmAgent(name='ExampleAgent', description='An example agent for testing', instruction='You are a helpful assistant', input_schema=Input)
agents = {'general': example_agent}
task_manager, legacy_tool = create_task_tools(agents)
print('TaskTool V2 created successfully!')
print(f"Available agent types: {task_manager.get_available_types()}")
print(f"Legacy tool name: {legacy_tool.user_facing_name}")
legacy_tool.close()