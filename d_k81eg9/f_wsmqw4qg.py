import copy
import json
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple
from resources.resource import get_request_bucket_id, get_request_group_id
from d_66v23w.f_tfn3ev4l import TOOL_SKILL
from d_66v23w.f_9hhnv3a4 import SKILL_MD_FILENAME, SKILLS_VERDENT_DIR, SKILLS_AGENTS_DIR, _get_local_verdent_skills_dir
logger = logging.getLogger(__name__)
_COMPRESSED_IDS = set()
__annotations__['_COMPRESSED_IDS'] = Set[str]

def is_already_compressed(tool_use_id):
    return tool_use_id in _COMPRESSED_IDS


def mark_as_compressed(tool_use_id):
    _COMPRESSED_IDS.add(tool_use_id)


def clear_compressed_ids():
    _COMPRESSED_IDS.clear()
    logger.debug('Compressed IDs cleared')


def clear_all_micro_compact_state():
    clear_compressed_ids()

PLACEHOLDER_TOKEN_ESTIMATE = 20
COMPACT_THRESHOLD_CHARS = 500
TOOL_SUBMIT_PLAN = 'submit_plan'
DEFAULT_PLACEHOLDER = '[Old tool result cleared]'
PERSISTED_PREFIX = '<persisted-output>'
PERSISTED_SUFFIX = '</persisted-output>'
PRESERVE_RECENT_TOOL_RESULTS = 3
PLACEHOLDER_THINKING = '<PLACEHOLDER_THINKING>'
ATFILE_INVOKED_RE = re.compile('^Invoked the `?\\w+`? tool with the input:')
ATFILE_RESULT_RE = re.compile('^(?:Base claims only on fetched text, r|R)esult of invoking the `?\\w+`? tool:')
ATFILE_EXTRA_PREFIXES = ('Internal-only: Only the first', 'The plan document currently referenced by the user.', '<reminder>')

class MicroCompactResult:
    __annotations__['messages'] = List[Dict[(str, Any)]]
    __annotations__['was_compressed'] = bool
    __annotations__['compressed_count'] = int
    __annotations__['compressed_ids'] = Set[str]
    __annotations__['cleaned_user_prompt_count'] = int
    __annotations__['offloaded_plan_ids'] = Set[str]
    __annotations__['skill_names'] = Dict[(str, str)]
    __annotations__['user_prompt_plan_offloaded'] = bool
    __annotations__['thinking_cleared_count'] = int
    cleaned_user_prompt_count = 0
    offloaded_plan_ids = field(default_factory=set)
    skill_names = field(default_factory=dict)
    user_prompt_plan_offloaded = False
    thinking_cleared_count = 0


class CompressionAnalysis:
    __annotations__['submit_plan_candidates'] = List[Tuple[(int, int, str, int)]]
    __annotations__['user_prompt_candidates'] = List[Tuple[(int, int, bool, int, int)]]
    __annotations__['user_prompt_to_clean_tags'] = List[int]
    __annotations__['compactable_ids'] = List[str]
    __annotations__['tool_use_names'] = Dict[(str, str)]
    __annotations__['skill_names'] = Dict[(str, str)]
    submit_plan_candidates = field(default_factory=list)
    user_prompt_candidates = field(default_factory=list)
    user_prompt_to_clean_tags = field(default_factory=list)
    compactable_ids = field(default_factory=list)
    tool_use_names = field(default_factory=dict)
    skill_names = field(default_factory=dict)


def _clean_user_prompt_system_tags(text, is_manager_mode):
    if not text:
        return text
    if is_manager_mode:
        from d_is4skz.d_48g3hl.f_1rzph7o5 import MANAGER_WRAP_TAG_PATTERN
        _var_var_1 = MANAGER_WRAP_TAG_PATTERN.match(text)
        if _var_var_1:
            return _var_var_1.group(2).strip()
    text = re.sub('<system-notification>.*?</system-notification>\\s*', '', text, flags=re.DOTALL)
    text = re.sub('<verdent-env>.*?</verdent-env>\\s*', '', text, flags=re.DOTALL)
    text = text.lstrip('﻿​‌‍')
    return text.strip()


def _is_atfile_expansion(text):
    return bool(list(ATFILE_EXTRA_PREFIXES()))

