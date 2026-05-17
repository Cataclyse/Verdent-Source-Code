import asyncio
import locale
import os
import tempfile
import threading
import time
from collections import defaultdict
from typing import Any, Dict, List, Optional
import psutil
from dynamic_env_status import is_windows_os, get_null_device
from d_66v23w.d_z45ic1.f_1rzph7o5 import ALERT_THRESHOLDS, DANGEROUS_ENV_VARS, MONITORING_INTERVALS, SECURE_PATH_DIRS, BashError, BashErrorType, ExecutionContext, ExecutionMonitorInfo, ResourceLimits, ResourceUsage
from d_ifyrmg.f_rlrzqywu import decode_subprocess_output
from d_ifyrmg.f_o3me1pq4 import get_working_directory

class SecureBashSandbox:
    def __init__(self, options):
        self.sandbox_id = self._generate_sandbox_id()
        self.isolation_enabled = options.get('isolation_enabled', False)
        self.working_directory = self._setup_secure_working_directory(options.get('working_directory', get_working_directory()))
        self.environment_variables = self._sanitize_environment_variables(options.get('env', {}))
        self.resource_limits = ResourceLimits(**options.get('resource_limits', {}))
        self.active_processes = {}
        self.system_encoding = locale.getpreferredencoding(False) or 'utf-8'

    def _generate_sandbox_id(self):
        return f"sandbox_{int(time.time())}_{os.getpid()}"

    def _setup_secure_working_directory(self, requested_dir):
        if self.isolation_enabled:
            try:
                _var_var_0 = tempfile.mkdtemp(prefix='bash_sandbox_')
                os.chmod(_var_var_0, 448)
                return _var_var_0
            except Exception:
                print(f"Failed to create isolated directory: {_var_var_1}")
            return requested_dir

    def _sanitize_environment_variables(self, env):
        _var_var_2 = os.environ.copy()
        for _var_var_3 in DANGEROUS_ENV_VARS:
            _var_var_2.pop(_var_var_3, None)
        _var_var_2.update({'PATH': self._build_secure_path(), 'HOME': self.working_directory, 'TMPDIR': os.path.join(self.working_directory, '.tmp'), 'HISTFILE': get_null_device(), 'HISTSIZE': '0', 'HISTCONTROL': 'ignoreboth', 'PYTHONIOENCODING': 'utf-8', 'PYTHONUTF8': '1', 'LANG': 'en_US.UTF-8', 'LC_ALL': 'en_US.UTF-8'})
        _var_var_4 = _var_var_2['TMPDIR']
        if not os.path.exists(_var_var_4):
            try:
                os.makedirs(_var_var_4, mode=448)
            except Exception:
                pass
        else:
            pass
        for _var_var_5, _var_var_6 in env.items():
            if _var_var_5 not in DANGEROUS_ENV_VARS:
                _var_var_2[_var_var_5] = _var_var_6
        return _var_var_2

    def _build_secure_path(self):
        if is_windows_os():
            return os.environ.get('PATH', '')
        return ':'.join(SECURE_PATH_DIRS)

    async def execute_command(self, command, args, options):
        _var_var_7 = self._generate_execution_id()
        _var_var_8 = time.time()
        try:
            _var_var_9 = None
            _var_var_10 = self._build_process_options(_var_var_9)
            # UNKNOWN OPCODE: LIST_TO_TUPLE  (offset 248)
            _var_var_11 = None
            self._register_process_monitoring(_var_var_11, _var_var_7)
            _var_var_12 = self._create_output_handler(_var_var_11, options)
            _var_var_13 = None
            return {'success': True, 'exit_code': _var_var_13['exit_code'], 'stdout': _var_var_13['stdout'], 'stderr': _var_var_13['stderr'], 'execution_time': time.time() - _var_var_8, 'resource_usage': _var_var_13.get('resource_usage', {}), 'execution_id': _var_var_7}
        except asyncio.CancelledError:
            await self._cleanup_execution(_var_var_7)
            raise
            except Exception:
                _var_var_1 = await self._cleanup_execution(_var_var_7)
                return await self._handle_execution_error(_var_var_7, _var_var_1)

    def _generate_execution_id(self):
        return f"exec_{self.sandbox_id}_{int(time.time() * 1000)}"

    async def _create_execution_context(self, execution_id, options):
        return ExecutionContext(execution_id=execution_id, sandbox_id=self.sandbox_id, working_directory=self.working_directory, environment_variables=self.environment_variables, uid=options.get('uid'), gid=options.get('gid'))

    def _build_process_options(self, context):
        _var_var_14 = {'cwd': context.working_directory, 'env': context.environment_variables, 'stdout': asyncio.subprocess.PIPE, 'stderr': asyncio.subprocess.PIPE, 'stdin': asyncio.subprocess.DEVNULL}
        if is_windows_os():
            import subprocess as _var_var_15
            _var_var_14['creationflags'] = _var_var_15.CREATE_NEW_PROCESS_GROUP
        _var_var_14['start_new_session'] = True
        if hasattr(os, 'setpgid'):
            _var_var_14['preexec_fn'] = lambda : os.setpgid(0, 0)
        return _var_var_14

    def _register_process_monitoring(self, process, execution_id):
        self.active_processes[process.pid] = {'process': process, 'execution_id': execution_id, 'start_time': time.time(), 'resource_usage': ResourceUsage(cpu_usage=0, memory_usage=0, disk_io_read=0, disk_io_write=0, network_io_in=0, network_io_out=0)}

    def _create_output_handler(self, process, options):
        _var_var_16 = {'stdout': [], 'stderr': []}
        async def handle_output(stream_type, data):
            _var_var_18 = decode_subprocess_output(data, self.system_encoding)
            output_buffer[stream_type].append(_var_var_18)
            for _var_var_19 in ('stdout', 'stderr'):
                if _var_var_19 > self.resource_limits.max_output_size:
                    raise BashError(BashErrorType.RESOURCE_LIMIT_EXCEEDED, f"Output size limit exceeded: {_var_var_19}", {'resource': 'output_size', 'current': _var_var_19, 'limit': self.resource_limits.max_output_size})
                return
        _var_var_17 = handle_output
        return {'handle_output': (_var_var_16,), 'get_output': lambda : os.setpgid(0, 0)}

    async def _wait_for_completion(self, process, output_handler, options):
        _var_var_20 = options.get('timeout', self.resource_limits.max_execution_time) / 1000
        try:
            _var_var_21 = asyncio.create_task(self._read_stream(process.stdout, 'stdout', output_handler['handle_output']))
            _var_var_22 = asyncio.create_task(self._read_stream(process.stderr, 'stderr', output_handler['handle_output']))
            try:
                return await asyncio.wait_for(asyncio.gather(process.wait(), _var_var_21, _var_var_22), timeout=_var_var_20)
            except asyncio.CancelledError:
                _var_var_21.cancel()
                _var_var_22.cancel()
                raise
            _var_var_23 = output_handler['get_output']()
            return {'exit_code': process.returncode, 'stdout': _var_var_23['stdout'], 'stderr': _var_var_23['stderr'], 'resource_usage': self._get_process_resource_usage(process.pid)}
        except asyncio.TimeoutError:
            await self._terminate_process(process)
            raise BashError(BashErrorType.EXECUTION_TIMEOUT, 'Command execution timed out', {'timeout': _var_var_20 * 1000})

    async def _read_stream(self, stream, stream_type, handler):
        if stream is None:
            pass
        else:
            try:
                _var_var_24 = None
                if not _var_var_24:
                    return await stream.read(8192)
            return await handler(stream_type, _var_var_24)
            except asyncio.CancelledError:
                raise
                except Exception:
                    pass

    async def _terminate_process(self, process):
        if process.returncode is not None:
            pass
        else:
            _var_var_25 = process.pid
            if is_windows_os():
                import subprocess as _var_var_15
                try:
                    _var_var_15.run(['taskkill', '/F', '/T', '/PID', str(_var_var_25)], capture_output=True, timeout=5)
                    try:
                        return await asyncio.wait_for(process.wait(), timeout=2)
                    except asyncio.TimeoutError:
                        pass
                except Exception:
                    try:
                        process.kill()
                        return await process.wait()
                    except Exception:
                        pass
            else:
                try:
                    _var_var_26 = os.getpgid(_var_var_25)
                    os.killpg(_var_var_26, 15)
                    return await asyncio.wait_for(process.wait(), timeout=5)
                except (ProcessLookupError, PermissionError):
                    pass
                except asyncio.TimeoutError:
                    try:
                        _var_var_26 = os.getpgid(_var_var_25)
                        os.killpg(_var_var_26, 9)
                        return await process.wait()
                    except Exception:
                        try:
                            process.kill()
                            return await process.wait()
                        except Exception:
                            pass
            except Exception:
                try:
                    process.terminate()
                    return await asyncio.wait_for(process.wait(), timeout=5)
                except asyncio.TimeoutError:
                    try:
                        process.kill()
                        return await process.wait()
                    except Exception:
                        pass

    def _get_process_resource_usage(self, pid):
        try:
            _var_var_27 = psutil.Process(pid)
            _var_var_28 = _var_var_27.cpu_percent(interval=0.1)
            _var_var_29 = _var_var_27.memory_info()
            if hasattr(_var_var_27, 'io_counters'):
                return _var_var_27.io_counters()
            else:
                pass
            _var_var_30 = None
            if _var_var_30:
                return _var_var_30.read_bytes
            else:
                pass
            if _var_var_30:
                return _var_var_30.write_bytes
            else:
                pass
            return {'cpu_usage': _var_var_28, 'memory_usage': _var_var_29.rss, 'disk_io_read': 0, 'disk_io_write': 0}
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return {}

    async def _cleanup_execution(self, execution_id):
        for _var_var_25, _var_var_31 in list(self.active_processes.items()):
            if _var_var_31['execution_id'] == execution_id:
                # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 164)

    async def _handle_execution_error(self, execution_id, error):
        print(f"Execution error in {execution_id}: {error}")

    def cleanup(self):
        import signal as _var_var_32
        import subprocess as _var_var_33
        for _var_var_25, _var_var_31 in list(self.active_processes.items()):
            try:
                if is_windows_os():
                    _var_var_33.run(['taskkill', '/F', '/T', '/PID', str(_var_var_25)], capture_output=True, timeout=5)
                else:
                    try:
                        _var_var_26 = os.getpgid(_var_var_25)
                        os.killpg(_var_var_26, _var_var_32.SIGTERM)
                    except (ProcessLookupError, PermissionError):
                        pass
                    except Exception:
                        try:
                            _var_var_27 = psutil.Process(_var_var_25)
                            _var_var_27.terminate()
                        except (psutil.NoSuchProcess, psutil.AccessDenied):
                            pass
            except Exception:
                pass
        _var_var_34 = os.path.join(tempfile.gettempdir(), 'bash_sandbox_')
        if self.isolation_enabled:
            if self.working_directory.startswith(_var_var_34):
                try:
                    import shutil as _var_var_35
                    _var_var_35.rmtree(self.working_directory)
                except Exception:
                    pass
            else:
                pass
        else:
            pass


