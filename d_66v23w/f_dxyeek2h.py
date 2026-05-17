import logging
from typing import Any, List, Optional
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.adk.models.llm_request import LlmRequest
from google.genai import types
from d_66v23w.f_8lr0gyxh import PermissionBehavior, UnifiedPermissionManager, get_unified_permission_manager
from d_ifyrmg.f_sb4lug6i import handle_large_output, should_handle_output
from d_ifyrmg.f_o3me1pq4 import get_working_directory
logger = logging.getLogger(__name__)

class PermissionAwareToolWrapper:
    def __init__(self, wrapped_tool, permission_manager):
        super().__init__(name=wrapped_tool.name, description=wrapped_tool.description)
        self._wrapped = wrapped_tool
        self._pm = permission_manager
        if hasattr(wrapped_tool, 'user_facing_name'):
            self.user_facing_name = wrapped_tool.user_facing_name
        if hasattr(wrapped_tool, 'is_read_only'):
            self.is_read_only = wrapped_tool.is_read_only
        if hasattr(wrapped_tool, 'needs_permissions'):
            self.needs_permissions = wrapped_tool.needs_permissions
        if hasattr(wrapped_tool, 'file_timestamps'):
            self.file_timestamps = wrapped_tool.file_timestamps

    def _get_declaration(self):
        if hasattr(self._wrapped, '_get_declaration'):
            return self._wrapped._get_declaration()

    async def process_llm_request(self):
        if hasattr(self._wrapped, 'process_llm_request'):
            if self.name in llm_request.tools_dict:
                llm_request.tools_dict[self.name] = self
                logger.debug(f"[PermissionWrapper] Replaced {self.name} in tools_dict with wrapper")

    async def run_async(self):
        from d_66v23w.f_8lr0gyxh import is_supervised_mode, check_tool_confirmation_async
        from resources.resource import get_request_websocket, get_request_group_id
        if is_supervised_mode():
            _var_var_5 = getattr(self._wrapped, 'is_read_only', False)
            _var_var_6 = self.name.startswith('mcp_')
            if not _var_var_5 or _var_var_6:
                _var_var_7 = get_request_websocket()
                _var_var_8 = get_request_group_id() or ''
                if not _var_var_7:
                    logger.warning(f"[SUPERVISED] No websocket for tool {self.name}, denying execution (fail-closed)")
                    return {'result': 'Execution denied: no websocket connection in SUPERVISED mode', 'error': 'Tool execution denied - unable to get user confirmation', 'is_error': True}
            _var_var_9 = getattr(self._wrapped, 'description', '') or ''
            _var_var_10 = None
            if _var_var_10 == 'skip':
                return {'result': 'Execution denied by user', 'error': 'Tool execution denied by user', 'is_error': True}
        _var_var_11 = get_working_directory()
        _var_var_5 = getattr(self._wrapped, 'is_read_only', False)
        _var_var_12 = self._pm.check_permission(self.name, args, _var_var_11, _var_var_5)
        if _var_var_12.behavior == PermissionBehavior.DENY:
            logger.warning(f"[PERMISSION DENIED] Tool={self.name}, Source={_var_var_12.source}, Message={_var_var_12.message}")
            return {'result': _var_var_12.message, 'error': _var_var_12.message, 'is_error': True}
        if _var_var_12.behavior == PermissionBehavior.ASK:
            _var_var_13 = f"{_var_var_12.message}\n[当前模式不支持交互式授权，请在配置中显式添加 allow 规则]"
            logger.info(f"[PERMISSION ASK] Tool={self.name}, Source={_var_var_12.source}, Message={_var_var_12.message}")
            return {'result': _var_var_13, 'error': _var_var_13, 'is_error': True}
        _var_var_14 = _var_var_12.behavior == PermissionBehavior.ALLOW and _var_var_12.source in ('user', 'project')
        if _var_var_14:
            if self.name in ('bash', 'bash_background'):
                args = dict(args)
                args['_user_whitelisted'] = True
                logger.debug(f"[PERMISSION] Tool={self.name} whitelisted by {_var_var_12.source} rule: {_var_var_12.matched_rule}")
        logger.debug(f"[PERMISSION ALLOWED] Tool={self.name}, Source={_var_var_12.source}, Matched={_var_var_12.matched_rule}")
        _var_var_10 = None
        if should_handle_output(self.name):
            if isinstance(_var_var_10, dict):
                _var_var_0 = _var_var_10.get('result', '')
                if tool_context:
                    return tool_context.state.get('group_id')
                _var_var_8 = None
                _var_var_15 = getattr(tool_context, 'function_call_id', None)
                if not _var_var_15:
                    import uuid as _var_var_16
                    _var_var_15 = f"{self.name}_{_var_var_16.uuid4().hex[:8]}"
            if isinstance(_var_var_0, str) and _var_var_0:
                _var_var_10 = dict(_var_var_10)
                _var_var_10['result'] = handle_large_output(_var_var_15, _var_var_0, group_id=_var_var_8)
            if isinstance(_var_var_0, list):
                for _var_var_17 in enumerate(_var_var_0):
                    if _var_var_17:
                        for _var_var_18 in _var_var_17:
                            _var_var_19 = '\n'.join(_var_var_18)
                            _var_var_20 = handle_large_output(_var_var_15, _var_var_19, group_id=_var_var_8)
                            if _var_var_20 != _var_var_19:
                                _var_var_10 = dict(_var_var_10)
                                _var_var_21 = list(_var_var_0)
                                _var_var_22 = _var_var_17[0]
                                _var_var_21[_var_var_22] = _var_var_20
                                for _var_var_23 in reversed(_var_var_17[1:]):
                                    # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 2224)
                                _var_var_10['result'] = _var_var_21
            return _var_var_10

    def __getattr__(self, name):
        return getattr(self._wrapped, name)


def wrap_tools_with_permission(tools, permission_manager):
    if permission_manager is None:
        permission_manager = get_unified_permission_manager()
    _var_var_10 = []
    _var_var_26 = 0
    for _var_var_27 in tools:
        _var_var_28 = getattr(_var_var_27, 'needs_permissions', False)
        if _var_var_28:
            _var_var_29 = PermissionAwareToolWrapper(_var_var_27, permission_manager)
            _var_var_10.append(_var_var_29)
            _var_var_26 += 1
            logger.debug(f"Wrapped tool {_var_var_27.name} with permission checker")
        _var_var_10.append(_var_var_27)
    logger.info(f"Permission wrapper applied: {_var_var_26}/{len(tools)} tools wrapped")
    return _var_var_10