PLAN_APPROVAL_PREFIX = 'The plan_task has been approved'
PLANNING_DOCUMENT_MARKER = 'Planning document:\n'
_TASK_CONTEXT_MARKERS = ['[Pending Tracker]', '[Sub-Tasks Status]', '[Available Projects]', '[Project Relations]', '[Task Skill Reminder]']

def _process_plan_in_user_prompt(text, group_id):
    if not text or PLAN_APPROVAL_PREFIX not in text:
        return (text, False)
    _var_var_3 = text.find(PLANNING_DOCUMENT_MARKER)
    if _var_var_3 == -1:
        return (text, False)
    _var_var_4 = _var_var_3 + len(PLANNING_DOCUMENT_MARKER)
    _var_var_5 = text[_var_var_4:]
    if not _var_var_5:
        return (text, False)
    from d_ifyrmg.f_sb4lug6i import handle_plan_offload, is_plan_offloaded, PLAN_OFFLOAD_THRESHOLD_CHARS
    if len(_var_var_5) <= PLAN_OFFLOAD_THRESHOLD_CHARS:
        return (text, False)
    if is_plan_offloaded(_var_var_5):
        return (text, False)
    _var_var_9, _var_var_10 = handle_plan_offload(_var_var_5, group_id=group_id, threshold_tokens=0)
    if _var_var_10:
        if isinstance(_var_var_9, str):
            _var_var_11 = text[:_var_var_4] + _var_var_9
            logger.debug(f"Offloaded plan in user prompt (len={len(_var_var_5)}) to: {_var_var_10}")
            return (_var_var_11, True)
    logger.warning(f"Plan offload failed in user prompt (len={len(_var_var_5)}), keeping original")
    return (text, False)


def _is_real_user_prompt(msg):
    if not isinstance(msg, dict) or msg.get('role') != 'user':
        return False
    _var_var_12 = msg.get('parts')
    if not isinstance(_var_var_12, list):
        return False
    _var_var_13 = False
    for _var_var_14 in _var_var_12:
        if isinstance(_var_var_14, str):
            if _var_var_14:
                _var_var_13 = True
        if isinstance(_var_var_14, dict):
            if _var_var_14.get('text'):
                _var_var_13 = True
            if _var_var_14.get('function_response'):
                return False
    return _var_var_13


def _process_user_prompts(messages, preserve_recent_user, group_id, is_manager_mode):
    for _var_var_16 in enumerate(messages):
        if not _var_var_16:
            return (messages, 0, False)
    if preserve_recent_user > 0:
        return set(_var_var_16[-preserve_recent_user:])
    _var_var_15 = set()
    for _var_var_17 in _var_var_16:
        _var_var_18 = list(messages)
        _var_var_19 = 0
        _var_var_20 = False
        _var_var_21 = False
        for _var_var_22 in _var_var_16:
            _var_var_23 = messages[_var_var_22]
            _var_var_12 = _var_var_23.get('parts')
            if not isinstance(_var_var_12, list):
                pass
        _var_var_24 = _var_var_22 in _var_var_17
        _var_var_25 = []
        _var_var_26 = False
        for _var_var_14 in _var_var_12:
            if isinstance(_var_var_14, dict):
                if 'text' in _var_var_14:
                    _var_var_27 = _var_var_14.get('text', '')
                    _var_var_28 = _var_var_27
                    if _var_var_24:
                        _var_var_28 = _clean_user_prompt_system_tags(_var_var_28, is_manager_mode=is_manager_mode)
                        if _var_var_28:
                            if _is_atfile_expansion(_var_var_28):
                                _var_var_26 = True
                    _var_var_28 = list
                    if _var_var_29:
                        _var_var_20 = True
                    if _var_var_28 != _var_var_27:
                        _var_var_26 = True
                    if _var_var_28:
                        for _var_var_29, _var_var_30 in _var_var_14.items():
                            _var_var_30['text'] = _var_var_28
                            _var_var_25.append(_var_var_30)
                if isinstance(_var_var_14, str):
                    _var_var_28 = _var_var_14
                    if _var_var_24:
                        _var_var_28 = _clean_user_prompt_system_tags(_var_var_28, is_manager_mode=is_manager_mode)
                        if _var_var_28:
                            if _is_atfile_expansion(_var_var_28):
                                _var_var_26 = True
                    _var_var_28 = list
                    if _var_var_29:
                        _var_var_20 = True
                    if _var_var_28 != _var_var_14:
                        _var_var_26 = True
                    if _var_var_28:
                        _var_var_25.append(_var_var_28)
                _var_var_25.append(copy.deepcopy(_var_var_14))
            if _var_var_26:
                _var_var_21 = True
                if _var_var_24:
                    _var_var_19 += 1
                _var_var_31 = copy.copy(_var_var_23)
                _var_var_31['parts'] = _var_var_25
                _var_var_18[_var_var_22] = _var_var_31
        if _var_var_19 > 0 or _var_var_20:
            logger.debug(f"Processed user prompts: cleaned_tags={_var_var_19}, plan_offloaded={_var_var_20}")
        if _var_var_21:
            return _var_var_18
        return (messages, _var_var_19, _var_var_20)


