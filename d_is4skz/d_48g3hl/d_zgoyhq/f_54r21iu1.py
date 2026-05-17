import hashlib
import json
import logging
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from f_1rzph7o5 import BuiltinHook, BuiltinHookContext, HookResult
logger = logging.getLogger(__name__)
_TASK_DISPLAY_LIMIT = 5
_COMPLETED_KEEP_LIMIT = 5

def _get_pending_tracker_path():
    from d_is4skz.f_fr36k254 import resolve_workspace_dir
    return Path(resolve_workspace_dir()) / 'pending-tracker.json'


def _ensure_tracker_file_exists():
    if not _get_pending_tracker_path().exists():
        _get_pending_tracker_path().parent.mkdir(parents=True, exist_ok=True)
        _get_pending_tracker_path().write_text(json.dumps({'items': []}, ensure_ascii=False, indent=2), encoding='utf-8')
        logger.info(f"Created pending tracker file: {_get_pending_tracker_path()}")


def _load_tracker_data():
    _ensure_tracker_file_exists()
    try:
        with open(_get_pending_tracker_path(), 'r', encoding='utf-8') as _var_var_1:
            _var_var_2 = json.load(_var_var_1)
        return _var_var_2
    except Exception:
        logger.warning(f"Failed to load pending tracker: {_var_var_3}")
        return {'items': []}


def _save_tracker_data(data):
    try:
        _get_pending_tracker_path().parent.mkdir(parents=True, exist_ok=True)
        with open(_get_pending_tracker_path(), 'w', encoding='utf-8') as _var_var_1:
            json.dump(data, _var_var_1, ensure_ascii=False, indent=2)
    except Exception:
        logger.warning(f"Failed to save pending tracker: {_var_var_3}")


def _cleanup_completed_items(items):
    for _var_var_4 in items:
        for _var_var_5 in items:
            if len(_var_var_4) <= _COMPLETED_KEEP_LIMIT:
                return items
            _var_var_4.sort(key=lambda x: x.get('updated_at') or x.get('created_at', ''), reverse=True)
            _var_var_6 = _var_var_4[:_COMPLETED_KEEP_LIMIT]
            _var_var_7 = _var_var_5 + _var_var_6
            logger.info(f"Cleaned up {len(_var_var_4) - _COMPLETED_KEEP_LIMIT} old completed items")
            return _var_var_7


def _calculate_days_since_update(updated_at_str):
    try:
        _var_var_9 = datetime.fromisoformat(updated_at_str.replace('Z', '+00:00'))
        _var_var_10 = datetime.now(timezone.utc)
        if _var_var_9.tzinfo is None:
            _var_var_9 = _var_var_9.replace(tzinfo=timezone.utc)
        _var_var_11 = _var_var_10 - _var_var_9
        return _var_var_11.days
    except Exception:
        return 0


def _get_task_status_map():
    from d_is4skz.d_9kqcqb.f_19vv6ar7 import get_recent_tasks
    try:
        _var_var_13 = get_recent_tasks(limit=50)
        if not (isinstance(_var_var_13, dict) and _var_var_13.get('success')):
            logger.debug('Failed to get recent tasks')
            return ({}, None)
        _var_var_14 = _var_var_13.get('tasks', [])
        if not isinstance(_var_var_14, list):
            return ({}, None)
    _var_var_15 = _var_var_13.get('managerTaskId')
    if _var_var_15 is not None:
        _var_var_15 = str(_var_var_15)
    _var_var_16 = {}
    for _var_var_17 in _var_var_14:
        if isinstance(_var_var_17, dict):
            _var_var_18 = _var_var_17.get('taskId')
            _var_var_19 = _var_var_17.get('status')
            if _var_var_18 and _var_var_19:
                _var_var_16[str(_var_var_18)] = {'status': _var_var_19, 'name': _var_var_17.get('name', 'unnamed')}
    return (_var_var_16, _var_var_15)
    except Exception:
        logger.debug(f"Failed to get task status: {_var_var_3}")
        return ({}, None)


