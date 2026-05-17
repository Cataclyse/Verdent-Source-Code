import logging
from typing import Any, Dict
from google.genai import types
from d_is4skz.d_t03vcd.f_0vt49zc9 import BaseProcessor, ProcessingResult
from d_is4skz.d_t03vcd.f_snjmjfyt import PLAN_MODE_EXIT_NOTIFICATION, get_plan_mode_notification
logger = logging.getLogger(__name__)

class PlanModeProcessor:
    def get_name(self):
        pass

    def get_priority(self):
        pass

    async def process(self, content, context):
        _var_var_0 = context.get('mode', 'normal')
        logger.info(f"PlanModeProcessor: request_mode = {_var_var_0}")
        _var_var_1 = context.get('session_state', {})
        _var_var_2 = _var_var_1.get('mode', 'normal')
        logger.info(f"PlanModeProcessor: current_session_mode = {_var_var_2}")
        _var_var_3 = []
        _var_var_4 = {}
        if _var_var_2 == 'normal':
            if _var_var_0 == 'plan':
                logger.info('Entering plan mode - adding PLAN_MODE_ENTER_NOTIFICATION')
                _var_var_5, _var_var_6 = get_plan_mode_notification(_var_var_1)
                _var_var_3.append(types.Part(text=_var_var_5))
                _var_var_4['mode_transition'] = 'enter_plan'
                _var_var_4.update(_var_var_6)
                logger.info(f"Added {len(_var_var_3)} parts for plan mode entry")
        else:
            if _var_var_2 == 'plan':
                if _var_var_0 == 'normal':
                    logger.info('Exiting plan mode')
                    _var_var_3.append(types.Part(text=PLAN_MODE_EXIT_NOTIFICATION))
                    _var_var_4['mode_transition'] = 'exit_plan'
            else:
                if _var_var_2 == 'plan':
                    if _var_var_0 == 'plan':
                        logger.debug('Continuing in plan mode - reusing PLAN_MODE_ENTER_NOTIFICATION')
                        _var_var_5, _var_var_6 = get_plan_mode_notification(_var_var_1)
                        _var_var_3.append(types.Part(text=_var_var_5))
                        _var_var_4['mode_transition'] = 'continue_plan'
                        _var_var_4.update(_var_var_6)
        if _var_var_0 in ('plan', 'normal'):
            if _var_var_0 != _var_var_2:
                _var_var_1['mode'] = _var_var_0
                logger.info(f"Mode changed from {_var_var_2} to {_var_var_0}")
                from google.adk.events.event_actions import EventActions
                _var_var_4['event_actions'] = EventActions(state_delta={'mode': _var_var_0}, artifact_delta={}, agent_state=None, skip_summarization=None, transfer_to_agent=None, escalate=None, requested_auth_configs={}, requested_tool_confirmations={}, compaction=None, end_of_agent=None, rewind_before_invocation_id=None)
        if _var_var_3:
            return 'before_query'
        return ProcessingResult(processed_content=content, additional_parts=_var_var_3, metadata=_var_var_4, parts_position=None, parts_priority=15)