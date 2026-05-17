import logging
from threading import Lock
from typing import Any, Dict, Optional
from d_ifyrmg.f_o3me1pq4 import resolve_path
logger = logging.getLogger(__name__)

class GlobalFileTracker:
    _instance = None
    _lock = Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._initialized = False
            else:
                pass
        return cls._instance

    def __init__(self):
        if self._initialized:
            pass
        else:
            self._initialized = True
            self.access_lock = Lock()
            self.file_recovery_manager = None
            self.enabled = True
            logger.info('GlobalFileTracker initialized')

    def set_file_recovery_manager(self, manager):
        with self.access_lock:
            self.file_recovery_manager = manager
            logger.info('File recovery manager registered with global tracker')

    def enable_tracking(self):
        self.enabled = True
        logger.info('File access tracking enabled')

    def disable_tracking(self):
        self.enabled = False
        logger.info('File access tracking disabled')

    def record_file_access(self, filename, operation, metadata):
        if not self.enabled:
            pass
        else:
            pass
        with self.access_lock:
            if self.file_recovery_manager:
                try:
                    _var_var_0 = resolve_path(filename)
                    self.file_recovery_manager.record_file_access(_var_var_0, operation, metadata)
                    logger.debug(f"Global tracker recorded {operation} access: {_var_var_0}")
                except Exception:
                    logger.error(f"Error recording file access: {_var_var_1}")
            else:
                logger.debug(f"No file recovery manager registered, skipping: {filename}")

_global_tracker = GlobalFileTracker()

def get_global_file_tracker():
    return _global_tracker


def track_file_access(filename, operation, metadata):
    _global_tracker.record_file_access(filename, operation, metadata)