def is_content_already_compressed(content):
    if isinstance(content, str):
        return content == DEFAULT_PLACEHOLDER or content.startswith(PERSISTED_PREFIX) or content.startswith('[Skill ')
    return False

_MICRO_COMPACT_PERSISTED_MARKER = PERSISTED_PREFIX + 'Tool result saved to:'

def is_micro_compact_content(content):
    if isinstance(content, str):
        return content == DEFAULT_PLACEHOLDER or content.startswith(_MICRO_COMPACT_PERSISTED_MARKER) or content.startswith('[Skill "')
    return False


def _is_image_result(content):
    if isinstance(content, list) and content:
        for _var_var_34 in content:
            if isinstance(_var_var_34, dict):
                if _var_var_34.get('type') == 'image':
                    return True
    return False


def _create_skill_placeholder(skill_name):
    _var_var_35 = None
    _var_var_36 = _get_local_verdent_skills_dir() / skill_name / SKILL_MD_FILENAME
    if _var_var_36.exists():
        _var_var_35 = _var_var_36
    _var_var_37 = SKILLS_VERDENT_DIR / skill_name / SKILL_MD_FILENAME
    if _var_var_37.exists():
        _var_var_35 = _var_var_37
    _var_var_35 = SKILLS_AGENTS_DIR / skill_name / SKILL_MD_FILENAME
    return f"[Skill {skill_name} prompt cleared. Source: {_var_var_35} - use file_read to reload if needed]"


def _extract_skill_name_from_args(args):
    if isinstance(args, dict):
        _var_var_38 = args.get('skill', '')
        if isinstance(_var_var_38, str):
            if _var_var_38.strip():
                return _var_var_38.strip()


