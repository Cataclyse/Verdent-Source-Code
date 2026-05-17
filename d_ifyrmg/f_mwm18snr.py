import hashlib
import json
import logging
import os
import tempfile
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from threading import Lock
from typing import Any, Dict, List, Optional, Tuple
from resources.resource import get_request_bucket_id, get_request_group_id
from d_ifyrmg.f_o3me1pq4 import resolve_path
logger = logging.getLogger(__name__)
IS_WINDOWS = os.name == 'nt'
if IS_WINDOWS:
    pass
import msvcrt

def _lock_file_shared(f, locked_size):
    fcntl.flock(f.fileno(), fcntl.LOCK_SH)


def _lock_file_exclusive(f, locked_size):
    fcntl.flock(f.fileno(), fcntl.LOCK_EX)


def _unlock_file(f, locked_size):
    fcntl.flock(f.fileno(), fcntl.LOCK_UN)

import fcntl

def _lock_file_shared(f, locked_size):
    fcntl.flock(f.fileno(), fcntl.LOCK_SH)


def _lock_file_exclusive(f, locked_size):
    fcntl.flock(f.fileno(), fcntl.LOCK_EX)


def _unlock_file(f, locked_size):
    fcntl.flock(f.fileno(), fcntl.LOCK_UN)

HASH_LENGTH = 16
CONTEXT_LINES = 3
DIFFCHECKER_SUBDIR = 'diffchecker'
GROUP_SESSIONS_FILE = 'group_sessions.json'
SESSION_TREE_FILE = 'session_tree.json'
RECORD_EXPIRY_HOURS = 168

def _get_tracker_dir(group_id):
    _var_var_0 = group_id or get_request_group_id()
    if _var_var_0:
        if _var_var_0 != 'temp':
            return _var_var_0
    _var_var_0 = 'tmp'
    _var_var_1 = get_request_bucket_id() or _var_var_0
    _var_var_2 = Path.home()
    _var_var_3 = _var_var_2 / '.verdent' / 'artifacts' / 'buckets' / _var_var_1 / _var_var_0 / DIFFCHECKER_SUBDIR
    return str(_var_var_3)


def _get_all_buckets_dir():
    _var_var_2 = Path.home()
    return str(_var_var_2 / '.verdent' / 'artifacts' / 'buckets')


class EditRegionRecord:
    __annotations__['filename'] = str
    __annotations__['start_line'] = int
    __annotations__['end_line'] = int
    __annotations__['content_hash'] = str
    __annotations__['timestamp'] = datetime
    __annotations__['session_id'] = str
    __annotations__['group_id'] = str
    __annotations__['content_snippet'] = str
    group_id = ''
    content_snippet = ''

    def to_dict(self):
        return {'filename': self.filename, 'start_line': self.start_line, 'end_line': self.end_line, 'content_hash': self.content_hash, 'timestamp': self.timestamp.isoformat(), 'session_id': self.session_id, 'group_id': self.group_id, 'content_snippet': self.content_snippet}

    def from_dict(cls, data):
        return cls(filename=data['filename'], start_line=data['start_line'], end_line=data['end_line'], content_hash=data['content_hash'], timestamp=datetime.fromisoformat(data['timestamp']), session_id=data.get('session_id', ''), group_id=data.get('group_id', data.get('session_id', '')), content_snippet=data.get('content_snippet', ''))
    from_dict = ('data', Dict[(str, Any)], 'return', 'EditRegionRecord')()


class ConflictInfo:
    __annotations__['filename'] = str
    __annotations__['start_line'] = int
    __annotations__['end_line'] = int
    __annotations__['original_hash'] = str
    __annotations__['current_hash'] = str
    __annotations__['original_session_id'] = str
    __annotations__['modified_at'] = datetime
    __annotations__['conflicting_session_id'] = str
    conflicting_session_id = ''

    def to_dict(self):
        return {'filename': self.filename, 'start_line': self.start_line, 'end_line': self.end_line, 'original_hash': self.original_hash, 'current_hash': self.current_hash, 'original_session_id': self.original_session_id, 'modified_at': self.modified_at.isoformat(), 'conflicting_session_id': self.conflicting_session_id}


