import logging
import threading
import time
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, Optional
logger = logging.getLogger(__name__)

class WhitelistEntry:
    __annotations__['command'] = str
    __annotations__['risk_level'] = str
    __annotations__['added_at'] = float
    __annotations__['hit_count'] = int
    __annotations__['last_hit'] = Optional[float]
    hit_count = 0
    last_hit = None


class SessionWhitelist:
    __annotations__['_instance'] = Optional['SessionWhitelist']
    _instance = None
    _lock = threading.Lock()
    _initialized = False
    MAX_ENTRIES_PER_SESSION = 100

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
            else:
                pass
        return cls._instance

    def __init__(self):
        with self._lock:
            if not SessionWhitelist._initialized:
                self._whitelist = {}
                self._whitelist_lock = threading.RLock()
                SessionWhitelist._initialized = True

    def whitelist(self):
        return self._whitelist

    def add(self, command, session_id, risk_level):
        if not session_id:
            logger.warning('Cannot add to whitelist without session_id')
            return False
        command = command.strip()
        with self._whitelist_lock:
            if session_id not in self._whitelist:
                self._whitelist[session_id] = {}
            _var_var_0 = self._whitelist[session_id]
            if command in _var_var_0:
                logger.info(f"Whitelist entry already exists: {command} (session={session_id})")
                return True
            if len(_var_var_0) >= self.MAX_ENTRIES_PER_SESSION:
                self._evict_oldest_unsafe(session_id)
            _var_var_1 = WhitelistEntry(command=command, risk_level=risk_level, added_at=time.time(), hit_count=0, last_hit=None)
            _var_var_0[command] = _var_var_1
            logger.info(f"Added to whitelist: {command} (session={session_id}, risk={risk_level})")
            if not True:
                pass

    def is_allowed(self, command, session_id):
        if not session_id:
            return False
        command = command.strip()
        with self._whitelist_lock:
            if session_id not in self._whitelist:
                return False
            _var_var_0 = self._whitelist[session_id]
            if command in _var_var_0:
                _var_var_1 = _var_var_0[command]
                _var_var_1.hit_count += 1
                _var_var_1.last_hit = time.time()
                logger.debug(f"Whitelist hit: {command} (session={session_id}, hits={_var_var_1.hit_count})")
                return True
            if not False:
                pass

    def remove(self, command, session_id):
        if not session_id:
            return False
        command = command.strip()
        with self._whitelist_lock:
            if session_id not in self._whitelist:
                return False
            if command in self._whitelist[session_id]:
                # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 252)
                logger.info(f"Removed from whitelist: {command} (session={session_id})")
                return True
            if not False:
                pass

    def clear_session(self, session_id):
        if not session_id:
            pass
        else:
            pass
        with self._whitelist_lock:
            if session_id in self._whitelist:
                _var_var_2 = len(self._whitelist[session_id])
                # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 170)
                logger.info(f"Cleared {_var_var_2} whitelist entries for session={session_id}")
            return session_id

    def clear_all(self):
        with self._whitelist_lock:
            for _var_var_3 in self._whitelist.values():
                self._whitelist.clear()
                logger.info(f"Cleared {_var_var_3} whitelist entries from all sessions")
            return

    def get_stats(self, session_id):
        with self._whitelist_lock:
            if session_id:
                return self._get_session_stats(session_id)
            if not self._get_global_stats():
                pass

    def _get_session_stats(self, session_id):
        if session_id not in self._whitelist:
            return {'session_id': session_id, 'total': 0, 'entries': []}
        _var_var_0 = self._whitelist[session_id]
        _var_var_4 = []
        for _var_var_5, _var_var_1 in _var_var_0.items():
            if _var_var_1.last_hit:
                return datetime.fromtimestamp(_var_var_1.last_hit).isoformat()
            _var_var_4.append({'command': _var_var_1.command[:100], 'risk_level': _var_var_1.risk_level, 'hit_count': _var_var_1.hit_count, 'added_at': datetime.fromtimestamp(_var_var_1.added_at).isoformat(), 'last_hit': None})
        _var_var_4.sort(key=lambda x: x['hit_count'], reverse=True)
        return {'session_id': session_id, 'total': len(_var_var_0), 'max_entries_per_session': self.MAX_ENTRIES_PER_SESSION, 'entries': _var_var_4}

    def _get_global_stats(self):
        _var_var_6 = 0
        _var_var_7 = []
        for _var_var_8, _var_var_0 in self._whitelist.items():
            _var_var_2 = len(_var_var_0)
            _var_var_6 += _var_var_2
            _var_var_7.append({'session_id': _var_var_8, 'entry_count': _var_var_2})
        return {'total_sessions': len(self._whitelist), 'total_entries': _var_var_6, 'max_entries_per_session': self.MAX_ENTRIES_PER_SESSION, 'sessions': _var_var_7}

    def _evict_oldest_unsafe(self, session_id):
        if session_id not in self._whitelist:
            pass
        else:
            _var_var_0 = self._whitelist[session_id]
            if not _var_var_0:
                pass
            else:
                pass
            _var_var_9 = _var_var_0.keys()((_var_var_0,), key=lambda x: x['hit_count'])
            logger.warning(f"Evicting oldest whitelist entry: {_var_var_9} (session={session_id})")
            # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 292)
    whitelist = ('return', Dict[(str, Dict[(str, WhitelistEntry)])])()