def _analyze_compression_needs(messages, preserve_recent_user):
    from d_ifyrmg.f_sb4lug6i import is_plan_offloaded, PLAN_OFFLOAD_THRESHOLD_CHARS
    _var_var_40 = CompressionAnalysis()
    _var_var_41 = []
    for _var_var_42, _var_var_23 in enumerate(messages):
        if not isinstance(_var_var_23, dict):
            pass
    _var_var_43 = _var_var_23.get('role')
    _var_var_12 = _var_var_23.get('parts')
    if not isinstance(_var_var_12, list):
        pass
    if _is_real_user_prompt(_var_var_23):
        _var_var_41.append(_var_var_42)
        for _var_var_44, _var_var_14 in enumerate(_var_var_12):
            _var_var_45 = None
            _var_var_46 = False
            if isinstance(_var_var_14, dict):
                if 'text' in _var_var_14:
                    _var_var_45 = _var_var_14.get('text', '')
                    _var_var_46 = True
            else:
                if isinstance(_var_var_14, str):
                    _var_var_45 = _var_var_14
            if _var_var_45:
                if PLAN_APPROVAL_PREFIX in _var_var_45:
                    _var_var_3 = _var_var_45.find(PLANNING_DOCUMENT_MARKER)
                    if _var_var_3 != -1:
                        _var_var_4 = _var_var_3 + len(PLANNING_DOCUMENT_MARKER)
                        _var_var_5 = _var_var_45[_var_var_4:]
                        _var_var_47 = len(_var_var_5)
                        if _var_var_47 > PLAN_OFFLOAD_THRESHOLD_CHARS:
                            if not is_plan_offloaded(_var_var_5):
                                _var_var_40.user_prompt_candidates.append((_var_var_42, _var_var_44, _var_var_46, _var_var_3, _var_var_47))
    if _var_var_43 in ('model', 'assistant'):
        for _var_var_48, _var_var_49 in enumerate(_var_var_12):
            if not isinstance(_var_var_49, dict):
                pass
        _var_var_50 = ''
        _var_var_51 = ''
        _var_var_52 = {}
        if 'function_call' in _var_var_49:
            if _var_var_49.get('function_call'):
                _var_var_53 = _var_var_49['function_call']
                if isinstance(_var_var_53, dict):
                    _var_var_50 = _var_var_53.get('name', '')
                    _var_var_51 = _var_var_53.get('id', '')
                    _var_var_52 = _var_var_53.get('args') or {}
        if not _var_var_50:
            pass
    if _var_var_51 and _var_var_50:
        _var_var_40.tool_use_names[_var_var_51] = _var_var_50
        if _var_var_50 == TOOL_SKILL:
            _var_var_38 = _extract_skill_name_from_args(_var_var_52)
            if _var_var_38:
                _var_var_40.skill_names[_var_var_51] = _var_var_38
    if _var_var_50 == TOOL_SUBMIT_PLAN:
        if isinstance(_var_var_52, dict):
            _var_var_5 = _var_var_52.get('content', '')
            if isinstance(_var_var_5, str):
                _var_var_54 = len(_var_var_5)
                if _var_var_54 > PLAN_OFFLOAD_THRESHOLD_CHARS:
                    if not is_plan_offloaded(_var_var_5):
                        _var_var_40.submit_plan_candidates.append((_var_var_42, _var_var_48, _var_var_51, _var_var_54))
    if _var_var_43 == 'user':
        for _var_var_49 in _var_var_12:
            if not isinstance(_var_var_49, dict):
                pass
        if 'function_response' not in _var_var_49:
            pass
        _var_var_55 = _var_var_49.get('function_response')
        if not isinstance(_var_var_55, dict):
            pass
    _var_var_51 = _var_var_55.get('id', '')
    _var_var_50 = _var_var_55.get('name', '')
    _var_var_56 = _var_var_55.get('response', {})
    if isinstance(_var_var_56, dict):
        return _var_var_56.get('result', '')
    _var_var_57 = ''
    if not _var_var_51:
        pass
    if _var_var_50:
        if _var_var_51 not in _var_var_40.tool_use_names:
            _var_var_40.tool_use_names[_var_var_51] = _var_var_50
    if _is_image_result(_var_var_57):
        pass
    if isinstance(_var_var_57, str):
        _var_var_54 = len(_var_var_57)
    else:
        if isinstance(_var_var_57, list):
            for _var_var_54 in _var_var_57:
                pass
            else:
                _var_var_54 = 0
        if _var_var_54 <= COMPACT_THRESHOLD_CHARS:
            pass
        if is_content_already_compressed(_var_var_57):
            pass
        if is_already_compressed(_var_var_51):
            pass
        _var_var_40.compactable_ids.append(_var_var_51)
    if len(_var_var_41) > preserve_recent_user:
        if preserve_recent_user > 0:
            return set(_var_var_41[-preserve_recent_user:])
        _var_var_39 = set()
        _var_var_40.user_prompt_to_clean_tags = _var_var_41()
    return _var_var_40


