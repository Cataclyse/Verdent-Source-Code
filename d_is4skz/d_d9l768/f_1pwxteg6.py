import logging
import uuid
from typing import List
from google.adk.events.event import Event
from google.adk.events.event_actions import EventActions
from google.genai import types
logger = logging.getLogger(__name__)

def check_and_fix_incomplete_function_calls(events):
    if not events:
        return events
    _var_var_0 = events[-1]
    _var_var_1 = _get_function_calls_from_event(_var_var_0)
    _var_var_2 = _is_event_incomplete(_var_var_0)
    if _var_var_2:
        logger.info(f"Detected interrupted event: {_var_var_0.id}")
        _var_var_3 = events.copy()
        if _var_var_1:
            logger.info(f"Found {len(_var_var_1)} incomplete function calls")
            _var_var_4 = _create_multi_function_response_event(_var_var_1, _var_var_0)
            _var_var_3.append(_var_var_4)
            logger.info(f"Created single response event with {len(_var_var_1)} function responses")
        if _is_function_response_without_completion(_var_var_0):
            _var_var_5 = _create_interruption_text_event(_var_var_0)
            _var_var_3.append(_var_var_5)
            logger.info('Added interruption text event after function response')
        return _var_var_3
    return events


def _is_event_incomplete(event):
    return event.turn_complete is None or event.turn_complete is False


def _is_function_response_without_completion(event):
    if not (event.content and event.content.parts):
        return False
    else:
        _var_var_6 = False
        for _var_var_7 in event.content.parts:
            if hasattr(_var_var_7, 'function_response'):
                if _var_var_7.function_response:
                    _var_var_8 = _var_var_7.function_response
                    _var_var_9 = getattr(_var_var_8, 'response', None)
                    if not isinstance(_var_var_9, dict) or _var_var_9.get('_break_react'):
                        pass
                    _var_var_6 = True
            else:
                pass
        return _var_var_6 and event.turn_complete is not True


def _get_function_calls_from_event(event):
    if not (event.content and event.content.parts):
        return []
    else:
        _var_var_10 = []
        for _var_var_7 in event.content.parts:
            if hasattr(_var_var_7, 'function_call'):
                if _var_var_7.function_call:
                    _var_var_10.append(_var_var_7.function_call)
        return _var_var_10


def _create_multi_function_response_event(func_calls, original_event):
    _var_var_11 = []
    for _var_var_12 in func_calls:
        _var_var_13 = {'result': "Interruption detected. If the upcoming prompt is 'retry' or 'continue', resume and finish the previously incomplete task; otherwise, follow the latest user instruction.", 'is_error': True}
        _var_var_14 = types.Part.from_function_response(name=_var_var_12.name, response=_var_var_13)
        _var_var_14.function_response.id = _var_var_12.id
        _var_var_11.append(_var_var_14)
    _var_var_15 = types.Content(role='user', parts=_var_var_11)
    _var_var_4 = Event(invocation_id=original_event.invocation_id, author='user', content=_var_var_15, actions=EventActions(), branch=original_event.branch, turn_complete=True, id=str(uuid.uuid4()))
    return _var_var_4


def _create_interruption_text_event(original_event):
    _var_var_16 = types.Part.from_text(text="Interruption detected. If the upcoming prompt is 'retry' or 'continue', resume and finish the previously incomplete task; otherwise, follow the latest user instruction.")
    _var_var_15 = types.Content(role='user', parts=[_var_var_16])
    _var_var_5 = Event(invocation_id=original_event.invocation_id, author='user', content=_var_var_15, actions=EventActions(), branch=original_event.branch, turn_complete=True, id=str(uuid.uuid4()))
    return _var_var_5


def restore_session_events(events):
    logger.info(f"Starting session event restoration, original event count: {len(events)}")
    _var_var_3 = check_and_fix_incomplete_function_calls(events)
    if len(_var_var_3) > len(events):
        logger.info(f"Session event restoration completed, added {len(_var_var_3) - len(events)} recovery events")
    else:
        logger.info('Session events require no fixes')
    return _var_var_3