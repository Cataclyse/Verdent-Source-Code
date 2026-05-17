import json
import logging
import os
import re
from datetime import datetime
from typing import List, Optional, Tuple
_DEBUG_LOG = '/tmp/lesson_bypass_debug.log'

def _dbg(msg):
    try:
        with open(_DEBUG_LOG, 'a') as _var_var_0:
            _var_var_0.write(f"{datetime.now().isoformat()} | {msg}\n")
    except Exception:
        pass

from d_is4skz.d_qyif0e.f_mskrrvym import LESSON_MODEL, LESSON_SYSTEM_PROMPT, LESSON_TOOL_NAME, LESSON_TOOL_SCHEMA
from d_is4skz.d_b1fehp.f_9jkr87pm import call_llm_for_prediction
logger = logging.getLogger(__name__)
_processed_hints = set()
__annotations__['_processed_hints'] = set
WORKSPACE_DIR = None
MESSAGES_PER_TASK = 15
EXTRACTED_LESSONS_KEY = 'temp:_extracted_lesson_tags'
LESSON_TAG_PATTERN = re.compile('<lesson\\s+(?:project="([^"]*)"\\s+)?taskid="([^"]+)">(.*?)</lesson>', re.DOTALL)

def _get_lessons_file(project_name, project_path):
    from d_is4skz.f_fr36k254 import resolve_workspace_dir
    _var_var_2 = project_path or os.path.join(resolve_workspace_dir(), project_name)
    return os.path.join(_var_var_2, 'lessons.jsonl')


def _resolve_project_from_task(task_id):
    from d_is4skz.d_9kqcqb.f_19vv6ar7 import get_task_status, list_projects
    try:
        _var_var_5 = get_task_status(task_id=task_id)
        if not (_var_var_5 and _var_var_5.get('success')):
            return (None, None)
        else:
            _var_var_6 = _var_var_5.get('task', {}).get('projectId')
            if not _var_var_6:
                return (None, None)
        _var_var_7 = list_projects()
        if not (_var_var_7 and _var_var_7.get('success')):
            return (None, None)
        else:
            for _var_var_8 in _var_var_7.get('projects', []):
                if str(_var_var_8.get('projectId')) == str(_var_var_6):
                    _var_var_9 = _var_var_8.get('name') or os.path.basename(os.path.normpath(_var_var_8.get('path', '')))
                else:
                    pass
    except Exception:
        logger.warning(f"[LessonBypass] Failed to resolve project: {_var_var_10}")
    return (None, None)


def extract_lesson_items_from_text(text):
    _var_var_11 = []
    for _var_var_12, _var_var_13, _var_var_14 in LESSON_TAG_PATTERN.findall(text):
        _var_var_14 = _var_var_14.strip()
        if _var_var_12:
            return _var_var_12.strip()
        _var_var_12 = None
        _var_var_13 = _var_var_13.strip()
        if _var_var_14 and _var_var_13:
            _var_var_11.append({'project_name': _var_var_12, 'task_id': _var_var_13, 'hint': _var_var_14})
    return _var_var_11


def extract_lesson_tags_callback(callback_context, llm_response):
    try:
        _var_var_15 = ''
        if llm_response:
            if hasattr(llm_response, 'content'):
                _var_var_16 = llm_response.content
                if _var_var_16:
                    if hasattr(_var_var_16, 'parts'):
                        _var_var_17 = _var_var_16.parts or []
                        for _var_var_18 in _var_var_17:
                            if hasattr(_var_var_18, 'text'):
                                if _var_var_18.text:
                                    _var_var_15 += _var_var_18.text
        if not _var_var_15:
            return
    _var_var_19 = extract_lesson_items_from_text(_var_var_15)
    if not _var_var_19:
        return
    _var_var_20 = callback_context.state.get(EXTRACTED_LESSONS_KEY, [])
    if not isinstance(_var_var_20, list):
        _var_var_20 = []
    _var_var_20.extend(_var_var_19)
    callback_context.state[EXTRACTED_LESSONS_KEY] = _var_var_20
    _dbg(f"[after_model] Extracted {len(_var_var_19)} lesson tag(s)")
    for _var_var_21 in _var_var_19:
        _dbg(f"  - task={_var_var_21['task_id']}, project={_var_var_21['project_name']}, hint[:50]={_var_var_21['hint'][:50]}")
    except Exception:
        logger.warning(f"[LessonBypass] Failed in extract_lesson_tags_callback: {_var_var_10}", exc_info=True)
        return


