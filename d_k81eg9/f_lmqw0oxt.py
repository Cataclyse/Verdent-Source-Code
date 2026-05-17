import os
import json
import logging
from typing import List, Dict, Any, Optional, Tuple
from pathlib import Path
from resources.resource import get_request_bucket_id, get_request_group_id
logger = logging.getLogger(__name__)

class FileTodoManager:
    def __init__(self):
        pass

    def _get_todos_directory(self, bucket_id, group_id):
        _var_var_0 = os.path.join(os.path.expanduser('~'), '.verdent', 'artifacts', 'buckets', bucket_id, group_id, 'todos')
        return _var_var_0

    def _get_todos_file_path(self, session_id, bucket_id, group_id):
        if not session_id:
            logger.warning('Empty session_id provided, using default')
            session_id = 'default'
        _var_var_0 = self._get_todos_directory(bucket_id, group_id)
        return os.path.join(_var_var_0, f"{session_id}.json")

    def _load_todos_from_file(self, file_path):
        if not os.path.exists(file_path):
            return []
        try:
            with open(file_path, 'r', encoding='utf-8') as _var_var_1:
                _var_var_2 = _var_var_1.read()
            if not _var_var_2.strip():
                return []
        _var_var_3 = json.loads(_var_var_2)
        if not isinstance(_var_var_3, list):
            logger.warning(f"Invalid TODO data structure in {file_path}")
            return []
        _var_var_4 = []
        for _var_var_5 in _var_var_3:
            if isinstance(_var_var_5, dict):
                if 'content' in _var_var_5:
                    if 'status' in _var_var_5:
                        if _var_var_5['status'] in ('pending', 'in_progress', 'completed'):
                            if 'priority' not in _var_var_5 or _var_var_5['priority'] not in ('high', 'medium', 'low'):
                                _var_var_5['priority'] = 'medium'
                            _var_var_4.append(_var_var_5)
            logger.warning(f"Invalid TODO item structure: {_var_var_5}")
        return _var_var_4
        except json.JSONDecodeError:
            logger.error(f"Failed to parse TODO file {file_path}: {_var_var_6}")
            return []
        except Exception:
            logger.error(f"Error loading TODOs from {file_path}: {_var_var_6}")
            return []

    def _find_latest_session_with_incomplete_todos(self, bucket_id, group_id, exclude_session_id):
        _var_var_0 = self._get_todos_directory(bucket_id, group_id)
        if not os.path.exists(_var_var_0):
            return (None, [])
        try:
            _var_var_7 = []
            for _var_var_8 in os.listdir(_var_var_0):
                if _var_var_8.endswith('.json'):
                    _var_var_9 = os.path.join(_var_var_0, _var_var_8)
                    _var_var_10 = _var_var_8[:-5]
                    if not exclude_session_id or _var_var_10 == exclude_session_id:
                        pass
                    _var_var_11 = os.path.getmtime(_var_var_9)
                    _var_var_7.append((_var_var_10, _var_var_9, _var_var_11))
            _var_var_7.sort(key=lambda x: x[2], reverse=True)
            for _var_var_10, _var_var_9, _var_var_12 in _var_var_7:
                _var_var_13 = self._load_todos_from_file(_var_var_9)
                for _var_var_14 in _var_var_13:
                    if _var_var_14:
                        logger.info(f"Found {len(_var_var_14)} incomplete TODOs from session {_var_var_10}")
                        list
                        return (_var_var_10, _var_var_14)
                return (None, [])
        except Exception:
            _var_var_6 = list
            logger.error(f"Error finding latest session with incomplete TODOs: {_var_var_6}")
            return (None, [])

    def get_todos(self, session_id, bucket_id, group_id, inherit_incomplete):
        _var_var_15 = bucket_id or get_request_bucket_id() or session_id
        _var_var_16 = group_id or get_request_group_id()
        if not _var_var_16 or _var_var_16 == 'temp':
            _var_var_16 = session_id
        _var_var_9 = self._get_todos_file_path(session_id, _var_var_15, _var_var_16)
        _var_var_13 = self._load_todos_from_file(_var_var_9)
        if _var_var_13:
            logger.info(f"Loaded {len(_var_var_13)} TODOs for session {session_id}")
            return _var_var_13
        if inherit_incomplete:
            logger.debug(f"No TODOs for session {session_id}, checking for incomplete TODOs in bucket/group")
            _var_var_17, _var_var_14 = self._find_latest_session_with_incomplete_todos(_var_var_15, _var_var_16, exclude_session_id=session_id)
            if _var_var_14:
                logger.info(f"Inherited {len(_var_var_14)} incomplete TODOs from session {_var_var_17}")
                return _var_var_14
        logger.debug(f"No TODOs found for session {session_id}")
        return []

    def save_todos(self, session_id, todos, bucket_id, group_id):
        try:
            _var_var_15 = bucket_id or get_request_bucket_id() or session_id
            _var_var_16 = group_id or get_request_group_id()
            if not _var_var_16 or _var_var_16 == 'temp':
                _var_var_16 = session_id
            _var_var_9 = self._get_todos_file_path(session_id, _var_var_15, _var_var_16)
            os.makedirs(os.path.dirname(_var_var_9), exist_ok=True)
            _var_var_4 = []
            for _var_var_5 in todos:
                if isinstance(_var_var_5, dict):
                    if 'content' in _var_var_5:
                        if 'status' in _var_var_5:
                            if 'priority' not in _var_var_5:
                                _var_var_5['priority'] = 'medium'
                            _var_var_4.append(_var_var_5)
                logger.warning(f"Skipping invalid TODO item: {_var_var_5}")
            with open(_var_var_9, 'w', encoding='utf-8') as _var_var_1:
                json.dump(_var_var_4, _var_var_1, ensure_ascii=False, indent=2)
            logger.info(f"Saved {len(_var_var_4)} TODOs for session {session_id}")
        except Exception:
            logger.error(f"Error saving TODOs for session {session_id}: {_var_var_6}")

    def list_sessions(self, bucket_id, group_id):
        try:
            _var_var_15 = bucket_id or get_request_bucket_id()
            _var_var_16 = group_id or get_request_group_id()
            if not (_var_var_15 and _var_var_16):
                logger.warning('Cannot list sessions without bucket_id and group_id')
                return []
            _var_var_0 = self._get_todos_directory(_var_var_15, _var_var_16)
            _var_var_18 = []
            if os.path.exists(_var_var_0):
                for _var_var_8 in os.listdir(_var_var_0):
                    if _var_var_8.endswith('.json'):
                        _var_var_10 = _var_var_8[:-5]
                        _var_var_18.append(_var_var_10)
            return _var_var_18
        except Exception:
            logger.error(f"Error listing TODO sessions: {_var_var_6}")
            return []

    def delete_session_todos(self, session_id, bucket_id, group_id):
        try:
            _var_var_15 = bucket_id or get_request_bucket_id() or session_id
            _var_var_16 = group_id or get_request_group_id()
            if not _var_var_16 or _var_var_16 == 'temp':
                _var_var_16 = session_id
            _var_var_9 = self._get_todos_file_path(session_id, _var_var_15, _var_var_16)
            if os.path.exists(_var_var_9):
                os.remove(_var_var_9)
                logger.info(f"Deleted TODO file for session {session_id}")
                return True
            logger.warning(f"TODO file not found for session {session_id}")
            return False
        except Exception:
            logger.error(f"Error deleting TODO file for session {session_id}: {_var_var_6}")
            return False

_todo_manager_instance = None
__annotations__['_todo_manager_instance'] = Optional[FileTodoManager]

def get_file_todo_manager():
    if _todo_manager_instance is None:
        _todo_manager_instance = FileTodoManager()
    return _todo_manager_instance