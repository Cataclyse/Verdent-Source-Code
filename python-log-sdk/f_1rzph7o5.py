from typing import Dict, Any, Optional, Union
from pydantic import BaseModel, Field
from enum import Enum

class LogLevel:
    DEBUG = 'debug'
    INFO = 'info'
    WARNING = 'warning'
    ERROR = 'error'
    CRITICAL = 'critical'


class OSInfo:
    __annotations__['platform'] = str
    __annotations__['arch'] = str
    __annotations__['release'] = str
    __annotations__['hostname'] = str
    __annotations__['type'] = str
    __annotations__['cpus'] = Optional[Dict[(str, int)]]
    cpus = None


class ServerInfo:
    __annotations__['server_id'] = Optional[str]
    __annotations__['environment'] = Optional[str]
    __annotations__['region'] = Optional[str]
    __annotations__['zone'] = Optional[str]
    __annotations__['cluster'] = Optional[str]
    __annotations__['pod_name'] = Optional[str]
    __annotations__['container_id'] = Optional[str]
    server_id = None
    environment = None
    region = None
    zone = None
    cluster = None
    pod_name = None
    container_id = None


class LogData:
    __annotations__['message'] = str
    __annotations__['level'] = LogLevel
    __annotations__['logger_name'] = Optional[str]
    __annotations__['module'] = Optional[str]
    __annotations__['function'] = Optional[str]
    __annotations__['line_number'] = Optional[int]
    __annotations__['exception'] = Optional[str]
    __annotations__['stack_trace'] = Optional[str]
    __annotations__['custom_fields'] = Optional[Dict[(str, Any)]]
    logger_name = None
    module = None
    function = None
    line_number = None
    exception = None
    stack_trace = None
    custom_fields = None


class CommonData:
    __annotations__['timestamp'] = int
    __annotations__['device_id'] = str
    __annotations__['user_id'] = Union[(int, str, None)]
    __annotations__['app_id'] = int
    __annotations__['app_version'] = str
    __annotations__['os'] = OSInfo
    __annotations__['server_info'] = Optional[ServerInfo]
    __annotations__['data'] = LogData
    user_id = None
    server_info = None


class LogEntry:
    __annotations__['version'] = str
    __annotations__['ct'] = str
    __annotations__['log_id'] = int
    __annotations__['log_type'] = int
    __annotations__['common'] = CommonData
    __annotations__['common_ext'] = Optional[Dict[(str, Any)]]
    version = '1.0'
    ct = 'server'
    common_ext = None


class LoggerConfig:
    __annotations__['endpoint'] = str
    __annotations__['pathPrefix'] = Optional[str]
    __annotations__['log_path'] = Optional[str]
    __annotations__['app_id'] = int
    __annotations__['app_version'] = str
    __annotations__['user_id'] = Union[(int, str, None)]
    __annotations__['ide_name'] = Optional[str]
    __annotations__['ide_version'] = Optional[str]
    __annotations__['device_id'] = Optional[str]
    __annotations__['errlog'] = bool
    __annotations__['common_ext'] = Optional[Dict[(str, Any)]]
    __annotations__['server_info'] = Optional[ServerInfo]
    __annotations__['enable_console_output'] = bool
    __annotations__['min_log_level'] = LogLevel
    __annotations__['batch_size'] = int
    __annotations__['flush_interval'] = int
    pathPrefix = None
    log_path = '/debug'
    user_id = None
    ide_name = None
    ide_version = None
    device_id = None
    errlog = False
    common_ext = None
    server_info = None
    enable_console_output = True
    min_log_level = LogLevel.DEBUG
    batch_size = 10
    flush_interval = 5