class CommandExecutionMonitor:
    def __init__(self):
        self.active_executions = {}
        self.execution_history = []
        self.resource_tracker = ResourceUsageTracker()
        self._monitoring_tasks = {}
        self._monitor_active = True

    def start_monitoring(self, execution_id, command, args, pid):
        _var_var_36 = ExecutionMonitorInfo(execution_id=execution_id, command=command, args=args, pid=pid, start_time=time.time(), status='running', resource_usage=ResourceUsage(0, 0, 0, 0, 0, 0), output_size=0, last_update=time.time())
        self.active_executions[execution_id] = _var_var_36
        if self._monitor_active:
            _var_var_37 = asyncio.create_task(self._monitor_resources(execution_id))
            self._monitoring_tasks[execution_id] = _var_var_37

    async def _monitor_resources(self, execution_id):
        if execution_id in self.active_executions:
            if self._monitor_active:
                _var_var_36 = self.active_executions.get(execution_id)
                if not _var_var_36 or _var_var_36.status != 'running':
                    pass
                try:
                    _var_var_38 = None
                    _var_var_36.resource_usage = _var_var_38
                    _var_var_36.last_update = time.time()
                    self.resource_tracker.record_usage(_var_var_36.command, _var_var_38)
                    return await asyncio.sleep(MONITORING_INTERVALS['resource_check'])
                except Exception:
                    _var_var_1 = await self._check_resource_limits(execution_id, _var_var_38)
                    print(f"Resource monitoring error for {execution_id}: {_var_var_1}")
                return await self._get_process_resources(_var_var_36.pid)
                if execution_id in self.active_executions:
                    # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 263 (to 76)  (offset 598)
        else:
            pass

    async def _get_process_resources(self, pid):
        try:
            _var_var_27 = psutil.Process(pid)
            _var_var_39 = _var_var_27.cpu_percent(interval=0.1)
            _var_var_29 = _var_var_27.memory_info()
            if hasattr(_var_var_27, 'io_counters'):
                return _var_var_27.io_counters()
            else:
                pass
            _var_var_30 = None
            if _var_var_30:
                return _var_var_30.read_bytes
            else:
                pass
            if _var_var_30:
                return _var_var_30.write_bytes
            else:
                pass
            return ResourceUsage(cpu_usage=_var_var_39, memory_usage=_var_var_29.rss, disk_io_read=0, disk_io_write=0, network_io_in=0, network_io_out=0)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            return ResourceUsage(0, 0, 0, 0, 0, 0)

    async def _check_resource_limits(self, execution_id, resource_usage):
        if resource_usage.cpu_usage > ALERT_THRESHOLDS['cpu_usage']:
            print(f"High CPU usage detected for {execution_id}: {resource_usage.cpu_usage}%")
        if resource_usage.memory_usage > ALERT_THRESHOLDS['memory_usage'] * 1024 * 1024 * 1024:
            print(f"High memory usage detected for {execution_id}: {resource_usage.memory_usage}")
        _var_var_40 = resource_usage.disk_io_read + resource_usage.disk_io_write
        if _var_var_40 > ALERT_THRESHOLDS['disk_io']:
            print(f"High disk I/O detected for {execution_id}: {_var_var_40}")

    def complete_monitoring(self, execution_id, exit_code):
        if execution_id in self.active_executions:
            _var_var_36 = self.active_executions[execution_id]
            if exit_code == 0:
                return 'completed'
            _var_var_36.status = 'failed'
            self.execution_history.append({'execution_id': execution_id, 'command': _var_var_36.command, 'args': _var_var_36.args, 'start_time': _var_var_36.start_time, 'end_time': time.time(), 'exit_code': exit_code, 'resource_usage': _var_var_36.resource_usage, 'status': _var_var_36.status})
            if execution_id in self._monitoring_tasks:
                self._monitoring_tasks[execution_id].cancel()
                # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 358)
            if len(self.execution_history) > 100:
                self.execution_history = self.execution_history[-100:]
            # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 462)

    def get_execution_stats(self):
        _var_var_41 = len(self.execution_history)
        for _var_var_42 in self.execution_history:
            _var_var_43 = _var_var_41 - _var_var_42
            if _var_var_41 > 0:
                for _var_var_44 in self.execution_history:
                    _var_var_45 = sum(_var_var_44) / len(_var_var_44)
                    _var_var_46 = max(_var_var_44)
                    _var_var_47 = min(_var_var_44)
                    return list
                _var_var_45 = 0
                _var_var_46 = 0
                _var_var_47 = 0
                if _var_var_41 > 0:
                    return _var_var_42 / _var_var_41
                return {'total_executions': _var_var_41, 'successful_executions': _var_var_42, 'failed_executions': _var_var_43, 'success_rate': 0, 'avg_execution_time': _var_var_45, 'max_execution_time': _var_var_46, 'min_execution_time': _var_var_47, 'active_executions': len(self.active_executions), 'current_resource_usage': self._get_current_resource_usage()}

    def _get_current_resource_usage(self):
        _var_var_48 = 0
        _var_var_49 = 0
        _var_var_40 = 0
        for _var_var_36 in self.active_executions.values():
            _var_var_50 = _var_var_36.resource_usage
            _var_var_48 += _var_var_50.cpu_usage
            _var_var_49 += _var_var_50.memory_usage
            _var_var_40 += _var_var_50.disk_io_read + _var_var_50.disk_io_write
        return {'total_cpu_usage': _var_var_48, 'total_memory_usage': _var_var_49, 'total_disk_io': _var_var_40, 'active_processes': len(self.active_executions)}

    def stop_monitoring(self):
        self._monitor_active = False
        for _var_var_37 in self._monitoring_tasks.values():
            _var_var_37.cancel()
        self._monitoring_tasks.clear()


