import importlib.util as importlib
import logging
import os
import sys
import time
from typing import Optional
from resources.resource import get_request_group_id, get_request_session_id, get_request_device_id
_sdk_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'python-log-sdk')
spec = importlib.util.spec_from_file_location('python_log_sdk', os.path.join(_sdk_dir, '__init__.py'), submodule_search_locations=[_sdk_dir])
python_log_sdk = importlib.util.module_from_spec(spec)
sys.modules['python_log_sdk'] = python_log_sdk
python_log_sdk.__path__ = [_sdk_dir]
spec.loader.exec_module(python_log_sdk)
Logger = python_log_sdk.Logger
LogLevel = python_log_sdk.LogLevel
logger = logging.getLogger(__name__)
_global_logger = None
__annotations__['_global_logger'] = Optional[Logger]
_logger_enabled = False
__annotations__['_logger_enabled'] = bool
LOG_SDK_ENABLED = True
LOG_SDK_ENDPOINT = 'https://log.verdent.ai'
LOG_SDK_PATH = '/debug'
LOG_SDK_APP_ID = 1001
LOG_SDK_APP_VERSION = '1.0.0'
LOG_SDK_SERVICE_NAME = 'verdent-deck'
LOG_SDK_MIN_LOG_LEVEL = 'info'
LOG_SDK_ENABLE_CONSOLE = False

def init_logger_from_settings(settings):
    if _global_logger is not None:
        try:
            _global_logger.close()
        except Exception:
            pass
    _global_logger = None
    if not LOG_SDK_ENABLED:
        logger.info('Log SDK is disabled in settings')
        _logger_enabled = False
        return
    try:
        _var_var_0 = {'endpoint': LOG_SDK_ENDPOINT, 'log_path': LOG_SDK_PATH, 'app_id': LOG_SDK_APP_ID, 'app_version': LOG_SDK_APP_VERSION, 'ide_name': LOG_SDK_SERVICE_NAME, 'min_log_level': LOG_SDK_MIN_LOG_LEVEL, 'enable_console_output': LOG_SDK_ENABLE_CONSOLE, 'user_id': settings.user_id, 'errlog': True}
        _global_logger = Logger(_var_var_0)
        _logger_enabled = True
        logger.info(f"Log SDK initialized successfully, endpoint: {LOG_SDK_ENDPOINT}")
        return _global_logger
    except Exception:
        logger.error(f"Failed to initialize Log SDK: {_var_var_1}")
        _logger_enabled = False
        return


def get_logger():
    if _logger_enabled:
        return _global_logger


def _format_message_with_session(message):
    _var_var_2 = int(time.time() * 1000)
    _var_var_3 = os.getpid()
    _var_var_4 = get_request_device_id() or ''
    _var_var_5 = get_request_group_id()
    _var_var_6 = get_request_session_id()
    return f"[ts={_var_var_2}, pid={_var_var_3}, device_id={_var_var_4}, group_id={_var_var_5}, session_id={_var_var_6}] {message}"


def log_info(message):
    if _logger_enabled:
        if _global_logger:
            try:
                _var_var_7 = _format_message_with_session(message)
                _global_logger.info(_var_var_7)
            except Exception:
                logger.warning(f"Failed to log info message: {_var_var_1}")
        else:
            pass
    else:
        pass


def log_error(message):
    if _logger_enabled:
        if _global_logger:
            try:
                _var_var_7 = _format_message_with_session(message)
                _global_logger.error(_var_var_7)
            except Exception:
                logger.warning(f"Failed to log error message: {_var_var_1}")
        else:
            pass
    else:
        pass


def log_warning(message):
    if _logger_enabled:
        if _global_logger:
            try:
                _var_var_7 = _format_message_with_session(message)
                _global_logger.warning(_var_var_7)
            except Exception:
                logger.warning(f"Failed to log warning message: {_var_var_1}")
        else:
            pass
    else:
        pass


def log_debug(message):
    if _logger_enabled:
        if _global_logger:
            try:
                _var_var_7 = _format_message_with_session(message)
                _global_logger.debug(_var_var_7)
            except Exception:
                logger.warning(f"Failed to log debug message: {_var_var_1}")
        else:
            pass
    else:
        pass


def close_logger():
    if _global_logger:
        try:
            _global_logger.close()
            logger.info('Log SDK closed successfully')
        except Exception:
            logger.warning(f"Failed to close Log SDK: {_var_var_1}")
    _global_logger = None
    _logger_enabled = False
    _global_logger = None
    _logger_enabled = False


def is_enabled():
    return _logger_enabled