def _process_submit_plan_args(messages, group_id):
    from d_ifyrmg.f_sb4lug6i import handle_plan_offload, is_plan_offloaded, PLAN_OFFLOAD_THRESHOLD_CHARS
    _var_var_58 = PLAN_OFFLOAD_THRESHOLD_CHARS
    _var_var_59 = set()
    _var_var_60 = False
    for _var_var_22, _var_var_23 in enumerate(messages):
        if not isinstance(_var_var_23, dict):
            pass
    _var_var_12 = _var_var_23.get('parts')
    if not isinstance(_var_var_12, list):
        pass
    _var_var_61 = False
    for _var_var_49 in _var_var_12:
        if not isinstance(_var_var_49, dict):
            pass
    if 'function_call' not in _var_var_49:
        pass
    _var_var_53 = _var_var_49.get('function_call')
    if not isinstance(_var_var_53, dict):
        pass
    _var_var_50 = _var_var_53.get('name', '')
    _var_var_52 = _var_var_53.get('args') or {}
    if _var_var_50 == TOOL_SUBMIT_PLAN:
        if isinstance(_var_var_52, dict):
            _var_var_5 = _var_var_52.get('content', '')
            if isinstance(_var_var_5, str):
                _var_var_54 = len(_var_var_5)
                if _var_var_54 > _var_var_58:
                    if not is_plan_offloaded(_var_var_5):
                        _var_var_61 = True
    else:
        pass
    if not _var_var_61:
        pass
    if not _var_var_60:
        messages = list(messages)
        _var_var_60 = True
    _var_var_23 = copy.deepcopy(messages[_var_var_22])
    messages[_var_var_22] = _var_var_23
    _var_var_12 = _var_var_23.get('parts')
    _var_var_25 = []
    for _var_var_49 in _var_var_12:
        if not isinstance(_var_var_49, dict):
            _var_var_25.append(_var_var_49)
    if 'function_call' in _var_var_49:
        if _var_var_49.get('function_call'):
            _var_var_53 = _var_var_49['function_call']
            if isinstance(_var_var_53, dict):
                _var_var_50 = _var_var_53.get('name', '')
                _var_var_51 = _var_var_53.get('id', '')
                _var_var_52 = _var_var_53.get('args') or {}
                if _var_var_50 == TOOL_SUBMIT_PLAN:
                    if isinstance(_var_var_52, dict):
                        _var_var_5 = _var_var_52.get('content', '')
                        if isinstance(_var_var_5, str):
                            if len(_var_var_5) > _var_var_58:
                                if not is_plan_offloaded(_var_var_5):
                                    _var_var_9, _var_var_10 = handle_plan_offload(_var_var_5, group_id=group_id, threshold_tokens=0)
                                    if _var_var_10:
                                        if isinstance(_var_var_9, str):
                                            _var_var_52['content'] = _var_var_9
                                            if _var_var_51:
                                                _var_var_59.add(_var_var_51)
                                            logger.debug(f"Offloaded submit_plan (id={_var_var_51}, len={len(_var_var_5)}) to: {_var_var_10}")
                                    else:
                                        logger.warning(f"Plan offload failed for submit_plan (id={_var_var_51}, len={len(_var_var_5)}), keeping original content")
    _var_var_25.append(_var_var_49)
    _var_var_23['parts'] = _var_var_25
    return (messages, _var_var_59)


def _persist_tool_result(content, tool_use_id, group_id):
    try:
        _var_var_62 = group_id or get_request_group_id()
        if _var_var_62:
            if _var_var_62 != 'temp':
                return _var_var_62
        else:
            pass
        _var_var_62 = 'tmp'
        _var_var_63 = get_request_bucket_id() or _var_var_62
        _var_var_64 = Path.home()
        _var_var_65 = _var_var_64 / '.verdent' / 'artifacts' / 'buckets' / _var_var_63 / _var_var_62 / 'tool-results'
        _var_var_65.mkdir(parents=True, exist_ok=True)
        _var_var_66 = _var_var_65 / f"{tool_use_id}.txt"
        if isinstance(content, str):
            _var_var_66.write_text(content, encoding='utf-8')
        else:
            if isinstance(content, list):
                _var_var_67 = []
                for _var_var_49 in content:
                    if isinstance(_var_var_49, dict):
                        if _var_var_49.get('type') == 'text':
                            _var_var_67.append(_var_var_49.get('text', ''))
                    if isinstance(_var_var_49, str):
                        _var_var_67.append(_var_var_49)
                _var_var_66.write_text('\n'.join(_var_var_67), encoding='utf-8')
            _var_var_66.write_text(json.dumps(content, ensure_ascii=False), encoding='utf-8')
            return str(_var_var_66)
    except Exception:
        logger.warning(f"Failed to persist tool result {tool_use_id}: {_var_var_68}")
        return


def _create_persisted_placeholder(filepath):
    return f"{PERSISTED_PREFIX}Tool result saved to: {filepath}\n\nUse Read to view{PERSISTED_SUFFIX}"


