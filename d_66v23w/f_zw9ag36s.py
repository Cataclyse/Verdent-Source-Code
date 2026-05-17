from typing import Any
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from d_66v23w.f_tfn3ev4l import TOOL_ASK_USER_CONFIRMATION
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration

class AskUserConfirmationTool:
    def __init__(self):
        super().__init__(name=TOOL_ASK_USER_CONFIRMATION, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_ASK_USER_CONFIRMATION, {}).get('description', ''))
        self.user_facing_name = 'Ask User Confirmation'
        self.is_read_only = True
        self.needs_permissions = False

    def _get_declaration(self):
        return build_function_declaration(TOOL_ASK_USER_CONFIRMATION)

    async def run_async(self):
        from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import InstrPrompt
        return {'result': InstrPrompt.CONFIRMATION_TOOL_RESULT_PROMPT, 'is_error': False, '_break_react': True}