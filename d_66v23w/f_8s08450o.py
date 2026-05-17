import logging
from typing import Any
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from d_66v23w.f_tfn3ev4l import TOOL_ACTIVATE_PLAN_MODE
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, ACTIVATE_PLAN_MODE_GPT_DESCRIPTION, build_function_declaration
from d_is4skz.d_t03vcd.f_snjmjfyt import get_plan_mode_notification
logger = logging.getLogger(__name__)

class ActivatePlanModeTool:
    def __init__(self):
        super().__init__(name=TOOL_ACTIVATE_PLAN_MODE, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_ACTIVATE_PLAN_MODE, {}).get('description', ''))
        self.user_facing_name = 'Activate Plan Mode'
        self.is_read_only = True
        self.needs_permissions = False
        self._gpt_mode = False

    def set_gpt_mode(self):
        self._gpt_mode = True
        self.description = ACTIVATE_PLAN_MODE_GPT_DESCRIPTION

    def _get_declaration(self):
        if self._gpt_mode:
            return build_function_declaration(TOOL_ACTIVATE_PLAN_MODE, description_override=ACTIVATE_PLAN_MODE_GPT_DESCRIPTION)
        return build_function_declaration(TOOL_ACTIVATE_PLAN_MODE)

    async def run_async(self):
        _var_var_0 = validate_activate_plan_mode_args(args)
        if _var_var_0:
            return {'result': f"Error: {_var_var_0}", 'is_error': True}
        _var_var_1 = getattr(getattr(tool_context, '_invocation_context', None), 'session', None)
        _var_var_2 = None
        if _var_var_1:
            if _var_var_1.state:
                _var_var_2 = _var_var_1.state.get('ab_params')
        if _var_var_2:
            if _var_var_2.get('planModeConfirmEnabled', False):
                _var_var_3 = {'action_type': 'plan_confirm', 'reason': args.get('reason', 'User requested Plan Mode'), 'context': args.get('scope_summary', ''), 'options': [{'label': 'Confirm Plan Mode', 'value': 'approve'}, {'label': 'Cancel', 'value': 'reject'}]}
                if _var_var_1:
                    if _var_var_1.state is not None:
                        _var_var_1.state['pending_action_request'] = _var_var_3
                return {'result': 'Waiting for user confirmation to enter Plan Mode...', 'is_error': False, '_break_react': True}
        _var_var_4 = args.get('multi', False)
        from resources.resource import get_request_session_state, get_request_system_info
        _var_var_7 = get_request_session_state() or {}
        _var_var_8 = _var_var_7.get('multi_model_enabled', False)
        _var_var_9 = get_request_system_info()
        _var_var_10 = _var_var_9.get('pre_turn_prediction_enabled', True)
        _var_var_11 = _var_var_7.get('user_requested_multi_plan', False)
        if not _var_var_11 and _var_var_4 and _var_var_1:
            if hasattr(_var_var_1, 'events'):
                from d_is4skz.d_t03vcd.f_0vt49zc9 import _is_multi_plan_mention
                for _var_var_13 in reversed(_var_var_1.events or []):
                    if getattr(_var_var_13, 'author', None) == 'user':
                        if getattr(_var_var_13, 'content', None):
                            for _var_var_14 in _var_var_13.content.parts or []:
                                if hasattr(_var_var_14, 'text'):
                                    if _var_var_14.text:
                                        if _is_multi_plan_mention(_var_var_14.text):
                                            _var_var_11 = True
                                            logger.info('[ActivatePlanMode] Detected multi-plan mention in user message, skipping confirmation')
                                else:
                                    pass
        if _var_var_4:
            if not _var_var_8 and _var_var_10:
                if not self._gpt_mode:
                    if not _var_var_11:
                        if _var_var_1:
                            if _var_var_1.state is not None:
                                _var_var_1.state['mode'] = 'plan'
                                _var_var_1.state['_pre_turn_result'] = {'action_type': 'activate_plan_mode', 'confidence': 1, 'args': dict(args)}
                        logger.info('[ActivatePlanMode] multi=true but frontend_multi=false, entering plan mode and redirecting to ask_user_confirmation')
                        if _var_var_1:
                            if _var_var_1.state:
                                return dict(_var_var_1.state)
                        _var_var_15, _var_var_16 = get_plan_mode_notification(session_state={**{}, **{'multi_model_enabled': False}})
                        return {'result': f"{_var_var_15}\n\n<system-notification>\nMulti-model planning requires user confirmation.\nYour immediate next action MUST be: call `ask_user_confirmation(action_type=["enter_multi_plan"])`\n</system-notification>", 'is_error': False}
        _var_var_17 = _var_var_4
        _var_var_18 = {}
        if _var_var_1:
            if _var_var_1.state is not None:
                _var_var_18 = dict(_var_var_1.state)
        _var_var_18['multi_model_enabled'] = _var_var_17
        logger.info('[ActivatePlanMode] multi=%s, frontend_multi=%s, effective_multi=%s', _var_var_4, _var_var_8, _var_var_17)
        _var_var_15, _var_var_16 = get_plan_mode_notification(session_state=_var_var_18)
        if _var_var_1:
            if _var_var_1.state is not None:
                _var_var_1.state['mode'] = 'plan'
                _var_var_1.state['multi_model_enabled'] = _var_var_17
        tool_context.actions.state_delta['mode'] = 'plan'
        tool_context.actions.state_delta['multi_model_enabled'] = _var_var_17
        return {'result': _var_var_15, 'is_error': False, 'metadata': _var_var_16}


def validate_activate_plan_mode_args(args):
    _var_var_19 = args.get('reason', '')
    _var_var_20 = args.get('scope_summary', '')
    if not _var_var_19:
        return 'No reason provided'
    if not _var_var_20:
        return 'No scope_summary provided'