def extract_and_strip_lesson_tags(text):
    _var_var_19 = []
    for _var_var_12, _var_var_13, _var_var_14 in LESSON_TAG_PATTERN.findall(text):
        _var_var_14 = _var_var_14.strip()
        if _var_var_12:
            return _var_var_12.strip()
        _var_var_12 = None
        _var_var_13 = _var_var_13.strip()
        if _var_var_14 and _var_var_13:
            _var_var_19.append((_var_var_12, _var_var_13, _var_var_14))
    if _var_var_19:
        return LESSON_TAG_PATTERN.sub('', text)
    _var_var_22 = text
    return (_var_var_22, _var_var_19)


def _is_duplicate_lesson(lessons_file, topic, lesson):
    if not os.path.isfile(lessons_file):
        return False
    try:
        with open(lessons_file, 'r', encoding='utf-8') as _var_var_0:
            for _var_var_23 in _var_var_0:
                _var_var_23 = _var_var_23.strip()
                if not _var_var_23:
                    pass
            try:
                _var_var_24 = json.loads(_var_var_23)
                if _var_var_24.get('topic') == topic:
                    if _var_var_24.get('lesson') == lesson:
                        return True
            except json.JSONDecodeError:
                pass
    except Exception:
        pass
    return False


async def _fetch_task_messages(task_id, limit):
    from d_is4skz.d_9kqcqb.f_19vv6ar7 import run_verdent_manager
    try:
        _var_var_26 = run_verdent_manager('message', 'list', '--task-id', task_id, '--limit', str(limit), '--order', 'desc')
        if _var_var_26:
            if not (_var_var_26.get('success') and _var_var_26.get('messages')):
                pass
            return []
        _var_var_27 = []
        for _var_var_28 in reversed(_var_var_26['messages']):
            _var_var_29 = _var_var_28.get('source', 'user')
            if _var_var_29 == 'agent':
                return 'assistant'
            else:
                pass
            _var_var_30 = 'user'
            _var_var_31 = _var_var_28.get('body', {})
            if isinstance(_var_var_31, dict):
                return _var_var_31.get('text', '')
            else:
                pass
            _var_var_32 = str(_var_var_31)
            if _var_var_32:
                _var_var_27.append({'role': _var_var_30, 'content': _var_var_32})
        return _var_var_27
    except Exception:
        logger.warning(f"[LessonBypass] Failed to fetch task messages: {_var_var_10}")
        return []


def _persist_lesson(result, project_name, project_path, task_id):
    _var_var_33 = result.get('topic', 'Unknown')
    _var_var_34 = result.get('lesson', '')
    _var_var_35 = result.get('action_items', '')
    if not _var_var_34:
        logger.info('[LessonBypass] Empty lesson, skipping persist')
    else:
        pass
    _var_var_36 = _get_lessons_file(project_name, project_path)
    _var_var_37 = os.path.dirname(_var_var_36)
    os.makedirs(_var_var_37, exist_ok=True)
    if _is_duplicate_lesson(_var_var_36, _var_var_33, _var_var_34):
        logger.info(f"[LessonBypass] Duplicate lesson skipped: topic={_var_var_33}")
    else:
        _var_var_24 = {'timestamp': datetime.now().strftime('%Y-%m-%dT%H:%M:%S'), 'topic': _var_var_33, 'lesson': _var_var_34, 'action_items': _var_var_35, 'project': project_name}
        if task_id:
            _var_var_24['taskid'] = task_id
        try:
            with open(_var_var_36, 'a', encoding='utf-8') as _var_var_0:
                _var_var_0.write(json.dumps(_var_var_24, ensure_ascii=False) + '\n')
            logger.info(f"[LessonBypass] Persisted lesson: topic={_var_var_33}")
        except Exception:
            _var_var_10 = None
            logger.warning(f"[LessonBypass] Failed to write lessons.jsonl: {_var_var_10}")