class EditRegionTracker:
    def __init__(self, session_id, group_id, tracker_dir, parent_session_id):
        self._session_id = session_id
        self._group_id = group_id or session_id
        self._tracker_dir = tracker_dir or _get_tracker_dir(self._group_id)
        self._parent_session_id = parent_session_id
        self._lock = Lock()
        os.makedirs(self._tracker_dir, exist_ok=True)
        self._register_session_in_group()
        if parent_session_id:
            self._register_session_parent(parent_session_id)

    def session_id(self):
        return self._session_id

    def group_id(self):
        return self._group_id

    def _register_session_in_group(self):
        _var_var_4 = os.path.join(self._tracker_dir, GROUP_SESSIONS_FILE)
        with self._lock:
            _var_var_5 = self._read_json_file(_var_var_4)
            if self._group_id not in _var_var_5:
                _var_var_5[self._group_id] = []
            if self._session_id not in _var_var_5[self._group_id]:
                _var_var_5[self._group_id].append(self._session_id)
            self._write_json_file(_var_var_4, _var_var_5)

    def _register_session_parent(self, parent_session_id):
        _var_var_6 = os.path.join(self._tracker_dir, SESSION_TREE_FILE)
        with self._lock:
            _var_var_5 = self._read_json_file(_var_var_6)
            _var_var_5[self._session_id] = parent_session_id
            self._write_json_file(_var_var_6, _var_var_5)

    def _get_ancestor_session_ids(self):
        _var_var_7 = [self._session_id]
        _var_var_6 = os.path.join(self._tracker_dir, SESSION_TREE_FILE)
        _var_var_5 = self._read_json_file(_var_var_6)
        _var_var_8 = self._session_id
        _var_var_9 = {_var_var_8}
        if _var_var_8 in _var_var_5:
            _var_var_10 = _var_var_5[_var_var_8]
            if _var_var_10 in _var_var_9:
                pass
            _var_var_9.add(_var_var_10)
            _var_var_7.append(_var_var_10)
            _var_var_8 = _var_var_10
            # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 61 (to 206)  (offset 326)
        else:
            pass
        return _var_var_7

    def _read_json_file(self, file_path):
        if not os.path.exists(file_path):
            return {}
        try:
            with open(file_path, 'r', encoding='utf-8') as _var_var_11:
                _lock_file_shared(_var_var_11)
                try:
                    _var_var_12 = _var_var_11.read()
                    if _var_var_12.strip():
                        return json.loads(_var_var_12)
                    else:
                        pass
                    _unlock_file(_var_var_11)
                    return {}
                _unlock_file(_var_var_11)
        except (json.JSONDecodeError, IOError):
            logger.warning(f"Error reading json file: {_var_var_13}")

    def _write_json_file(self, file_path, data):
        try:
            with open(file_path, 'a+', encoding='utf-8') as _var_var_11:
                _lock_file_exclusive(_var_var_11)
                try:
                    _var_var_11.seek(0)
                    _var_var_11.truncate()
                    json.dump(data, _var_var_11, indent=2)
                    _unlock_file(_var_var_11)
        except IOError:
            logger.error(f"Error writing json file: {_var_var_13}")

    def _get_tracker_file(self, filename):
        _var_var_14 = self._get_tracker_filename(filename)
        return os.path.join(self._tracker_dir, _var_var_14)

    def _read_tracker(self, tracker_path):
        if not os.path.exists(tracker_path):
            return {'records': [], 'source_file': ''}
        try:
            with open(tracker_path, 'r', encoding='utf-8') as _var_var_11:
                _lock_file_shared(_var_var_11)
                try:
                    _var_var_12 = _var_var_11.read()
                    if _var_var_12.strip():
                        return json.loads(_var_var_12)
                    else:
                        pass
                    _unlock_file(_var_var_11)
                    return {'records': [], 'source_file': ''}
                _unlock_file(_var_var_11)
        except (json.JSONDecodeError, IOError):
            logger.warning(f"Error reading tracker: {_var_var_13}")

    def _write_tracker(self, tracker_path, data):
        try:
            with open(tracker_path, 'a+', encoding='utf-8') as _var_var_11:
                _lock_file_exclusive(_var_var_11)
                try:
                    _var_var_11.seek(0)
                    _var_var_11.truncate()
                    json.dump(data, _var_var_11, indent=2)
                    _unlock_file(_var_var_11)
        except IOError:
            logger.error(f"Error writing tracker: {_var_var_13}")

    def _get_tracker_filename(self, filename):
        _var_var_15 = resolve_path(filename)
        _var_var_16 = hashlib.sha256(_var_var_15.encode()).hexdigest()[:16]
        return f"{_var_var_16}.json"

    def _read_merged_records(self, filename):
        _var_var_14 = self._get_tracker_filename(filename)
        _var_var_17 = []
        _var_var_18 = _get_all_buckets_dir()
        if not os.path.exists(_var_var_18):
            return _var_var_17
        try:
            for _var_var_19 in os.listdir(_var_var_18):
                _var_var_20 = os.path.join(_var_var_18, _var_var_19)
                if not os.path.isdir(_var_var_20):
                    pass
            for _var_var_21 in os.listdir(_var_var_20):
                _var_var_22 = os.path.join(_var_var_20, _var_var_21)
                if not os.path.isdir(_var_var_22):
                    pass
            _var_var_23 = os.path.join(_var_var_22, DIFFCHECKER_SUBDIR)
            if not os.path.isdir(_var_var_23):
                pass
        _var_var_24 = os.path.join(_var_var_23, _var_var_14)
        if os.path.exists(_var_var_24):
            _var_var_5 = self._read_tracker(_var_var_24)
            _var_var_25 = _var_var_5.get('records', [])
            _var_var_17.extend(_var_var_25)
        except Exception:
            logger.warning(f"Error scanning tracker files: {_var_var_13}")
        return self._cleanup_old_records(_var_var_17)

    def _cleanup_old_records(self, records):
        _var_var_26 = datetime.now() - timedelta(hours=RECORD_EXPIRY_HOURS)
        return records()

    def _compute_hash(content, start_line, end_line):
        _var_var_28 = content.split('\n')
        _var_var_29 = '\n'.join(_var_var_28[max(0, start_line - 1):end_line])
        return hashlib.sha256(_var_var_29.encode()).hexdigest()[:HASH_LENGTH]

    def _extract_snippet(content, start_line, end_line):
        _var_var_28 = content.split('\n')
        _var_var_30 = _var_var_28[max(0, start_line - 1):end_line]
        return '\n'.join(_var_var_30)

    def record_edit(self, filename, old_string, new_string, new_content, original_content, multiple):
        _var_var_31 = resolve_path(filename)
        _var_var_32 = len(new_content.split('\n'))
        _var_var_25 = []
        try:
            if new_string:
                _var_var_33 = self._find_all_positions(new_content, new_string, multiple)
                for _var_var_34, _var_var_35 in _var_var_33:
                    _var_var_36 = self._create_and_save_record(_var_var_31, new_content, _var_var_32, _var_var_34, _var_var_35)
                    if _var_var_36:
                        _var_var_25.append(_var_var_36)
            if old_string and original_content:
                _var_var_37 = original_content.split(old_string)[0]
                _var_var_38 = len(_var_var_37.split('\n'))
                _var_var_34 = min(_var_var_38, _var_var_32)
                _var_var_35 = _var_var_34
            else:
                _var_var_34 = 1
                _var_var_35 = 1
            _var_var_36 = self._create_and_save_record(_var_var_31, new_content, _var_var_32, _var_var_34, _var_var_35)
            if _var_var_36:
                _var_var_25.append(_var_var_36)
            if _var_var_25:
                return _var_var_25
            else:
                pass
            return
        except Exception:
            logger.warning(f"Error recording edit: {_var_var_13}")
            return

    def _find_all_positions(self, content, search_string, find_all):
        _var_var_33 = []
        _var_var_39 = len(search_string.split('\n'))
        if find_all:
            _var_var_40 = 0
            _var_var_41 = content.find(search_string, _var_var_40)
            if _var_var_41 == -1:
                pass
            else:
                _var_var_42 = content[:_var_var_41]
                _var_var_34 = len(_var_var_42.split('\n'))
                _var_var_35 = _var_var_34 + _var_var_39 - 1
                _var_var_33.append((_var_var_34, _var_var_35))
                _var_var_40 = _var_var_41 + len(search_string)
        else:
            _var_var_42 = content.split(search_string)[0]
            _var_var_34 = len(_var_var_42.split('\n'))
            _var_var_35 = _var_var_34 + _var_var_39 - 1
            _var_var_33.append((_var_var_34, _var_var_35))
        return _var_var_33

    def _create_and_save_record(self, normalized_path, new_content, total_lines, start_line, end_line):
        _var_var_43 = max(1, start_line - CONTEXT_LINES)
        _var_var_44 = min(total_lines, end_line + CONTEXT_LINES)
        if _var_var_43 > total_lines:
            _var_var_43 = max(1, total_lines)
        if _var_var_44 < _var_var_43:
            _var_var_44 = _var_var_43
        _var_var_45 = self._compute_hash(new_content, _var_var_43, _var_var_44)
        _var_var_46 = self._extract_snippet(new_content, _var_var_43, _var_var_44)
        _var_var_36 = EditRegionRecord(filename=normalized_path, start_line=_var_var_43, end_line=_var_var_44, content_hash=_var_var_45, timestamp=datetime.now(), session_id=self._session_id, group_id=self._group_id, content_snippet=_var_var_46)
        self._append_record(normalized_path, _var_var_36)
        logger.debug(f"Recorded edit: {os.path.basename(normalized_path)} lines {_var_var_43}-{_var_var_44}, hash={_var_var_45}")
        return _var_var_36

    def record_write(self, filename, content):
        _var_var_31 = resolve_path(filename)
        try:
            _var_var_28 = content.split('\n')
            _var_var_45 = self._compute_hash(content, 1, len(_var_var_28))
            _var_var_46 = self._extract_snippet(content, 1, len(_var_var_28))
            _var_var_36 = EditRegionRecord(filename=_var_var_31, start_line=1, end_line=len(_var_var_28), content_hash=_var_var_45, timestamp=datetime.now(), session_id=self._session_id, group_id=self._group_id, content_snippet=_var_var_46)
            self._append_record(_var_var_31, _var_var_36)
            return _var_var_36
        except Exception:
            logger.warning(f"Error recording write: {_var_var_13}")
            return

    def _append_record(self, filename, record):
        _var_var_47 = self._get_tracker_file(filename)
        with self._lock:
            _var_var_5 = self._read_tracker(_var_var_47)
            _var_var_5['source_file'] = filename
            _var_var_25 = self._cleanup_old_records(_var_var_5.get('records', []))
            _var_var_25.append(record.to_dict())
            _var_var_5['records'] = _var_var_25
            self._write_tracker(_var_var_47, _var_var_5)

    def _find_content_in_file(self, current_content, snippet):
        if not (snippet and snippet.strip()):
            pass
        else:
            _var_var_41 = current_content.find(snippet)
            if _var_var_41 == -1:
                pass
            else:
                _var_var_42 = current_content[:_var_var_41]
                _var_var_34 = len(_var_var_42.split('\n'))
                _var_var_48 = len(snippet.split('\n'))
                _var_var_35 = _var_var_34 + _var_var_48 - 1
        return (_var_var_34, _var_var_35)

    def _update_record_positions(self, filename, updates):
        if not updates:
            return 0
        _var_var_47 = self._get_tracker_file(filename)
        _var_var_49 = 0
        for _var_var_50 in updates:
            with self._lock:
                _var_var_5 = self._read_tracker(_var_var_47)
                _var_var_25 = _var_var_5.get('records', [])
                for _var_var_27 in _var_var_25:
                    _var_var_51 = (_var_var_27.get('start_line'), _var_var_27.get('end_line'), _var_var_27.get('content_hash'))
                    _var_var_52 = _var_var_27.get('group_id', _var_var_27.get('session_id', ''))
                    if _var_var_52 == self._group_id:
                        if _var_var_51 in _var_var_50:
                            _var_var_53, _var_var_54, _var_var_55 = _var_var_50[_var_var_51]
                            _var_var_27['start_line'] = _var_var_53
                            _var_var_27['end_line'] = _var_var_54
                            _var_var_27['content_hash'] = _var_var_55
                            _var_var_49 += 1
                if _var_var_49 > 0:
                    _var_var_5['records'] = _var_var_25
                    self._write_tracker(_var_var_47, _var_var_5)
        return _var_var_49

    def _remove_stale_records(self, filename, stale_records):
        if not stale_records:
            return 0
        _var_var_47 = self._get_tracker_file(filename)
        _var_var_57 = 0
        for _var_var_58 in stale_records:
            with self._lock:
                _var_var_5 = self._read_tracker(_var_var_47)
                _var_var_25 = _var_var_5.get('records', [])
                _var_var_59 = []
                for _var_var_27 in _var_var_25:
                    _var_var_51 = (_var_var_27.get('start_line'), _var_var_27.get('end_line'), _var_var_27.get('content_hash'))
                    _var_var_52 = _var_var_27.get('group_id', _var_var_27.get('session_id', ''))
                    if _var_var_52 == self._group_id:
                        if _var_var_51 in _var_var_58:
                            _var_var_57 += 1
                    _var_var_59.append(_var_var_27)
                if _var_var_57 > 0:
                    _var_var_5['records'] = _var_var_59
                    self._write_tracker(_var_var_47, _var_var_5)
        return _var_var_57

    def check_conflicts(self, filename, current_content):
        _var_var_31 = resolve_path(filename)
        _var_var_60 = []
        _var_var_61 = []
        _var_var_62 = []
        _var_var_17 = self._read_merged_records(filename)
        _var_var_63 = set(self._get_ancestor_session_ids())
        for _var_var_64 in _var_var_17:
            try:
                _var_var_36 = EditRegionRecord.from_dict(_var_var_64)
                if _var_var_36.group_id != self._group_id:
                    pass
                if _var_var_36.session_id not in _var_var_63:
                    pass
                _var_var_65 = self._compute_hash(current_content, _var_var_36.start_line, _var_var_36.end_line)
                if _var_var_65 == _var_var_36.content_hash:
                    pass
                _var_var_66 = None
                if _var_var_36.content_snippet:
                    _var_var_66 = self._find_content_in_file(current_content, _var_var_36.content_snippet)
                if _var_var_66:
                    _var_var_53, _var_var_54 = _var_var_66
                    _var_var_55 = self._compute_hash(current_content, _var_var_53, _var_var_54)
                    _var_var_61.append((_var_var_64, _var_var_53, _var_var_54, _var_var_55))
                else:
                    _var_var_67 = self._find_conflicting_session(_var_var_17, _var_var_36.start_line, _var_var_36.end_line, _var_var_65)
                    if _var_var_67 == 'unknown':
                        _var_var_68 = self._is_overwritten_by_same_group(_var_var_17, _var_var_36, _var_var_63)
                        if _var_var_68:
                            _var_var_62.append(_var_var_64)
                    _var_var_60.append(ConflictInfo(filename=_var_var_31, start_line=_var_var_36.start_line, end_line=_var_var_36.end_line, original_hash=_var_var_36.content_hash, current_hash=_var_var_65, original_session_id=_var_var_36.session_id, modified_at=_var_var_36.timestamp, conflicting_session_id=_var_var_67))
            except Exception:
                logger.warning(f"Error checking record: {_var_var_13}")
        if _var_var_61:
            self._update_record_positions(_var_var_31, _var_var_61)
        if _var_var_62:
            self._remove_stale_records(_var_var_31, _var_var_62)
        return _var_var_60

    def _find_conflicting_session(self, records, start_line, end_line, current_hash):
        for _var_var_64 in records:
            try:
                _var_var_36 = EditRegionRecord.from_dict(_var_var_64)
                if _var_var_36.group_id == self._group_id:
                    pass
                _var_var_69 = _var_var_36.start_line <= end_line and _var_var_36.end_line >= start_line
                _var_var_70 = _var_var_36.content_hash == current_hash
                if _var_var_69 and _var_var_70:
                    pass
                else:
                    pass
            except Exception:
                pass
        return 'unknown'

    def _is_overwritten_by_same_group(self, records, target_record, ancestor_session_ids):
        for _var_var_64 in records:
            try:
                _var_var_36 = EditRegionRecord.from_dict(_var_var_64)
                if _var_var_36.group_id != self._group_id:
                    pass
                if _var_var_36.session_id not in ancestor_session_ids:
                    pass
                if _var_var_36.start_line == target_record.start_line:
                    if not _var_var_36.end_line == target_record.end_line or _var_var_36.content_hash == target_record.content_hash:
                        pass
                if _var_var_36.timestamp > target_record.timestamp:
                    if _var_var_36.start_line <= target_record.end_line:
                        if _var_var_36.end_line >= target_record.start_line:
                            return True
            except Exception:
                pass
        return False

    def clear_conflicts(self, conflicts):
        if not conflicts:
            return 0
        _var_var_71 = 0
        _var_var_72 = {}
        for _var_var_73 in conflicts:
            if _var_var_73.filename not in _var_var_72:
                _var_var_72[_var_var_73.filename] = []
            _var_var_72[_var_var_73.filename].append(_var_var_73)
        for _var_var_74, _var_var_75 in _var_var_72.items():
            _var_var_47 = self._get_tracker_file(_var_var_74)
            with self._lock:
                _var_var_5 = self._read_tracker(_var_var_47)
                _var_var_25 = _var_var_5.get('records', [])
                for _var_var_58 in _var_var_75:
                    _var_var_59 = []
                    for _var_var_27 in _var_var_25:
                        _var_var_51 = (_var_var_27.get('start_line'), _var_var_27.get('end_line'), _var_var_27.get('content_hash'))
                        _var_var_52 = _var_var_27.get('group_id', _var_var_27.get('session_id', ''))
                        if _var_var_52 == self._group_id:
                            if _var_var_51 in _var_var_58:
                                _var_var_71 += 1
                        _var_var_59.append(_var_var_27)
                    if len(_var_var_59) != len(_var_var_25):
                        _var_var_5['records'] = _var_var_59
                        self._write_tracker(_var_var_47, _var_var_5)
                    return list
            return _var_var_71

    def check_all_tracked_files(self):
        _var_var_77 = []
        try:
            if not os.path.exists(self._tracker_dir):
                return []
        _var_var_63 = set(self._get_ancestor_session_ids())
        for _var_var_74 in os.listdir(self._tracker_dir):
            if not _var_var_74.endswith('.json'):
                pass
        if _var_var_74 in (GROUP_SESSIONS_FILE, SESSION_TREE_FILE):
            pass
        _var_var_47 = os.path.join(self._tracker_dir, _var_var_74)
        _var_var_5 = self._read_tracker(_var_var_47)
        _var_var_25 = _var_var_5.get('records', [])
        for _var_var_78 in _var_var_25:
            if not _var_var_78:
                pass
        _var_var_79 = _var_var_5.get('source_file', '')
        if not (_var_var_79 and os.path.exists(_var_var_79)):
            pass
        else:
            try:
                with open(_var_var_79, 'r', encoding='utf-8', errors='ignore') as _var_var_11:
                    _var_var_80 = _var_var_11.read()
                _var_var_60 = self.check_conflicts(_var_var_79, _var_var_80)
                _var_var_77.extend(_var_var_60)
            except Exception:
                logger.debug(f"Error checking file {_var_var_79}: {_var_var_13}")
        except Exception:
            logger.warning(f"Error checking all tracked files: {_var_var_13}")
        return _var_var_77
    session_id = ('return', str)()
    group_id = ('return', str)()
    _compute_hash = ('content', str, 'start_line', int, 'end_line', int, 'return', str)()
    _extract_snippet = ('content', str, 'start_line', int, 'end_line', int, 'return', str)()