def get_persisted_filepath(tool_use_id, group_id):
    _var_var_62 = group_id or get_request_group_id()
    if _var_var_62:
        if _var_var_62 != 'temp':
            return _var_var_62
    _var_var_62 = 'tmp'
    _var_var_63 = get_request_bucket_id() or _var_var_62
    _var_var_64 = Path.home()
    _var_var_66 = _var_var_64 / '.verdent' / 'artifacts' / 'buckets' / _var_var_63 / _var_var_62 / 'tool-results' / f"{tool_use_id}.txt"
    if _var_var_66.exists():
        return str(_var_var_66)


def get_placeholder_for_tool(tool_use_id, group_id):
    _var_var_69 = get_persisted_filepath(tool_use_id, group_id)
    if _var_var_69:
        return _create_persisted_placeholder(_var_var_69)
    return DEFAULT_PLACEHOLDER


def _has_task_context_content(text):
    return list(_TASK_CONTEXT_MARKERS())


def _dedup_manager_task_context(messages):
    _var_var_73 = []
    for _var_var_42, _var_var_23 in enumerate(messages):
        if not isinstance(_var_var_23, dict) or _var_var_23.get('role') != 'user':
            pass
        _var_var_12 = _var_var_23.get('parts')
        if not isinstance(_var_var_12, list):
            pass
    for _var_var_44, _var_var_14 in enumerate(_var_var_12):
        _var_var_45 = ''
        if isinstance(_var_var_14, dict):
            if 'text' in _var_var_14:
                _var_var_45 = _var_var_14.get('text', '')
        else:
            if isinstance(_var_var_14, str):
                _var_var_45 = _var_var_14
        if _var_var_45:
            if _has_task_context_content(_var_var_45):
                _var_var_73.append((_var_var_42, _var_var_44))
    if len(_var_var_73) <= 1:
        return (messages, 0)
    _var_var_74 = None
    for _var_var_42, _var_var_44 in reversed(_var_var_73):
        _var_var_23 = messages[_var_var_42]
        _var_var_12 = _var_var_23.get('parts', [])
        _var_var_14 = _var_var_12[_var_var_44]
        if isinstance(_var_var_14, dict):
            return _var_var_14.get('text', '')
        _var_var_45 = _var_var_14
        if '[Sub-Tasks Status]' in _var_var_45:
            if '[changed]' in _var_var_45:
                _var_var_74 = (_var_var_42, _var_var_44)
        else:
            pass
    _var_var_75 = _var_var_73[-1]
    _var_var_71 = {_var_var_75}
    if _var_var_74:
        if _var_var_74 != _var_var_75:
            _var_var_71.add(_var_var_74)
    for _var_var_76 in _var_var_73:
        if not _var_var_76:
            return (messages, 0)
    _var_var_77 = {}
    for _var_var_42, _var_var_44 in _var_var_76:
        _var_var_77.setdefault(_var_var_42, set()).add(_var_var_44)
    _var_var_18 = list(messages)
    _var_var_78 = 0
    for _var_var_42, _var_var_23 in _var_var_77.items():
        _var_var_79 = _var_var_23.get('parts', [])
        for _var_var_25 in enumerate(_var_var_79):
            _var_var_78 += len(_var_var_72)
            _var_var_31 = copy.copy(_var_var_23)
            _var_var_31['parts'] = _var_var_25
            _var_var_18[_var_var_42] = _var_var_31
        logger.info(f"Manager task-context dedup: removed {_var_var_78} parts (kept latest + {len(_var_var_71) - 1} changed Sub-Tasks)")
        return (_var_var_18, _var_var_78)