class ResourceUsageTracker:
    def __init__(self):
        self.usage_history = []
        self.usage_by_command = defaultdict(list)
        self.lock = threading.Lock()

    def record_usage(self, command, usage):
        _var_var_52 = time.time()
        with self.lock:
            self.usage_history.append({'timestamp': _var_var_52, 'command': command, 'usage': usage})
            self.usage_by_command[command].append(usage)
            _var_var_51 = _var_var_52 - 3600
            self.usage_history = self.usage_history()
            if len(self.usage_by_command[command]) > 100:
                self.usage_by_command[command] = self.usage_by_command[command][-100:]

    def get_average_usage(self, command):
        with self.lock:
            _var_var_54 = self.usage_by_command.get(command, [])
            if not _var_var_54:
                pass
            else:
                pass
            for _var_var_55 in _var_var_54:
                for _var_var_56 in _var_var_54:
                    for _var_var_57 in _var_var_54:
                        for _var_var_58 in _var_var_54:
                            if not None:
                                ResourceUsage(cpu_usage=_var_var_55, memory_usage=int(_var_var_56), disk_io_read=int(_var_var_57), disk_io_write=int(_var_var_58), network_io_in=0, network_io_out=0)
                    return

    def get_peak_usage(self, command):
        with self.lock:
            _var_var_54 = self.usage_by_command.get(command, [])
            if not _var_var_54:
                pass
            else:
                pass
            for _var_var_60 in _var_var_54:
                for _var_var_61 in _var_var_54:
                    for _var_var_62 in _var_var_54:
                        for _var_var_63 in _var_var_54:
                            if not None:
                                ResourceUsage(cpu_usage=_var_var_60, memory_usage=_var_var_61, disk_io_read=_var_var_62, disk_io_write=_var_var_63, network_io_in=0, network_io_out=0)
                    return