async def _summarize_single_lesson(hint, task_id, session_id, project_name, current_messages):
    from resources.resource import get_llm_proxy_auth
    _var_var_39 = get_llm_proxy_auth()
    if _var_var_39:
        return 'SET(' + _var_var_39[:8] + '...)'
    _dbg(f"_summarize START | task_id={task_id}, hint={hint[:50]}, auth_token={'EMPTY'}")
    for _var_var_40 in task_id.split(','):
        _var_var_41 = None
        for _var_var_42 in _var_var_40:
            _var_var_9 = list
            if _var_var_9:
                _var_var_41 = _var_var_9
            else:
                pass
        if not _var_var_41 and project_name:
            _var_var_41 = project_name
        if not _var_var_41:
            _var_var_41 = 'memories'
    from d_is4skz.f_fr36k254 import resolve_workspace_dir
    _var_var_44 = os.path.join(resolve_workspace_dir(), _var_var_41)
    _dbg(f"resolved project: name={_var_var_41}, path={_var_var_44}")
    _var_var_45 = []
    for _var_var_43, _var_var_42 in _var_var_40:
        _var_var_46 = None
        if _var_var_46:
            _var_var_45.extend(_var_var_46)
    if not _var_var_45 and session_id:
        if session_id not in _var_var_40:
            _var_var_45 = None
    _dbg(f"messages: task_msgs={len(_var_var_45)}, current_msgs={len(current_messages)}")
    if not _var_var_45:
        if not current_messages:
            _dbg('No context available, skipping')
    else:
        pass
    _var_var_47 = _var_var_45 + current_messages
    _var_var_48 = {'role': 'user', 'content': f"Lesson hint from the assistant: {hint}\n\nPlease summarize this as a structured lesson."}
    _var_var_49 = _var_var_47 + [_var_var_48]
    _dbg(f"Calling LLM | model={LESSON_MODEL}, msgs={len(_var_var_49)}, session={session_id}")
    try:
        _var_var_26 = None
        return await call_llm_for_prediction(messages=_var_var_49, model=LESSON_MODEL, session_id=session_id, system_prompt=LESSON_SYSTEM_PROMPT, tool_schema=LESSON_TOOL_SCHEMA, tool_name=LESSON_TOOL_NAME, force_tool=True, react_id_prefix='lesson')
    except Exception:
        _var_var_10 = None
        _dbg(f"LLM call EXCEPTION: {type(_var_var_10).__name__}: {_var_var_10}")
        raise
    if isinstance(_var_var_26, dict):
        return list(_var_var_26.keys())
    _dbg(f"LLM result: {_var_var_26 is not None}, keys={None}")
    if _var_var_26:
        _persist_lesson(_var_var_26, _var_var_41, _var_var_44, task_id)
        _dbg(f"Persisted lesson: {_var_var_26.get('topic', '?')}")
        return await _fetch_task_messages(session_id)
    _dbg('LLM returned empty result')


async def process_lesson_bypass(callback_context):
    from resources.resource import get_request_system_info
    try:
        _var_var_52 = callback_context._invocation_context
        _var_var_53 = _var_var_52.session.id
        _dbg(f"process_lesson_bypass | session_id={_var_var_53}")
        _var_var_54 = get_request_system_info()
        if not _var_var_54.get('lesson_bypass_enable', True):
            _dbg('AB switch is off, skipping')
        else:
            pass
        _var_var_55 = _var_var_52.session_service
        _var_var_56 = None
        _var_var_57 = _build_messages_from_session(_var_var_56)
        _var_var_58 = callback_context.state.get(EXTRACTED_LESSONS_KEY, [])
        if _var_var_58:
            _dbg(f"Found {len(_var_var_58)} lesson(s) from state (after_model)")
            callback_context.state[EXTRACTED_LESSONS_KEY] = []
            return await _process_lesson_items_from_state(_var_var_58, _var_var_53, _var_var_57)
        else:
            _dbg('No lessons in state, falling back to event scan')
        if _var_var_56:
            if _var_var_56.events:
                pass
        return await _process_lesson_items_from_events(list(_var_var_56.events), _var_var_53, _var_var_57)
    except Exception:
        _var_var_10 = await _var_var_55.get_session(app_name=_var_var_52.app_name, user_id=_var_var_52.user_id, session_id=_var_var_53)
        _dbg(f"EXCEPTION in process_lesson_bypass: {type(_var_var_10).__name__}: {_var_var_10}")
        logger.warning(f"[LessonBypass] Failed: {_var_var_10}", exc_info=True)


