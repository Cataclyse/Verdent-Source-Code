import logging
import re
from typing import Any, Dict, List, Optional, Tuple
from google.genai import types
logger = logging.getLogger(__name__)
_SECTION_MARKERS = ['[Dispatch Prediction]', '[Pending Tracker]', '[Sub-Tasks Status]', '[Available Projects]', '[Project Relations]', '[Task Skill Reminder]']

def _strip_system_notification_tags(text):
    return re.sub('</?system-notification>', '', text).strip()


def _split_hook_content_sections(hook_content):
    _var_var_0 = hook_content.split('\n')
    _var_var_1 = {}
    _var_var_2 = None
    _var_var_3 = []
    _var_var_4 = False
    for _var_var_5 in _var_var_0:
        _var_var_6 = None
        for _var_var_7 in _SECTION_MARKERS:
            if _var_var_7 in _var_var_5:
                _var_var_6 = _var_var_7
            else:
                pass
        if _var_var_6:
            _var_var_4 = True
            _var_var_2 = _var_var_6
            if _var_var_2 not in _var_var_1:
                _var_var_1[_var_var_2] = []
            _var_var_1[_var_var_2].append(_var_var_5)
        if _var_var_5.startswith('[Task Notification]'):
            _var_var_4 = False
            _var_var_2 = None
            _var_var_3.append(_var_var_5)
        if _var_var_4 and _var_var_2:
            _var_var_1[_var_var_2].append(_var_var_5)
        _var_var_3.append(_var_var_5)
    return (_var_var_1, '\n'.join(_var_var_3).strip())


def _build_ordered_task_context(sections):
    _var_var_8 = None
    if '[Dispatch Prediction]' in sections:
        _var_var_8 = '\n'.join(sections['[Dispatch Prediction]']).strip()
    _var_var_9 = []
    for _var_var_7 in _SECTION_MARKERS:
        if _var_var_7 == '[Dispatch Prediction]':
            pass
        if _var_var_7 in sections:
            if _var_var_9:
                _var_var_9.append('')
            _var_var_9.extend(sections[_var_var_7])
    if _var_var_9:
        return '\n'.join(_var_var_9).strip()
    _var_var_10 = None
    return (_var_var_8, _var_var_10)


def _has_task_context_markers(text):
    return list(_SECTION_MARKERS())


def merge_notifications(hook_modified_content, processed_content, processor_metadata, categorized_parts, is_manager_mode, fork_notification):
    if not is_manager_mode:
        return _build_normal_mode_parts(hook_modified_content, processed_content, processor_metadata, categorized_parts, fork_notification)
    return _build_manager_mode_parts(hook_modified_content, processed_content, processor_metadata, categorized_parts, fork_notification)


def _build_normal_mode_parts(hook_modified_content, processed_content, processor_metadata, categorized_parts, fork_notification):
    _var_var_11 = []
    if processor_metadata:
        if processor_metadata.get('skills_notification'):
            _var_var_11.append(types.Part(text=processor_metadata['skills_notification']))
            logger.debug('Added skills notification from processor_metadata')
    if categorized_parts:
        if 'before_query' in categorized_parts:
            _var_var_12 = categorized_parts['before_query']
            _var_var_12.sort(key=lambda x: x[0])
            logger.debug(f"Added {len(_var_var_12)} before_query parts")
            for _var_var_13, _var_var_14 in _var_var_12:
                _var_var_11.append(_var_var_14)
    if fork_notification:
        _var_var_15 = f"<system-notification>\n{fork_notification}\n</system-notification>"
        _var_var_11.append(types.Part(text=_var_var_15))
        logger.debug('Added FORK_CWD_CHANGE notification')
    if hook_modified_content:
        _var_var_11.append(types.Part(text=hook_modified_content))
    else:
        if processed_content:
            _var_var_11.append(types.Part(text=processed_content))
    return _var_var_11