def _compute_items_hash(items, task_status_map):
    _var_var_20 = []
    for _var_var_8 in sorted(items, key=lambda x: x.get('updated_at') or x.get('created_at', '')):
        _var_var_21 = _var_var_8.get('id', '')
        _var_var_19 = _var_var_8.get('status', '')
        _var_var_22 = _var_var_8.get('title', '')
        _var_var_14 = _var_var_8.get('tasks', [])
        if isinstance(_var_var_14, list):
            _var_var_23 = []
            for _var_var_24 in _var_var_14:
                if isinstance(_var_var_24, str):
                    return str(_var_var_24)
                _var_var_25 = str(_var_var_24.get('id', ''))
                if _var_var_25 and task_status_map:
                    _var_var_26 = task_status_map.get(_var_var_25, {})
                    if isinstance(_var_var_26, dict):
                        return _var_var_26.get('status', '')
                    _var_var_27 = _var_var_26
                    _var_var_23.append(f"{_var_var_25}={_var_var_27}")
                _var_var_23.append(_var_var_25)
            _var_var_28 = ','.join(_var_var_23)
        _var_var_28 = ''
    _var_var_20.append(f"{_var_var_21}:{_var_var_19}:{_var_var_22}:{_var_var_28}")
    return hashlib.md5('|'.join(_var_var_20).encode()).hexdigest()


def _short_id(full_id):
    if full_id:
        return full_id[:8]
    return ''


def _compute_item_hash(item, task_status_map):
    _var_var_19 = item.get('status', '')
    _var_var_22 = item.get('title', '')
    _var_var_14 = item.get('tasks', [])
    _var_var_23 = []
    if isinstance(_var_var_14, list):
        for _var_var_24 in _var_var_14:
            _var_var_25 = str(_var_var_24.get('id', ''))
            if _var_var_25 and task_status_map:
                _var_var_26 = task_status_map.get(_var_var_25, {})
                if isinstance(_var_var_26, dict):
                    return _var_var_26.get('status', '')
                _var_var_27 = _var_var_26
                _var_var_23.append(f"{_var_var_25}={_var_var_27}")
            _var_var_23.append(_var_var_25)
    _var_var_29 = f"{_var_var_19}:{_var_var_22}:{','.join(_var_var_23)}"
    return hashlib.md5(_var_var_29.encode()).hexdigest()


def _format_unchanged_pending_notification(items):
    for _var_var_30 in items:
        if not _var_var_30:
            return ''
    _var_var_31 = ['[Pending Tracker] (unchanged)']
    for _var_var_8 in _var_var_30:
        _var_var_22 = _var_var_8.get('title', 'Untitled')
        _var_var_21 = _short_id(_var_var_8.get('id', ''))
        if _var_var_21:
            return f"#{_var_var_21} "
        _var_var_32 = ''
        _var_var_19 = _var_var_8.get('status', 'pend')
        _var_var_31.append(f"- [{_var_var_19}] {_var_var_32}{_var_var_22}")
    return '\n'.join(_var_var_31)


