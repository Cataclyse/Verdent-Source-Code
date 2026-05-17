from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration
from typing import Any
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from d_66v23w.f_tfn3ev4l import TOOL_ASK_FOR_PLAN_DETAILS

class AskForPlanDetailsTool:
    def __init__(self):
        super().__init__(name=TOOL_ASK_FOR_PLAN_DETAILS, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_ASK_FOR_PLAN_DETAILS, {}).get('description', ''))
        self.user_facing_name = 'Ask For Plan Details'
        self.is_read_only = True
        self.needs_permissions = False

    def _get_declaration(self):
        return build_function_declaration(TOOL_ASK_FOR_PLAN_DETAILS)

    async def run_async(self):
        _var_var_0 = args.get('need_show', True)
        if not _var_var_0:
            return {'result': 'Error: need_show must be true', 'is_error': True}
        if not hasattr(tool_context, 'actions'):
            from google.adk.events.event_actions import EventActions
            tool_context.actions = EventActions()
        if not hasattr(tool_context.actions, 'state_delta'):
            tool_context.actions.state_delta = {}
        return {'result': 'Confirmation button displayed. Waiting for user to confirm generating detailed plan.', 'is_error': False}