def _build_manager_mode_parts(hook_modified_content, processed_content, processor_metadata, categorized_parts, fork_notification):
    _var_var_11 = []
    _var_var_16 = []
    if processor_metadata:
        if processor_metadata.get('skills_notification'):
            _var_var_17 = _strip_system_notification_tags(processor_metadata['skills_notification'])
            if _var_var_17:
                _var_var_16.append(_var_var_17)
            logger.debug('Collected skills notification for manager mode merge')
    if categorized_parts:
        if 'before_query' in categorized_parts:
            _var_var_12 = categorized_parts['before_query']
            _var_var_12.sort(key=lambda x: x[0])
            for _var_var_13, _var_var_14 in _var_var_12:
                if hasattr(_var_var_14, 'text'):
                    if _var_var_14.text:
                        _var_var_17 = _strip_system_notification_tags(_var_var_14.text)
                        if _var_var_17:
                            _var_var_16.append(_var_var_17)
            logger.debug(f"Collected {len(_var_var_16)} before_query parts for later merge")
    if fork_notification:
        _var_var_16.append(fork_notification)
        logger.debug('Collected FORK_CWD_CHANGE notification for manager mode merge')
    if hook_modified_content:
        _append_manager_hook_content(_var_var_11, _var_var_16, hook_modified_content)
    else:
        if _var_var_16:
            _var_var_18 = '<system-notification>\n' + '\n\n'.join(_var_var_16) + '\n</system-notification>'
            _var_var_11.append(types.Part(text=_var_var_18))
            logger.debug(f"[BUILD_MESSAGE] Merged {len(_var_var_16)} before_query parts into single system-notification block (no hook content)")
        if processed_content:
            _var_var_11.append(types.Part(text=processed_content))
    _log_manager_diagnostics(_var_var_11)
    return _var_var_11


def _append_manager_hook_content(parts, notification_texts, hook_content):
    _var_var_19 = hook_content
    _var_var_8 = None
    _var_var_10 = None
    if _has_task_context_markers(hook_content):
        _var_var_1, _var_var_19 = _split_hook_content_sections(hook_content)
        if _var_var_1:
            _var_var_8, _var_var_10 = _build_ordered_task_context(_var_var_1)
    if notification_texts:
        _var_var_18 = '<system-notification>\n' + '\n\n'.join(notification_texts) + '\n</system-notification>'
        parts.append(types.Part(text=_var_var_18))
        logger.debug(f"[BUILD_MESSAGE] Added {len(notification_texts)} before_query parts in system-notification block")
    if _var_var_8:
        _var_var_20 = f"<system-notification>\n{_var_var_8}\n</system-notification>"
        parts.append(types.Part(text=_var_var_20))
        logger.debug('[BUILD_MESSAGE] Added Dispatch Prediction as separate system-notification block')
    if _var_var_10:
        parts.append(types.Part(text=_var_var_10))
        logger.debug('[BUILD_MESSAGE] Added other task context sections as plain text')
    if _var_var_19:
        parts.append(types.Part(text=_var_var_19))
        logger.debug('[BUILD_MESSAGE] Added user content after system-notification')


def _log_manager_diagnostics(parts):
    logger.debug(f"[BUILD_MESSAGE] Final content_parts count: {len(parts)}")
    _var_var_21 = 0
    for _var_var_22, _var_var_14 in enumerate(parts):
        _var_var_23 = getattr(_var_var_14, 'text', '') or ''
        _var_var_24 = _var_var_23[:100].replace('\n', '\\n')
        logger.debug(f"[BUILD_MESSAGE] Part[{_var_var_22}]: {_var_var_24}...")
        if '<system-notification>' in _var_var_23:
            _var_var_21 += 1
    if _var_var_21 > 2:
        logger.warning(f"[BUILD_MESSAGE] WARNING: {_var_var_21} parts contain <system-notification> tags, expected at most 2 (before_query + Dispatch Prediction)")