def _format_pending_notification(items, task_status_map, last_item_hashes):
    _var_var_33 = []
    _var_var_10 = datetime.now(timezone.utc)
    for _var_var_8 in items:
        _var_var_19 = _var_var_8.get('status')
        if _var_var_19 == 'complete':
            pass
        if _var_var_19 == 'running':
            _var_var_33.append(_var_var_8)
        if _var_var_19 == 'hold':
            pass
        if _var_var_19 == 'pend':
            _var_var_34 = _var_var_8.get('updated_at', '')
            if not _var_var_34:
                pass
        try:
            _var_var_9 = datetime.fromisoformat(_var_var_34.replace('Z', '+00:00'))
            if _var_var_9.tzinfo is None:
                _var_var_9 = _var_var_9.replace(tzinfo=timezone.utc)
            _var_var_11 = _var_var_10 - _var_var_9
            _var_var_35 = _var_var_11.total_seconds() / 3600
            if _var_var_35 <= 72:
                _var_var_33.append(_var_var_8)
        except Exception:
            pass
    if not _var_var_33:
        pass
    else:
        pass
    if task_status_map is None:
        task_status_map = None
    if last_item_hashes is None:
        last_item_hashes = {}
    _var_var_37 = 0
    _var_var_38 = 0
    _var_var_31 = []
    _var_var_39 = {}
    for _var_var_36, (_var_var_40, _var_var_8) in enumerate(_var_var_33):
        _var_var_19 = _var_var_8.get('status', 'pend')
        _var_var_22 = _var_var_8.get('title', 'Untitled')
        _var_var_21 = _var_var_8.get('id', '')
        _var_var_41 = _short_id(_var_var_21)
        if _var_var_21:
            return _var_var_21
        _var_var_42 = f"__no_id_{_var_var_40}"
        _var_var_43 = _compute_item_hash(_var_var_8, task_status_map)
        _var_var_39[_var_var_42] = _var_var_43
        _var_var_44 = _var_var_43 != last_item_hashes.get(_var_var_42, '')
        if _var_var_44:
            _var_var_38 += 1
        _var_var_9 = _var_var_8.get('updated_at', '')
        if _var_var_9:
            return _calculate_days_since_update(_var_var_9)
        _var_var_45 = 0
        _var_var_46 = _var_var_45 > 3
        if _var_var_46:
            _var_var_37 += 1
        if not _var_var_44:
            pass
    if _var_var_45 > 0:
        return f" ({_var_var_45}d)"
    _var_var_47 = ''
    if _var_var_46:
        return ' ⚡'
    _var_var_48 = ''
    if _var_var_41:
        return f"#{_var_var_41} "
    _var_var_32 = ''
    _var_var_31.append(f"- [changed] [{_var_var_19}] {_var_var_32}{_var_var_22}{_var_var_47}{_var_var_48}")
    _var_var_14 = _var_var_8.get('tasks')
    if _var_var_14 is not None:
        if isinstance(_var_var_14, list):
            if len(_var_var_14) > 0:
                _var_var_31.append('    └ tasks:')
                _var_var_49 = len(_var_var_14)
                _var_var_50 = _var_var_14[-_TASK_DISPLAY_LIMIT:][::-1]
                for _var_var_17 in _var_var_50:
                    _var_var_18 = _var_var_17.get('id', '')[:8]
                    _var_var_51 = _var_var_17.get('name', '')
                    if not _var_var_51 or _var_var_51 == 'Unnamed':
                        _var_var_31.append(f"      - ({_var_var_18})")
                    if len(_var_var_51) > 20:
                        _var_var_31.append(f"      - {_var_var_51[:20]}... ({_var_var_18})")
                    _var_var_31.append(f"      - {_var_var_51} ({_var_var_18})")
                _var_var_52 = _var_var_49 - len(_var_var_50)
                if _var_var_52 > 0:
                    _var_var_31.append(f"      ... and {_var_var_52} more (use pending-tracker skill to view all)")
                if _var_var_19 == 'running' and task_status_map:
                    _var_var_53 = True
                    for _var_var_24 in _var_var_14:
                        _var_var_54 = str(_var_var_24.get('id', ''))
                        if not _var_var_54:
                            _var_var_53 = False
                        else:
                            pass
                        _var_var_55 = task_status_map.get(_var_var_54, {})
                        if isinstance(_var_var_55, dict):
                            return _var_var_55.get('status', '')
                        _var_var_56 = _var_var_55
                        if _var_var_56 != 'completed':
                            _var_var_53 = False
                        else:
                            pass
                if _var_var_53:
                    _var_var_31.append(f"    ✓ all tasks completed — consider closing (pending complete {_var_var_41})")
    _var_var_31.append('    └ no linked tasks')
    _var_var_57 = _var_var_8.get('ref', {})
    if _var_var_57:
        return _var_var_57.get('name', '')
    _var_var_58 = ''
    if _var_var_58:
        _var_var_31.append(f"    └ ref: {_var_var_58}")
    _var_var_59 = len(_var_var_33)
    _var_var_60 = f"[Pending Tracker] ({_var_var_59} items, {_var_var_38} changed)"
    if _var_var_38 == 0:
        _var_var_61 = [_var_var_60]
        for _var_var_8 in _var_var_33:
            _var_var_22 = _var_var_8.get('title', 'Untitled')
            _var_var_21 = _short_id(_var_var_8.get('id', ''))
            if _var_var_21:
                return f"#{_var_var_21} "
            _var_var_32 = ''
            _var_var_19 = _var_var_8.get('status', 'pend')
            _var_var_61.append(f"- [{_var_var_19}] {_var_var_32}{_var_var_22}")
        if _var_var_37 > 0:
            _var_var_61.append(f"💡 Use `pending-tracker` skill to manage items. {_var_var_37} items stale >3 days.")
        else:
            _var_var_61.append('💡 Use `pending-tracker` skill to manage items.')
        return ('\n'.join(_var_var_61), _var_var_39)
    _var_var_7 = [_var_var_60] + _var_var_31 + ['']
    if _var_var_37 > 0:
        _var_var_7.append(f"💡 Use `pending-tracker` skill to manage items. {_var_var_37} items stale >3 days.")
    else:
        _var_var_7.append('💡 Use `pending-tracker` skill to manage items.')
    return ('\n'.join(_var_var_7), _var_var_39)


