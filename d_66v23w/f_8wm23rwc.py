from typing import Any
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import InstrPrompt
from d_66v23w.f_tfn3ev4l import TOOL_MCP_AUTHORIZATION
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration

class McpAuthorizationTool:
    def __init__(self):
        super().__init__(name=TOOL_MCP_AUTHORIZATION, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_MCP_AUTHORIZATION, {}).get('description', ''))
        self.user_facing_name = 'MCP Authorization Required'
        self.is_read_only = True
        self.needs_permissions = False

    def _get_declaration(self):
        return build_function_declaration(TOOL_MCP_AUTHORIZATION)

    async def run_async(self):
        _var_var_0 = args.get('server_name', '').strip()
        if not _var_var_0:
            return {'result': "Error: Missing required parameter 'server_name'", 'is_error': True}
        return {'result': InstrPrompt.MCP_AUTH_TOOL_RESULT_PROMPT, 'is_error': False, '_break_react': True}