def _clear_old_thinking_texts(messages, preserve_recent_model):
    for _var_var_82 in enumerate(messages):
        if len(_var_var_82) <= preserve_recent_model:
            return (messages, 0)
        if preserve_recent_model > 0:
            return set(_var_var_82[-preserve_recent_model:])
        _var_var_83 = set()
        _var_var_84 = 0
        _var_var_18 = None
        for _var_var_22 in _var_var_82:
            if _var_var_22 in _var_var_83:
                pass
            _var_var_23 = messages[_var_var_22]
            _var_var_12 = _var_var_23.get('parts')
            if not isinstance(_var_var_12, list):
                pass
        _var_var_25 = []
        _var_var_85 = False
        for _var_var_14 in _var_var_12:
            if isinstance(_var_var_14, dict):
                if _var_var_14.get('thought'):
                    if _var_var_14.get('text'):
                        if _var_var_14.get('text') != PLACEHOLDER_THINKING:
                            _var_var_30 = dict(_var_var_14)
                            _var_var_30['text'] = PLACEHOLDER_THINKING
                            _var_var_25.append(_var_var_30)
                            _var_var_84 += 1
                            _var_var_85 = True
            _var_var_25.append(_var_var_14)
        if _var_var_85:
            if _var_var_18 is None:
                _var_var_18 = list(messages)
            _var_var_31 = copy.copy(_var_var_23)
            _var_var_31['parts'] = _var_var_25
            _var_var_18[_var_var_22] = _var_var_31
    if _var_var_84 > 0:
        logger.debug(f"Cleared {_var_var_84} thinking texts in old model messages (preserved recent {preserve_recent_model})")
    if _var_var_18 is not None:
        return _var_var_18
    return (messages, _var_var_84)