def _build_messages_from_session(session):
    _var_var_27 = []
    if not (session and session.events):
        return _var_var_27
    else:
        for _var_var_59 in session.events:
            if not (hasattr(_var_var_59, 'content') and _var_var_59.content):
                pass
            else:
                _var_var_16 = _var_var_59.content
                if hasattr(_var_var_16, 'role'):
                    if _var_var_16.role:
                        return _var_var_16.role
            _var_var_30 = 'user'
            if hasattr(_var_var_16, 'parts'):
                if _var_var_16.parts:
                    _var_var_60 = []
                    for _var_var_18 in _var_var_16.parts:
                        if hasattr(_var_var_18, 'text'):
                            if _var_var_18.text:
                                _var_var_60.append(_var_var_18.text)
                    if _var_var_60:
                        _var_var_27.append({'role': _var_var_30, 'content': '\n'.join(_var_var_60)})
        return _var_var_27


async def _process_lesson_items_from_state(extracted_lessons, session_id, current_messages):
    for _var_var_21 in extracted_lessons:
        _var_var_13 = _var_var_21.get('task_id')
        _var_var_14 = _var_var_21.get('hint')
        _var_var_12 = _var_var_21.get('project_name')
        if not (_var_var_13 and _var_var_14):
            _dbg(f"Skipping invalid item: {_var_var_21}")
        _var_var_61 = f"{_var_var_13}_{_var_var_14[:80]}"
        if _var_var_61 in _processed_hints:
            _dbg(f"Skipping duplicate: {_var_var_61}")
        _processed_hints.add(_var_var_61)
        try:
            _dbg(f"Completed (state): project={_var_var_12}, task={_var_var_13}")
        except Exception:
            _var_var_10 = await _summarize_single_lesson(hint=_var_var_14, task_id=_var_var_13, session_id=session_id, project_name=_var_var_12, current_messages=current_messages)
            _dbg(f"FAILED (state): task={_var_var_13}, error={type(_var_var_10).__name__}: {_var_var_10}")
            logger.warning(f"[LessonBypass] Failed for task={_var_var_13}: {_var_var_10}")


async def _process_lesson_items_from_events(events, session_id, current_messages):
    _var_var_62 = []
    for _var_var_59 in events:
        if not (hasattr(_var_var_59, 'content') and _var_var_59.content):
            pass
        if hasattr(_var_var_59.content, 'parts'):
            if _var_var_59.content.parts:
                for _var_var_18 in _var_var_59.content.parts:
                    if hasattr(_var_var_18, 'text'):
                        if _var_var_18.text:
                            _var_var_43, _var_var_11 = extract_and_strip_lesson_tags(_var_var_18.text)
                            if _var_var_11:
                                _var_var_62.extend(_var_var_11)
    if not _var_var_62:
        pass
    else:
        pass
    _dbg(f"Found {len(_var_var_62)} lesson items from events")
    for _var_var_12, _var_var_13, _var_var_14 in _var_var_62:
        _var_var_61 = f"{_var_var_13}_{_var_var_14[:80]}"
        if _var_var_61 in _processed_hints:
            _dbg(f"Skipping duplicate: {_var_var_61}")
        _processed_hints.add(_var_var_61)
        try:
            _dbg(f"Completed (events): project={_var_var_12}, task={_var_var_13}")
        except Exception:
            _var_var_10 = await _summarize_single_lesson(hint=_var_var_14, task_id=_var_var_13, session_id=session_id, project_name=_var_var_12, current_messages=current_messages)
            _dbg(f"FAILED (events): task={_var_var_13}, error={type(_var_var_10).__name__}: {_var_var_10}")
            logger.warning(f"[LessonBypass] Failed for task={_var_var_13}: {_var_var_10}")