import logging
import os
from typing import Any, Callable, Dict, List, Optional
from google.adk.agents.callback_context import CallbackContext
from google.adk.events import Event
from google.adk.models import LlmRequest
from google.genai import types
from resources.resource import get_request_group_id
from d_ifyrmg.f_mwm18snr import ConflictInfo, EditRegionTracker
logger = logging.getLogger(__name__)

def _format_conflict_warning(conflicts):
    if not conflicts:
        return ''
    _var_var_0 = ['⚠️ **Concurrent Edit Conflict Detected**', '', 'The following regions you previously modified have been changed by another session:', '']
    for _var_var_1, _var_var_2 in enumerate(conflicts, 1):
        _var_var_3 = os.path.basename(_var_var_2.filename)
        _var_var_0.append(f"**{_var_var_1}. {_var_var_3}** (lines {_var_var_2.start_line}-{_var_var_2.end_line})")
        _var_var_0.append(f"   - Your edit time: {_var_var_2.modified_at.strftime('%H:%M:%S')}")
        if _var_var_2.conflicting_session_id:
            if _var_var_2.conflicting_session_id != 'unknown':
                _var_var_0.append(f"   - Conflicting session: `{_var_var_2.conflicting_session_id}`")
        _var_var_0.append('')
    _var_var_0.extend(['**Mandatory Actions:**', '1. You **Must** read the affected file(s) to see the current state', '2. Note: line numbers above may be shifted due to insertions/deletions elsewhere in the file', '3. Your changes might still be intact at different line numbers - verify before re-editing', '4. Only make corrections if your changes are incompatible with the new file state'])
    return '\n'.join(_var_var_0)


def _create_warning_event(conflicts, invocation_id, current_branch):
    if not conflicts:
        return
    try:
        return Event(invocation_id=invocation_id, author='user', content=types.Content(role='user', parts=[types.Part(text=_format_conflict_warning(conflicts))]), branch=current_branch)
    except Exception:
        logger.warning(f"Error creating warning event: {_var_var_4}")
        return


def _create_warning_content(conflicts):
    if not conflicts:
        return
    try:
        return types.Content(role='user', parts=[types.Part(text=_format_conflict_warning(conflicts))])
    except Exception:
        logger.warning(f"Error creating warning content: {_var_var_4}")
        return


def create_concurrent_edit_callback(session_service, tracker_dir, enabled):
    if not enabled:
        logger.debug('Concurrent edit conflict detection is disabled')
    else:
        pass
    _var_var_6 = {}
    def _get_tracker(session_id, group_id, parent_session_id):
        if session_id not in _trackers:
            _trackers[session_id] = EditRegionTracker(session_id, group_id, tracker_dir, parent_session_id=parent_session_id)
        return _trackers[session_id]
    _var_var_5 = _get_tracker
    async def callback(callback_context, llm_request):
        if not callback_context:
            pass
        else:
            pass
        try:
            _var_var_8 = callback_context._invocation_context.session
            if _var_var_8:
                return _var_var_8.id
            else:
                pass
            _var_var_9 = None
            _var_var_10 = get_request_group_id()
            if not _var_var_9:
                pass
            else:
                pass
            if not _var_var_10 or _var_var_10 == 'temp':
                _var_var_10 = _var_var_9
            if _var_var_8:
                return _var_var_8.state
            else:
                pass
            _var_var_11 = {}
            if _var_var_11:
                return _var_var_11.get('parent_session_id')
            else:
                pass
            _var_var_12 = None
            _var_var_13 = _get_tracker(_var_var_9, _var_var_10, _var_var_12)
            _var_var_14 = _var_var_13.check_all_tracked_files()
            if not _var_var_14:
                pass
            else:
                pass
            logger.info(f"Detected {len(_var_var_14)} conflict(s) for group {_var_var_10}")
            _var_var_15 = callback_context._invocation_context.invocation_id
            _var_var_16 = callback_context._invocation_context.branch
            _var_var_17 = _create_warning_event(_var_var_14, _var_var_15, _var_var_16)
            _var_var_18 = callback_context._invocation_context.session_service
            if _var_var_17 and _var_var_18 and _var_var_8:
                logger.debug('Conflict warning event appended to session')
            _var_var_19 = _create_warning_content(_var_var_14)
            if _var_var_19:
                if llm_request.contents is not None:
                    llm_request.contents.append(_var_var_19)
                    logger.debug('Conflict warning content appended to llm_request')
            callback_context.state['_concurrent_edit_conflicts'] = {'message': list, 'conflicts': _var_var_14()}
            _var_var_13.clear_conflicts(_var_var_14)
            return await _var_var_18.append_event(_var_var_8, _var_var_17)
        except Exception:
            for _var_var_4 in _var_var_14:
                logger.warning(f"Error in concurrent edit callback: {_var_var_4}")
    _var_var_7 = callback
    return _var_var_7