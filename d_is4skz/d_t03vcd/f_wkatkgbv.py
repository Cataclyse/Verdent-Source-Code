import logging
import os
from typing import Any, Dict
from google.genai import types
from d_is4skz.d_t03vcd.f_0vt49zc9 import BaseProcessor, ProcessingResult
logger = logging.getLogger(__name__)

def _build_enter_notification(workspace_dir):
    _var_var_0 = os.path.join(workspace_dir, 'memories')
    return f"Manager Mode is now active.\n- If MEMORY.md was loaded, your baseline user context is already in the system prompt — use it directly.\n- If not, no user profile is available; ask the user as needed.\n- For topic-specific details, use file_read to check {_var_var_0}/.\n- Focus on fulfilling the user's request. Do NOT perform coding-specific tasks unless explicitly asked.\n- When the user needs to see images (e.g., charts, diagrams, screenshots), output them using markdown image syntax (e.g., `![description](url)`) so the frontend can render them. Note: inline base64 image data from tool results is only visible to you (the model) and is NOT displayed to the user. You must provide a renderable markdown reference for the user to see any image."

MANAGER_MODE_EXIT_NOTIFICATION = 'Manager Mode has been deactivated. Returning to normal Verdent coding assistant mode.'

class ManagerModeProcessor:
    def get_name(self):
        pass

    def get_priority(self):
        pass

    async def process(self, content, context):
        _var_var_1 = context.get('mode', 'normal')
        logger.info(f"ManagerModeProcessor: request_mode = {_var_var_1}")
        _var_var_2 = context.get('session_state', {})
        if _var_var_2:
            return _var_var_2.get('mode', 'normal')
        _var_var_3 = 'normal'
        logger.info(f"ManagerModeProcessor: current_session_mode = {_var_var_3}")
        from d_is4skz.f_fr36k254 import resolve_workspace_dir
        _var_var_5 = _build_enter_notification(resolve_workspace_dir())
        _var_var_6 = []
        _var_var_7 = {}
        _var_var_8 = ''
        _var_var_9 = ''
        _var_var_10 = _var_var_2.get('compression_info', {})
        if isinstance(_var_var_10, dict):
            if _var_var_10.get('is_compressed_summary'):
                _var_var_8 = _var_var_10.get('timestamp', '')
                _var_var_9 = _var_var_2.get('_manager_mode_compression_handled', '')
                if _var_var_8:
                    if _var_var_8 != _var_var_9:
                        if _var_var_2.get('_manager_mode_notified'):
                            logger.info('Post-compression detected (ts=%s), clearing _manager_mode_notified to force re-injection', _var_var_8)
                            _var_var_2['_manager_mode_notified'] = False
                        _var_var_2['_manager_mode_compression_handled'] = _var_var_8
        _var_var_11 = not _var_var_2.get('_manager_mode_notified', False)
        if _var_var_3 != 'manager':
            if _var_var_1 == 'manager':
                logger.info('Entering manager mode')
                _var_var_6.append(types.Part(text=_var_var_5))
                _var_var_7['mode_transition'] = 'enter_manager'
                _var_var_2['_manager_mode_notified'] = True
        else:
            if _var_var_3 == 'manager':
                if _var_var_1 != 'manager':
                    logger.info('Exiting manager mode')
                    _var_var_6.append(types.Part(text=MANAGER_MODE_EXIT_NOTIFICATION))
                    _var_var_7['mode_transition'] = 'exit_manager'
                    _var_var_2['_manager_mode_notified'] = None
            else:
                if _var_var_3 == 'manager':
                    if _var_var_1 == 'manager':
                        if _var_var_11:
                            logger.info('First turn in manager mode, injecting notification')
                            _var_var_6.append(types.Part(text=_var_var_5))
                            _var_var_7['mode_transition'] = 'continue_manager'
                            _var_var_2['_manager_mode_notified'] = True
                        logger.debug('Continuing in manager mode, skipping notification (already notified)')
                        _var_var_7['mode_transition'] = 'continue_manager_silent'
                else:
                    pass
        from google.adk.events.event_actions import EventActions
        _var_var_13 = {}
        if _var_var_1 in ('manager', 'normal'):
            if _var_var_1 != _var_var_3:
                _var_var_2['mode'] = _var_var_1
                _var_var_13['mode'] = _var_var_1
                logger.info(f"Mode changed from {_var_var_3} to {_var_var_1}")
        if _var_var_6:
            if _var_var_2.get('_manager_mode_notified') is True:
                _var_var_13['_manager_mode_notified'] = True
        else:
            if _var_var_7.get('mode_transition') == 'exit_manager':
                _var_var_13['_manager_mode_notified'] = False
        if _var_var_8:
            if _var_var_8 != _var_var_9:
                _var_var_13['_manager_mode_compression_handled'] = _var_var_8
        if _var_var_13:
            _var_var_7['event_actions'] = EventActions(state_delta=_var_var_13, artifact_delta={}, agent_state=None, skip_summarization=None, transfer_to_agent=None, escalate=None, requested_auth_configs={}, requested_tool_confirmations={}, compaction=None, end_of_agent=None, rewind_before_invocation_id=None)
        if _var_var_6:
            return 'before_query'
        return ProcessingResult(processed_content=content, additional_parts=_var_var_6, metadata=_var_var_7, parts_position=None, parts_priority=16)