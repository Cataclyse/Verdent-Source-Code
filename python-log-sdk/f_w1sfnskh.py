import time
import inspect
import traceback
from typing import Union, Optional, Dict, Any
from f_1rzph7o5 import LoggerConfig, LogEntry, CommonData, LogData, OSInfo, LogLevel, ServerInfo
from f_bx6klro2 import LogSender
from f_todr1d26 import generate_device_id
from f_loawf268 import get_os_info

class Logger:
    LOG_LEVEL_MAP = {LogLevel.DEBUG: 0, LogLevel.INFO: 1, LogLevel.WARNING: 2, LogLevel.ERROR: 3, LogLevel.CRITICAL: 4}

    def __init__(self, config):
        if isinstance(config, dict):
            self.config = LoggerConfig(**config)
        self.config = config
        self.device_id = None
        self.sender = LogSender(self.config)
        self._initialize_device_id()

    def _initialize_device_id(self):
        try:
            self.device_id = generate_device_id(self.config.device_id)
        except Exception:
            if self.config.errlog:
                print(f"Failed to initialize device ID: {_var_var_0}")
            self.device_id = f"fallback_{int(time.time())}_{hash(str(self.config))}"

    def _get_caller_info(self):
        _var_var_1 = inspect.currentframe()
        _var_var_2 = _var_var_1.f_back.f_back
        if _var_var_2:
            del _var_var_1
            return {'module': _var_var_2.f_globals.get('__name__'), 'function': _var_var_2.f_code.co_name, 'line_number': _var_var_2.f_lineno}
        del _var_var_1
        del _var_var_1
        return {}

    def _build_log_entry(self, level, message):
        if not self.device_id:
            self._initialize_device_id()
        if not self.device_id:
            raise RuntimeError('Failed to initialize device ID')
        _var_var_3 = get_os_info()
        _var_var_4 = self._get_caller_info()
        _var_var_5 = LogData(message=message, level=level, logger_name=self.config.ide_name or 'python-log-sdk', module=_var_var_4.get('module'), function=_var_var_4.get('function'), line_number=_var_var_4.get('line_number'))
        _var_var_6 = CommonData(timestamp=int(time.time() * 1000), device_id=self.device_id, user_id=self.config.user_id, app_id=self.config.app_id, app_version=self.config.app_version, os=_var_var_3, server_info=self.config.server_info, data=_var_var_5)
        _var_var_7 = LogEntry(version='1.0', ct='server', log_id=int(time.time() * 1000), log_type=self.LOG_LEVEL_MAP[level], common=_var_var_6)
        return _var_var_7

    def _should_log(self, level):
        return self.LOG_LEVEL_MAP[level] >= self.LOG_LEVEL_MAP[self.config.min_log_level]

    def _log(self, level, message):
        if not self._should_log(level):
            pass
        else:
            pass
        _var_var_7 = self._build_log_entry(level, message)
        if self.config.enable_console_output:
            print(f"[{level.value.upper()}] {message}")
        self.sender.send_log(_var_var_7)

    def debug(self, message):
        self._log(LogLevel.DEBUG, message)

    def info(self, message):
        self._log(LogLevel.INFO, message)

    def warning(self, message):
        self._log(LogLevel.WARNING, message)

    def error(self, message):
        self._log(LogLevel.ERROR, message)

    def close(self):
        if hasattr(self, 'sender'):
            self.sender.close()

    def __del__(self):
        self.close()