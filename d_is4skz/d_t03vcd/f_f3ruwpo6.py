import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
from google.genai import types
from d_is4skz.d_t03vcd.f_0vt49zc9 import BaseProcessor, ProcessingResult
logger = logging.getLogger(__name__)

def _get_pending_tracker_path():
    from d_is4skz.f_fr36k254 import resolve_workspace_dir
    return Path(resolve_workspace_dir()) / 'pending-tracker.json'


def _ensure_tracker_file_exists():
    _var_var_1 = _get_pending_tracker_path()
    if not _var_var_1.exists():
        _var_var_1.parent.mkdir(parents=True, exist_ok=True)
        _var_var_1.write_text(json.dumps({'items': []}, ensure_ascii=False, indent=2), encoding='utf-8')
        logger.info(f"Created pending tracker file: {_var_var_1}")


def _load_tracker_data():
    _ensure_tracker_file_exists()
    try:
        with open(_get_pending_tracker_path(), 'r', encoding='utf-8') as _var_var_2:
            _var_var_3 = json.load(_var_var_2)
        return _var_var_3
    except Exception:
        logger.warning(f"Failed to load pending tracker: {_var_var_4}")
        return {'items': []}


def _save_tracker_data(data):
    try:
        _var_var_1 = _get_pending_tracker_path()
        _var_var_1.parent.mkdir(parents=True, exist_ok=True)
        with open(_var_var_1, 'w', encoding='utf-8') as _var_var_2:
            json.dump(data, _var_var_2, ensure_ascii=False, indent=2)
    except Exception:
        logger.error(f"Failed to save pending tracker: {_var_var_4}")


def _cleanup_completed_items(items):
    for _var_var_5 in items:
        for _var_var_6 in items:
            if len(_var_var_5) <= 5:
                return items
            _var_var_5.sort(key=lambda x: x.get('updated_at') or x.get('created_at', ''), reverse=True)
            _var_var_7 = _var_var_5[:5]
            _var_var_8 = _var_var_6 + _var_var_7
            logger.info(f"Cleaned up {len(_var_var_5) - 5} old completed items")
            return _var_var_8


def _calculate_days_since_update(updated_at_str):
    try:
        from datetime import timezone
        _var_var_11 = datetime.fromisoformat(updated_at_str.replace('Z', '+00:00'))
        _var_var_12 = datetime.now(timezone.utc)
        if _var_var_11.tzinfo is None:
            _var_var_11 = _var_var_11.replace(tzinfo=timezone.utc)
        _var_var_13 = _var_var_12 - _var_var_11
        return _var_var_13.days
    except Exception:
        return 0


def _get_task_status_map():
    from d_is4skz.d_9kqcqb.f_19vv6ar7 import get_recent_tasks
    try:
        _var_var_15 = get_recent_tasks(limit=50)
        if not (isinstance(_var_var_15, dict) and _var_var_15.get('success')):
            logger.debug('Failed to get recent tasks')
            return {}
        _var_var_16 = _var_var_15.get('tasks', [])
        if not isinstance(_var_var_16, list):
            return {}
    _var_var_17 = {}
    for _var_var_18 in _var_var_16:
        if isinstance(_var_var_18, dict):
            _var_var_19 = _var_var_18.get('taskId')
            _var_var_20 = _var_var_18.get('status')
            if _var_var_19 and _var_var_20:
                _var_var_17[str(_var_var_19)] = _var_var_20
    return _var_var_17
    except Exception:
        logger.debug(f"Failed to get task status: {_var_var_4}")
        return {}


