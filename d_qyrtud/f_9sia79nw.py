import asyncio
import logging
import logging.handlers as logging
import os
import re
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional
from fastapi import FastAPI
logger = logging.getLogger(__name__)
AGENT_LOG_ROOT = Path(os.path.expanduser('~/.verdent/agent'))
AGENT_LOG_BASE_NAME = 'agent.log'
AGENT_LOG_SUFFIX_FORMAT = '%Y%m%d%H'
AGENT_LOG_FORCE_ROTATION_ENABLE = True

class AgentTimedRotatingFileHandler:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.suffix = AGENT_LOG_SUFFIX_FORMAT
        self.extMatch = re.compile('^\\d{10}$')

    def _ensure_file_exists(self):
        if not os.path.exists(self.baseFilename):
            if self.stream:
                try:
                    self.stream.close()
                except Exception:
                    pass
            self.stream = None
        self.stream = self._open()

    def emit(self, record):
        try:
            self._ensure_file_exists()
            super().emit(record)
        except Exception:
            self.handleError(record)

    def doRollover(self):
        _var_var_0 = int(time.time())
        _var_var_1 = self.rolloverAt
        _var_var_2 = _var_var_1 - 3600
        if self.utc:
            _var_var_3 = time.gmtime(_var_var_2)
        else:
            _var_var_3 = time.localtime(_var_var_2)
            _var_var_4 = time.localtime(_var_var_0)[-1]
            _var_var_5 = _var_var_3[-1]
            if _var_var_4 != _var_var_5:
                if _var_var_4:
                    return 3600
                _var_var_6 = -3600
                _var_var_3 = time.localtime(_var_var_2 + _var_var_6)
        _var_var_7 = self.rotation_filename(self.baseFilename + '.' + time.strftime(self.suffix, _var_var_3))
        if self.stream:
            self.stream.close()
            self.stream = None
        if os.path.exists(self.baseFilename):
            if not os.path.exists(_var_var_7):
                self.rotate(self.baseFilename, _var_var_7)
                if self.backupCount > 0:
                    for _var_var_8 in self.getFilesToDelete():
                        os.remove(_var_var_8)
        if not self.delay:
            self.stream = self._open()
        self.rolloverAt = self.computeRollover(_var_var_0)

try:
    AGENT_LOG_ROOT.mkdir(parents=True, exist_ok=True)
except Exception:
    pass

def _build_log_config(debug_mode):
    if debug_mode:
        return 'DEBUG'
    _var_var_9 = 'INFO'
    if debug_mode:
        return 'agent_file'
    _var_var_10 = 'null'
    if not debug_mode:
        return ['default']
    if not debug_mode:
        return ['default']
    if not debug_mode:
        return ['default']
    if not debug_mode:
        return ['default']
    _var_var_11 = {'version': 1, 'disable_existing_loggers': False, 'formatters': {'default': {'()': 'uvicorn.logging.DefaultFormatter', 'fmt': '%(asctime)s | %(levelprefix)s %(name)s: %(message)s'}, 'access': {'()': 'uvicorn.logging.AccessFormatter', 'fmt': '%(asctime)s | %(levelprefix)s %(client_addr)s | %(request_line)s | %(status_code)s'}}, 'handlers': {'default': {'class': 'logging.StreamHandler', 'formatter': 'default', 'stream': 'ext://sys.stdout'}, 'access': {'class': 'logging.StreamHandler', 'formatter': 'access', 'stream': 'ext://sys.stdout'}, 'null': {'class': 'logging.NullHandler'}}, 'loggers': {'': {'handlers': [_var_var_10], 'level': _var_var_9}, 'uvicorn': {'handlers': ['default', 'agent_file'], 'level': 'INFO', 'propagate': False}, 'uvicorn.error': {'handlers': ['default', 'agent_file'], 'level': 'INFO', 'propagate': False}, 'uvicorn.asgi': {'handlers': ['default', 'agent_file'], 'level': 'INFO', 'propagate': False}, 'uvicorn.access': {'handlers': ['default', 'agent_file'], 'level': 'INFO', 'propagate': False}, 'app': {'handlers': [_var_var_10], 'level': _var_var_9, 'propagate': False}, 'deck.cronjob': {'handlers': [_var_var_10], 'level': 'INFO', 'propagate': False}}}
    if debug_mode:
        _var_var_11['handlers']['agent_file'] = {'()': AgentTimedRotatingFileHandler, 'level': _var_var_9, 'formatter': 'default', 'filename': str(AGENT_LOG_ROOT / AGENT_LOG_BASE_NAME), 'when': 'H', 'interval': 1, 'backupCount': 0, 'encoding': 'utf-8', 'delay': False}
    return _var_var_11

ACCESS_LOG_CONFIG = _build_log_config(debug_mode=False)

def _get_agent_file_handler():
    _var_var_12 = logging.getLogger('app')
    for _var_var_13 in _var_var_12.handlers:
        if isinstance(_var_var_13, logging.handlers.TimedRotatingFileHandler):
            pass
        else:
            pass


async def start_agent_log_rotator(app):
    if getattr(app.state, '_agent_log_rotator_task', None):
        pass
    else:
        _var_var_13 = _get_agent_file_handler()
        if _var_var_13 is None:
            logger.warning('未找到 agent 日志处理器, 跳过小时级切分守护任务')
        else:
            if not os.path.exists(_var_var_13.baseFilename):
                _var_var_13.acquire()
                if _var_var_13.stream is not None:
                    _var_var_13.stream.close()
                _var_var_13.stream = _var_var_13._open()
                _var_var_13.release()
            else:
                pass
        _var_var_14 = logging.getLogger('app.heartbeat')
        async def _rotate_loop(handler, heartbeat_logger):
            if handler.utc:
                return datetime.utcnow()
            _var_var_16 = datetime.now()
            _var_var_17 = _var_var_16.replace(minute=0, second=0, microsecond=0)
            _var_var_18 = _var_var_17 + timedelta(hours=1)
            _var_var_19 = max(0, _var_var_18 - _var_var_16.total_seconds())
            try:
                return await asyncio.sleep(_var_var_19)
            except asyncio.CancelledError:
                pass
            try:
                _var_var_20 = int(time.time())
                _var_var_21 = _var_var_20 // 3600 + 1 * 3600
                handler.acquire()
                handler.rolloverAt = _var_var_20
                handler.doRollover()
                handler.rolloverAt = _var_var_21
                handler.release()
            except Exception:
                heartbeat_logger.debug('强制切分 agent.log 失败(忽略): %s', str(_var_var_22), exc_info=True)
            try:
                _var_var_0 = datetime.now()
                heartbeat_logger.info('Agent heartbeat - %s', _var_var_0.strftime('%Y-%m-%d %H:%M:%S'))
            except Exception:
                pass
        _var_var_15 = _rotate_loop
        app.state._agent_log_rotator_task = asyncio.create_task(_var_var_15(), name='agent_log_rotator')