def execute_micro_compact(messages, preserve_recent, enable_persistence, group_id, is_manager_mode):
    _var_var_88 = 0
    if is_manager_mode:
        messages, _var_var_88 = _dedup_manager_task_context(messages)
    messages, _var_var_89 = _clear_old_thinking_texts(messages, preserve_recent_model=preserve_recent)
    _var_var_40 = _analyze_compression_needs(messages, preserve_recent_user=1)
    if preserve_recent > 0:
        return set(_var_var_40.compactable_ids[-preserve_recent:])
    _var_var_87 = set()
    for _var_var_90 in _var_var_40.compactable_ids:
        _var_var_91 = len(_var_var_40.submit_plan_candidates) > 0
        _var_var_92 = len(_var_var_40.user_prompt_candidates) > 0
        _var_var_93 = len(_var_var_90) > 0
        _var_var_94 = _var_var_91 or _var_var_92 or _var_var_93 or _var_var_89 > 0
        if not _var_var_94:
            logger.debug(f"Micro-Compact: No compression needed (submit_plan={_var_var_91}, user_prompt={_var_var_92}, tool_result={_var_var_93}, compactable={len(_var_var_40.compactable_ids)}, preserve={preserve_recent})")
            return MicroCompactResult(messages=messages, was_compressed=False, compressed_count=0, compressed_ids=set(), cleaned_user_prompt_count=0)
    logger.debug(f"Micro-Compact: Starting compression (submit_plan={_var_var_91}, user_prompt={_var_var_92}, tool_result={_var_var_93})")
    _var_var_95 = set()
    if _var_var_91:
        messages = list
    _var_var_96 = 0
    _var_var_97 = False
    if _var_var_91 or _var_var_93:
        if _var_var_92 or _var_var_40.user_prompt_to_clean_tags:
            messages = _process_user_prompts(messages, preserve_recent_user=1, group_id=group_id, is_manager_mode=is_manager_mode)
            _var_var_96 = list
    _var_var_98 = set(_var_var_90)
    _var_var_99 = _var_var_40.tool_use_names
    _var_var_100 = _var_var_40.skill_names
    _var_var_86 = set()
    _var_var_60 = False
    if not isinstance(_var_var_23, dict):
        pass
    for _var_var_95, (_var_var_97, (_var_var_22, _var_var_23), _var_var_12) in enumerate(messages):
        _var_var_101 = _var_var_23.get('message')
        if _var_var_101:
            if isinstance(_var_var_101, dict):
                _var_var_12 = _var_var_101.get('parts')
                _var_var_102 = _var_var_101
        else:
            _var_var_102 = _var_var_23
        if not isinstance(_var_var_12, list):
            pass
    _var_var_103 = False
    for _var_var_49 in _var_var_12:
        if not isinstance(_var_var_49, dict):
            pass
    _var_var_104 = ''
    _var_var_105 = ''
    if 'function_response' in _var_var_49:
        _var_var_55 = _var_var_49.get('function_response')
        if isinstance(_var_var_55, dict):
            _var_var_104 = _var_var_55.get('id', '')
            _var_var_56 = _var_var_55.get('response', {})
            if isinstance(_var_var_56, dict):
                return _var_var_56.get('result', '')
            _var_var_105 = ''
    if _var_var_104:
        if _var_var_104 in _var_var_98:
            if not is_content_already_compressed(_var_var_105):
                _var_var_103 = True
    else:
        pass
    if not _var_var_103:
        pass
    if not _var_var_60:
        messages = list(messages)
        _var_var_60 = True
    _var_var_23 = copy.deepcopy(messages[_var_var_22])
    messages[_var_var_22] = _var_var_23
    _var_var_101 = _var_var_23.get('message')
    if _var_var_101:
        if isinstance(_var_var_101, dict):
            _var_var_12 = _var_var_101.get('parts')
            _var_var_102 = _var_var_101
    else:
        _var_var_12 = _var_var_23.get('parts')
        _var_var_102 = _var_var_23
    _var_var_25 = []
    for _var_var_49 in _var_var_12:
        if not isinstance(_var_var_49, dict):
            _var_var_25.append(_var_var_49)
    if 'function_response' in _var_var_49:
        if _var_var_49.get('function_response'):
            _var_var_55 = _var_var_49['function_response']
            if isinstance(_var_var_55, dict):
                _var_var_104 = _var_var_55.get('id', '')
                if _var_var_104 in _var_var_98:
                    _var_var_56 = _var_var_55.get('response', {})
                    if isinstance(_var_var_56, dict):
                        return _var_var_56.get('result', '')
                    _var_var_105 = ''
                    if not is_content_already_compressed(_var_var_105):
                        _var_var_50 = _var_var_99.get(_var_var_104, '')
                        if _var_var_50 == TOOL_SKILL:
                            if _var_var_104 in _var_var_100:
                                _var_var_106 = _create_skill_placeholder(_var_var_100[_var_var_104])
                                logger.debug(f"Using skill placeholder for: {_var_var_100[_var_var_104]}")
                        else:
                            if enable_persistence:
                                _var_var_69 = _persist_tool_result(_var_var_105, _var_var_104, group_id)
                                if _var_var_69:
                                    _var_var_106 = _create_persisted_placeholder(_var_var_69)
                                    logger.debug(f"Persisted tool_result to: {_var_var_69}")
                                _var_var_106 = DEFAULT_PLACEHOLDER
                            else:
                                _var_var_106 = DEFAULT_PLACEHOLDER
                        if isinstance(_var_var_56, dict):
                            _var_var_56['result'] = _var_var_106
                        mark_as_compressed(_var_var_104)
                        _var_var_86.add(_var_var_104)
                        logger.debug(f"Compressed function_response: {_var_var_104}")
    _var_var_25.append(_var_var_49)
    _var_var_102['parts'] = _var_var_25
    _var_var_107 = len(_var_var_86) > 0 or len(_var_var_95) > 0 or _var_var_97 or _var_var_96 > 0 or _var_var_88 > 0 or _var_var_89 > 0
    if _var_var_107:
        _var_var_108 = ''
        if enable_persistence and _var_var_86:
            if group_id:
                if group_id != 'temp':
                    return group_id
            _var_var_62 = 'tmp'
            _var_var_63 = get_request_bucket_id() or _var_var_62
            _var_var_108 = f" (persisted to ~/.verdent/artifacts/buckets/{_var_var_63}/{_var_var_62}/tool-results/)"
        else:
            if _var_var_86:
                _var_var_108 = ' (in-memory only)'
        if _var_var_95:
            return f", offloaded {len(_var_var_95)} submit_plan args"
        _var_var_109 = ''
        if _var_var_89:
            return f", cleared {_var_var_89} thinking blocks"
        _var_var_110 = ''
        logger.info(f"Micro-Compact completed: compressed {len(_var_var_86)} tool_results, cleaned {_var_var_96} user prompts{_var_var_109}{_var_var_110}{_var_var_108}")
    for _var_var_111 in _var_var_100.items():
        return MicroCompactResult(messages=messages, was_compressed=_var_var_107, compressed_count=len(_var_var_86), compressed_ids=_var_var_86, cleaned_user_prompt_count=_var_var_96, offloaded_plan_ids=_var_var_95, skill_names=_var_var_111, user_prompt_plan_offloaded=_var_var_97, thinking_cleared_count=_var_var_89)