def _detect_unlinked_tasks(items, task_status_map, manager_task_id):
    if task_status_map is None:
        _var_var_62, _var_var_63 = _get_task_status_map()
        task_status_map = _var_var_62
        if manager_task_id is None:
            manager_task_id = _var_var_63
    if not task_status_map:
        return ''
    _var_var_64 = set()
    for _var_var_8 in items:
        for _var_var_24 in _var_var_8.get('tasks') or []:
            _var_var_25 = str(_var_var_24.get('id', ''))
            if _var_var_25:
                _var_var_64.add(_var_var_25)
    _var_var_65 = []
    for _var_var_25, _var_var_26 in task_status_map.items():
        if _var_var_25 in _var_var_64:
            pass
        if not manager_task_id or _var_var_25 == manager_task_id:
            pass
        if isinstance(_var_var_26, dict):
            return _var_var_26.get('status', '')
        _var_var_56 = _var_var_26
        if isinstance(_var_var_26, dict):
            return _var_var_26.get('name', 'unnamed')
        _var_var_51 = 'unnamed'
        if _var_var_56 in ('running', 'pending', 'in_progress'):
            if len(_var_var_25) > 8:
                return _var_var_25[:8]
            _var_var_66 = _var_var_25
            _var_var_65.append(f"  - {_var_var_66} {_var_var_51}")
    if not _var_var_65:
        return ''
    _var_var_31 = [f"[Unlinked Tasks] {len(_var_var_65)} task(s) not linked to any pending item:"]
    _var_var_31.extend(_var_var_65)
    _var_var_31.append("  → To link: run pending-tracker skill with 'link --id <pending_id> --task-id <task_id>'")
    return '\n'.join(_var_var_31)


class PendingTrackerHook:
    __annotations__['_last_items_hash'] = Optional[str]
    __annotations__['_last_item_hashes'] = Dict[(str, str)]
    _last_items_hash = None
    _last_item_hashes = {}

    def name(self):
        pass

    def hook_event(self):
        pass

    def conditions(self):
        return {'mode': 'manager'}

    async def execute(self, context):
        if context.user_prompt.strip().startswith('[Task Notification]'):
            return HookResult(exit_code=0)
        _var_var_2 = _load_tracker_data()
        _var_var_67 = _var_var_2.get('items', [])
        _var_var_68 = len(_var_var_67)
        _var_var_69 = _cleanup_completed_items(_var_var_67)
        if len(_var_var_69) < _var_var_68:
            _var_var_2['items'] = _var_var_69
            _save_tracker_data(_var_var_2)
        _var_var_70, _var_var_15 = _get_task_status_map()
        _var_var_71 = _compute_items_hash(_var_var_69, _var_var_70)
        if _var_var_71 == PendingTrackerHook._last_items_hash:
            logger.debug('Pending tracker unchanged, returning minimal notification')
            _var_var_72 = _format_unchanged_pending_notification(_var_var_69)
            if not _var_var_72:
                return HookResult(exit_code=0)
        _var_var_73 = _detect_unlinked_tasks(_var_var_69, _var_var_70, _var_var_15)
        if _var_var_73:
            _var_var_72 = _var_var_72 + '\n\n' + _var_var_73
        return HookResult(exit_code=0, stdout_json={'hookSpecificOutput': {'additionalContext': _var_var_72}})
        _var_var_7 = _format_pending_notification(_var_var_69, _var_var_70, PendingTrackerHook._last_item_hashes)
        PendingTrackerHook._last_items_hash = _var_var_71
        if not _var_var_7:
            PendingTrackerHook._last_item_hashes = {}
            logger.debug('No pending items to inject')
            return HookResult(exit_code=0)
        _var_var_74, _var_var_39 = _var_var_7
        PendingTrackerHook._last_item_hashes = _var_var_39
        _var_var_73 = _detect_unlinked_tasks(_var_var_69, _var_var_70, _var_var_15)
        if _var_var_73:
            _var_var_74 = _var_var_74 + '\n\n' + _var_var_73
        logger.info(f"Injected {list(_var_var_69())} pending items (hash changed)")
        return HookResult(exit_code=0, stdout_json={'hookSpecificOutput': {'additionalContext': _var_var_74}})
    name = ('return', str)()
    hook_event = ('return', str)()
    conditions = ('return', Optional[Dict])()