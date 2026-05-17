from typing import Any
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import InstrPrompt
from d_66v23w.f_tfn3ev4l import TOOL_SUBMIT_PLAN
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration

class SubmitPlanTool:
    def __init__(self):
        super().__init__(name=TOOL_SUBMIT_PLAN, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_SUBMIT_PLAN, {}).get('description', ''))
        self.user_facing_name = 'Submit Plan'
        self.is_read_only = True
        self.needs_permissions = False

    def _get_declaration(self):
        return build_function_declaration(TOOL_SUBMIT_PLAN)

    async def run_async(self):
        _var_var_0 = validate_submit_plan_args(args)
        if _var_var_0:
            return {'result': f"Error: {_var_var_0}", 'is_error': True}
        if not hasattr(tool_context, 'actions'):
            from google.adk.events.event_actions import EventActions
            tool_context.actions = EventActions()
        if not hasattr(tool_context.actions, 'state_delta'):
            tool_context.actions.state_delta = {}
        return {'result': InstrPrompt.PLAN_TOOL_RESULT_PROMPT, 'is_error': False, '_break_react': True}

# UNKNOWN OPCODE: SET_UPDATE 1  (offset 144)
_PLACEHOLDER_PATTERNS = {}(frozenset({'tbd', 'none', 'noop', 'null', 'todo', 'no_op', 'placeholder', 'n/a', 'no-op'}))
_MIN_PLAN_TITLE_LENGTH = 5
_MIN_PLAN_CONTENT_LENGTH = 20

def validate_submit_plan_args(args):
    _var_var_2 = args.get('title', '')
    _var_var_3 = args.get('content', '')
    if not _var_var_2:
        return 'No title provided'
    if not _var_var_3:
        return 'No content provided'
    if _var_var_2.strip().lower() in _PLACEHOLDER_PATTERNS:
        return 'Plan title appears to be a placeholder. Please provide a real plan title.'
    if _var_var_3.strip().lower() in _PLACEHOLDER_PATTERNS:
        return 'Plan content appears to be a placeholder. Please provide a real plan with actionable steps.'
    if len(_var_var_2.strip()) < _MIN_PLAN_TITLE_LENGTH:
        return f"Plan title is too short (min {_MIN_PLAN_TITLE_LENGTH} chars). Please provide a descriptive title."
    if len(_var_var_3.strip()) < _MIN_PLAN_CONTENT_LENGTH:
        return f"Plan content is too short (min {_MIN_PLAN_CONTENT_LENGTH} chars). Please provide a detailed, actionable plan."