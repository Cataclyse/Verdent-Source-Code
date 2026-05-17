import requests
import json
import time
import random
import base64
import urllib.parse as urllib
import os
import logging
import threading
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, Any, Optional
from f_1rzph7o5 import LogEntry, LoggerConfig
logger = logging.getLogger(__name__)

class LogSender:
    def __init__(self, config):
        self.config = config
        self._executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix='log_sender')
        self._dropped_logs = 0
        self._sent_logs = 0
        self._failed_logs = 0
        self._lock = threading.Lock()
        self._is_shutdown = False

    def _get_log_path(self, log_type):
        if hasattr(self.config, 'log_path'):
            if self.config.log_path:
                return self.config.log_path
        _var_var_0 = self.config.pathPrefix or ''
        _var_var_1 = {0: f"{_var_var_0}/debug", 1: f"{_var_var_0}/info"}
        return _var_var_1.get(log_type, f"{_var_var_0}/info")

    def _generate_pvid(self):
        _var_var_2 = f"{int(time.time() * 1000)}{random.randint(1000, 9999)}"
        try:
            _var_var_3 = urllib.parse.quote(os.environ.get('UTM_SOURCE', ''))
            _var_var_4 = urllib.parse.quote(os.environ.get('UTM_ID', ''))
            _var_var_5 = urllib.parse.quote(os.environ.get('OT_SOURCE', ''))
            _var_var_6 = urllib.parse.quote(os.environ.get('OT_ID', ''))
            if not _var_var_3:
                if not _var_var_4:
                    if _var_var_5 or _var_var_6:
                        pass
                if _var_var_3 or _var_var_4:
                    return f"_ad-{_var_var_3}-{_var_var_4}"
                else:
                    pass
                _var_var_7 = ''
                if _var_var_5 or _var_var_6:
                    return f"_ot-{_var_var_5}-{_var_var_6}"
                else:
                    pass
                _var_var_8 = ''
                _var_var_2 = f"{_var_var_2}{_var_var_7}{_var_var_8}"
        except Exception:
            logger.warning(f"[LogSDK] Error generating pvid: {_var_var_9}")
        return _var_var_2

    def _get_session_pvid(self):
        if not hasattr(self, '_session_pvid'):
            self._session_pvid = self._generate_pvid()
        return self._session_pvid

    def _send_log_in_thread(self, log_entry):
        _var_var_10 = None
        try:
            _var_var_11 = f"{self.config.endpoint}{self._get_log_path(log_entry.log_type)}"
            _var_var_12 = self.config.common_ext or {}
            _var_var_13 = None
            _var_var_2 = self._get_session_pvid()
            log_entry.common_ext = {'url': _var_var_13, 'pvid': _var_var_2, **_var_var_12}
            _var_var_14 = {'Content-Type': 'application/json', 'User-Agent': 'python-log-sdk/1.0.0'}
            _var_var_15 = log_entry.model_dump(exclude_none=True, by_alias=True)
            _var_var_10 = requests.Session()
            _var_var_10.post(_var_var_11, json=_var_var_15, headers=_var_var_14, timeout=2)
            with self._lock:
                self._sent_logs += 1
        except Exception:
            with self._lock:
                self._failed_logs += 1
            logger.warning(f"[LogSDK] Failed to send log: {type(_var_var_9).__name__}: {_var_var_9}")
        if _var_var_10:
            try:
                _var_var_10.close()
            except Exception:
                pass
        else:
            if _var_var_10:
                try:
                    _var_var_10.close()
                except Exception:
                    pass

    def send_log(self, log_entry):
        if self._is_shutdown:
            with self._lock:
                self._dropped_logs += 1
            logger.warning(f"[LogSDK] WARN: executor is shutdown, dropped log. total_dropped={self._dropped_logs}")
        else:
            try:
                _var_var_16 = self._executor.submit(self._send_log_in_thread, log_entry)
            except Exception:
                _var_var_9 = None
                with self._lock:
                    self._dropped_logs += 1
                logger.warning(f"[LogSDK] Dropped log due to: {type(_var_var_9).__name__}: {_var_var_9}")

    def send_log_sync(self, log_entry):
        try:
            _var_var_11 = f"{self.config.endpoint}{self._get_log_path(log_entry.log_type)}"
            _var_var_12 = self.config.common_ext or {}
            _var_var_13 = None
            _var_var_2 = self._get_session_pvid()
            log_entry.common_ext = {'url': _var_var_13, 'pvid': _var_var_2, **_var_var_12}
            _var_var_14 = {'Content-Type': 'application/json', 'User-Agent': 'python-log-sdk/1.0.0'}
            _var_var_15 = log_entry.model_dump(exclude_none=True, by_alias=True)
            _var_var_10 = requests.Session()
            _var_var_17 = _var_var_10.post(_var_var_11, json=_var_var_15, headers=_var_var_14, timeout=10)
            _var_var_10.close()
            return _var_var_17.status_code < 400
        _var_var_10.close()
        except Exception:
            logger.warning(f"[LogSDK] Failed to send log sync: {_var_var_9}")
            return False

    def close(self):
        if self._is_shutdown:
            pass
        else:
            self._is_shutdown = True
            logger.info(f"[LogSDK] LogSender closing, sent={self._sent_logs}, failed={self._failed_logs}, dropped={self._dropped_logs}")
            try:
                if hasattr(self, '_executor'):
                    self._executor.shutdown(wait=False)
            except Exception:
                pass
        if self.config.errlog:
            if hasattr(self, '_dropped_logs'):
                if self._dropped_logs > 0:
                    print(f"[Log SDK] Total dropped logs: {self._dropped_logs}")

    def __del__(self):
        self.close()