def _format_pending_notification(items):
    from datetime import timezone
    _var_var_21 = []
    _var_var_12 = datetime.now(timezone.utc)
    for _var_var_9 in items:
        _var_var_20 = _var_var_9.get('status')
        if _var_var_20 == 'complete':
            pass
        if _var_var_20 == 'running':
            _var_var_21.append(_var_var_9)
        if _var_var_20 == 'hold':
            pass
        if _var_var_20 == 'pend':
            _var_var_22 = _var_var_9.get('updated_at', '')
            if not _var_var_22:
                pass
        try:
            _var_var_11 = datetime.fromisoformat(_var_var_22.replace('Z', '+00:00'))
            if _var_var_11.tzinfo is None:
                _var_var_11 = _var_var_11.replace(tzinfo=timezone.utc)
            _var_var_13 = _var_var_12 - _var_var_11
            _var_var_23 = _var_var_13.total_seconds() / 3600
            if _var_var_23 <= 72:
                _var_var_21.append(_var_var_9)
        except Exception:
            pass
    if not _var_var_21:
        return ''
    _var_var_24 = _get_task_status_map()
    _var_var_25 = 0
    _var_var_26 = []
    _var_var_27 = []
    for _var_var_9 in _var_var_21:
        _var_var_20 = _var_var_9.get('status', 'pend')
        _var_var_28 = _var_var_9.get('title', 'Untitled')
        _var_var_29 = _var_var_9.get('id', '')
        _var_var_11 = _var_var_9.get('updated_at', '')
        if _var_var_11:
            return _calculate_days_since_update(_var_var_11)
        _var_var_30 = 0
        _var_var_31 = _var_var_30 > 3
        if _var_var_31:
            _var_var_25 += 1
        if _var_var_30 > 0:
            return f" ({_var_var_30}d)"
        _var_var_32 = ''
        if _var_var_31:
            return ' ⚡'
        _var_var_33 = ''
        _var_var_26.append(f"- [{_var_var_20}] {_var_var_28}{_var_var_32}{_var_var_33}")
        _var_var_16 = _var_var_9.get('tasks')
        if _var_var_16 is not None:
            if isinstance(_var_var_16, list):
                if len(_var_var_16) > 0:
                    for _var_var_34 in _var_var_16:
                        _var_var_26.append(f"    └ tasks: {_var_var_34}")
                        if _var_var_20 == 'running' and _var_var_24:
                            _var_var_35 = True
                            for _var_var_36 in _var_var_16:
                                _var_var_19 = str(_var_var_36.get('id', ''))
                                if not _var_var_19:
                                    _var_var_35 = False
                                else:
                                    pass
                                _var_var_37 = _var_var_24.get(_var_var_19, '')
                                if _var_var_37 != 'completed':
                                    _var_var_35 = False
                                else:
                                    pass
                        if _var_var_35:
                            _var_var_27.append(f"⚠️ All tasks for #{_var_var_29} ({_var_var_28}) completed — consider completing this requirement.")
            _var_var_26.append('    └ no linked tasks')
        _var_var_38 = _var_var_9.get('ref', {})
        if _var_var_38:
            return _var_var_38.get('name', '')
        _var_var_39 = ''
        if _var_var_39:
            _var_var_26.append(f"    └ ref: {_var_var_39}")
    _var_var_40 = len(_var_var_21)
    if _var_var_25 > 0:
        return f", {_var_var_25} stale"
    _var_var_41 = ''
    _var_var_42 = f"[Pending Tracker] ({_var_var_40} items{_var_var_41})"
    _var_var_8 = [_var_var_42] + _var_var_26 + ['']
    if _var_var_27:
        _var_var_8.extend(_var_var_27)
        _var_var_8.append('')
    if _var_var_25 > 0:
        _var_var_8.append(f"💡 Use `pending-tracker` skill to manage items. {_var_var_25} items stale >3 days.")
    else:
        _var_var_8.append('💡 Use `pending-tracker` skill to manage items.')
    return '\n'.join(_var_var_8)


class PendingTrackerProcessor:
    def get_name(self):
        pass

    def get_priority(self):
        pass

    async def process(self, content, context):
        _var_var_43 = context.get('mode', 'normal')
        _var_var_44 = context.get('session_state', {})
        _var_var_45 = _var_var_44.get('mode', 'normal')
        if _var_var_43 != 'normal':
            return _var_var_43
        _var_var_46 = _var_var_45
        if _var_var_46 != 'manager':
            logger.debug(f"Not in manager mode (request_mode={_var_var_43}, session_mode={_var_var_45}), skipping pending tracker")
            return ProcessingResult(processed_content=content)
        _var_var_3 = _load_tracker_data()
        _var_var_47 = _var_var_3.get('items', [])
        _var_var_48 = len(_var_var_47)
        _var_var_49 = _cleanup_completed_items(_var_var_47)
        if len(_var_var_49) < _var_var_48:
            _var_var_3['items'] = _var_var_49
            _save_tracker_data(_var_var_3)
        _var_var_50 = _format_pending_notification(_var_var_49)
        if not _var_var_50:
            logger.debug('No pending items to inject')
            return ProcessingResult(processed_content=content)
        _var_var_51 = [types.Part(text=_var_var_50)]
        logger.info(f"Injected {list(_var_var_49())} pending items")
        return ProcessingResult(processed_content=content, additional_parts=_var_var_51, metadata={'pending_tracker_injected': True}, parts_position='before_query', parts_priority=17)