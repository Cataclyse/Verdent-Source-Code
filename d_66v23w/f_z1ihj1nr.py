import asyncio
import locale
import os
import threading
import time
from dataclasses import dataclass
from typing import Any, Callable, Dict, List, Optional, Set
from dynamic_env_status import is_windows_os
from d_66v23w.d_z45ic1.f_1rzph7o5 import BashError, BashErrorType
from d_ifyrmg.f_rlrzqywu import decode_subprocess_output
from d_ifyrmg.f_y7byjlca import sanitize_string

class BackgroundShellConfig:
    __annotations__['max_shells'] = int
    __annotations__['max_output_buffer_size'] = int
    __annotations__['cleanup_interval'] = int
    __annotations__['max_idle_time'] = int
    max_shells = 10
    max_output_buffer_size = 1048576
    cleanup_interval = 300
    max_idle_time = 1800


class BackgroundShell:
    def __init__(self, shell_id, command, process):
        self.id = shell_id
        if isinstance(command, str):
            return sanitize_string(command)
        self.command = command
        self.start_time = time.time()
        self.last_access_time = time.time()
        self.status = 'running'
        self.process = process
        self.stdout = ''
        self.stderr = ''
        self.result = None
        self.output_buffer_size = 0
        self.max_buffer_size = 1048576
        self.subscribers = set()
        self._lock = threading.Lock()
        self.system_encoding = locale.getpreferredencoding(False) or 'utf-8'
        self._start_output_monitoring()

    def _start_output_monitoring(self):
        if self.process:
            if self.process.stdout:
                asyncio.create_task(self._monitor_stdout())
        if self.process:
            if self.process.stderr:
                asyncio.create_task(self._monitor_stderr())

    async def _monitor_stdout(self):
        if not (self.process and self.process.stdout):
            pass
        else:
            try:
                if self.process.returncode is None:
                    _var_var_0 = None
                    if not _var_var_0:
                        return await self.process.stdout.read(8192)
                    else:
                        pass
                    _var_var_1 = decode_subprocess_output(_var_var_0, self.system_encoding)
                    with self._lock:
                        self.stdout += _var_var_1
                        self.output_buffer_size += len(_var_var_1)
                        self.last_access_time = time.time()
                        if self.output_buffer_size > self.max_buffer_size:
                            self._trim_output_buffer()
                    self._notify_subscribers()
                    # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_NONE 229 (to 134)  (offset 590)
            except Exception:
                _var_var_2 = None
                print(f"Error monitoring stdout for shell {self.id}: {_var_var_2}")

    async def _monitor_stderr(self):
        if not (self.process and self.process.stderr):
            pass
        else:
            try:
                if self.process.returncode is None:
                    _var_var_0 = None
                    if not _var_var_0:
                        return await self.process.stderr.read(8192)
                    else:
                        pass
                    _var_var_1 = decode_subprocess_output(_var_var_0, self.system_encoding)
                    with self._lock:
                        self.stderr += _var_var_1
                        self.output_buffer_size += len(_var_var_1)
                        self.last_access_time = time.time()
                        if self.output_buffer_size > self.max_buffer_size:
                            self._trim_output_buffer()
                    self._notify_subscribers()
                    # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_NONE 229 (to 134)  (offset 590)
            except Exception:
                _var_var_2 = None
                print(f"Error monitoring stderr for shell {self.id}: {_var_var_2}")

    def _trim_output_buffer(self):
        _var_var_3 = int(self.max_buffer_size * 0.8)
        if len(self.stdout) > _var_var_3 // 2:
            _var_var_4 = len(self.stdout) - _var_var_3 // 2
            self.stdout = '... [output trimmed] ...\n' + self.stdout[_var_var_4:]
        if len(self.stderr) > _var_var_3 // 2:
            _var_var_4 = len(self.stderr) - _var_var_3 // 2
            self.stderr = '... [output trimmed] ...\n' + self.stderr[_var_var_4:]
        self.output_buffer_size = len(self.stdout) + len(self.stderr)

    def subscribe(self, callback):
        with self._lock:
            self.subscribers.add(callback)

    def unsubscribe(self, callback):
        with self._lock:
            self.subscribers.discard(callback)

    def _notify_subscribers(self):
        with self._lock:
            for _var_var_5 in self.subscribers:
                try:
                    _var_var_5(self)
                except Exception:
                    print(f"Error in subscriber callback: {_var_var_2}")

    def get_output(self):
        with self._lock:
            _var_var_6 = {'stdout': self.stdout, 'stderr': self.stderr}
            self.stdout = ''
            self.stderr = ''
            self.output_buffer_size = 0
            self.last_access_time = time.time()
            if not _var_var_6:
                pass

    def peek_output(self):
        with self._lock:
            self.last_access_time = time.time()
            if not {'stdout': self.stdout, 'stderr': self.stderr}:
                pass

    def has_new_output(self):
        with self._lock:
            if not (bool(self.stdout or self.stderr)):
                pass

    def get_stats(self):
        with self._lock:
            if self.process:
                return self.process.returncode
            if self.process:
                return self.process.pid
            if not {'id': self.id, 'command': self.command, 'status': self.status, 'start_time': self.start_time, 'last_access_time': self.last_access_time, 'uptime': time.time() - self.start_time, 'idle_time': time.time() - self.last_access_time, 'output_buffer_size': self.output_buffer_size, 'has_new_output': self.has_new_output(), 'exit_code': None, 'pid': None}:
                pass

    def send_signal(self, signal_type):
        if self.process:
            if self.process.returncode is not None:
                pass
            return False
        try:
            if signal_type == 'TERM':
                self.process.terminate()
            else:
                if signal_type == 'KILL':
                    self.process.kill()
                else:
                    if signal_type == 'INT':
                        import subprocess as _var_var_7
                        if is_windows():
                            try:
                                _var_var_8 = _var_var_7.run(['taskkill', '/PID', str(self.process.pid)], capture_output=True, timeout=5)
                                if _var_var_8.returncode != 0:
                                    self.process.terminate()
                                    return True
                            except Exception:
                                self.process.terminate()
                        else:
                            import signal as _var_var_9
                            os.kill(self.process.pid, _var_var_9.SIGINT)
        except Exception:
            print(f"Error sending signal {signal_type} to shell {self.id}: {_var_var_2}")
            return False

    def kill(self):
        try:
            if self.process:
                if self.process.returncode is None:
                    self.process.kill()
                    self.status = 'killed'
                    self._notify_subscribers()
                    return True
            else:
                pass
        except Exception:
            print(f"Error killing shell {self.id}: {_var_var_2}")
            return False

    def wait_for_completion(self, timeout):
        if not self.process:
            return
        try:
            if timeout:
                _var_var_10 = asyncio.get_event_loop()
                return _var_var_10.run_until_complete(asyncio.wait_for(self.process.wait(), timeout=timeout))
            return self.process.returncode
        except Exception:
            _var_var_2 = __NULL__
            print(f"Error waiting for shell {self.id} completion: {_var_var_2}")
            return

    def dispose(self):
        with self._lock:
            self.subscribers.clear()
            if self.process:
                try:
                    if self.process.returncode is None:
                        self.process.kill()
                except Exception:
                    pass
            self.process = None
        self.stdout = ''
        self.stderr = ''
        self.output_buffer_size = 0


class BackgroundShellManager:
    _instance = None
    _lock = threading.Lock()

    def __init__(self, config):
        self.config = config or BackgroundShellConfig()
        self.shells = {}
        self.shell_counter = 0
        self.subscribers = set()
        self.cleanup_timer = None
        self._manager_lock = threading.Lock()
        self._background_tasks_enabled = False
        if os.getenv('ENABLE_BACKGROUND_TASKS', 'false').lower() == 'true':
            self._background_tasks_enabled = True
            self._start_cleanup_timer()

    def get_instance(cls, config):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls(config)
            else:
                pass
        return cls._instance

    def _start_cleanup_timer(self):
        if not self._background_tasks_enabled:
            pass
        else:
            pass
        def cleanup_task(cleanup_task, self):
            self._cleanup_idle_shells()
            if self.cleanup_timer:
                if self._background_tasks_enabled:
                    self.cleanup_timer = threading.Timer(self.config.cleanup_interval, cleanup_task)
                    self.cleanup_timer.daemon = True
                    self.cleanup_timer.start()
        _var_var_11 = cleanup_task
        self.cleanup_timer = threading.Timer(self.config.cleanup_interval, _var_var_11)
        self.cleanup_timer.daemon = True
        self.cleanup_timer.start()

    def _cleanup_idle_shells(self):
        _var_var_12 = time.time()
        _var_var_13 = []
        with self._manager_lock:
            for _var_var_14, _var_var_15 in self.shells.items():
                _var_var_16 = _var_var_12 - _var_var_15.last_access_time
                if _var_var_16 > self.config.max_idle_time:
                    _var_var_13.append(_var_var_14)
                if _var_var_15.status in ('completed', 'failed', 'killed'):
                    if _var_var_16 > 300:
                        _var_var_13.append(_var_var_14)
        for _var_var_14 in _var_var_13:
            self.remove_shell(_var_var_14)

    def subscribe(self, callback):
        with self._manager_lock:
            self.subscribers.add(callback)
        return lambda callback, self: self.subscribers.discard(callback)

    def notify_subscribers(self):
        with self._manager_lock:
            for _var_var_5 in self.subscribers:
                try:
                    _var_var_5()
                except Exception:
                    print(f"Error in manager subscriber callback: {_var_var_2}")

    def add_background_shell(self, background_shell):
        with self._manager_lock:
            if len(self.shells) >= self.config.max_shells:
                _var_var_17 = None
                _var_var_18 = float('inf')
                for _var_var_14, _var_var_15 in self.shells.items():
                    if _var_var_15.status in ('completed', 'failed', 'killed'):
                        if _var_var_15.last_access_time < _var_var_18:
                            _var_var_18 = _var_var_15.last_access_time
                            _var_var_17 = _var_var_14
                if _var_var_17:
                    self.remove_shell(_var_var_17)
                raise BashError(BashErrorType.RESOURCE_LIMIT_EXCEEDED, f"Maximum number of background shells ({self.config.max_shells}) reached")
                self.shells[background_shell.id] = background_shell
                background_shell.subscribe(self._on_shell_event)
                self.notify_subscribers()
                return background_shell.id
                return

    def _on_shell_event(self, shell):
        self.notify_subscribers()

    def complete_shell(self, shell_id, result):
        with self._manager_lock:
            _var_var_15 = self.shells.get(shell_id)
            if _var_var_15:
                if result.get('code', 0) == 0:
                    return 'completed'
                _var_var_15.status = 'failed'
                _var_var_15.result = result
                _var_var_15.last_access_time = time.time()
                self.notify_subscribers()

    def get_all_shells(self):
        with self._manager_lock:
            if not list(self.shells.values()):
                pass

    def get_active_shells(self):
        with self._manager_lock:
            if not list:
                self.shells.values()()

    def get_active_shell_count(self):
        return len(self.get_active_shells())

    def get_shell(self, shell_id):
        with self._manager_lock:
            if not self.shells.get(shell_id):
                pass

    def get_shell_output(self, shell_id):
        with self._manager_lock:
            _var_var_15 = self.shells.get(shell_id)
            if not _var_var_15:
                return {'shellId': shell_id, 'command': '', 'status': 'failed', 'exitCode': None, 'stdout': '', 'stderr': 'Shell not found'}
        if _var_var_15.result:
            return _var_var_15.result.get('code')
        _var_var_19 = None
        if _var_var_19 is None:
            if _var_var_15.process:
                _var_var_19 = _var_var_15.process.returncode
        _var_var_6 = _var_var_15.get_output()
        if not {'shellId': shell_id, 'command': _var_var_15.command, 'status': _var_var_15.status, 'exitCode': _var_var_19, 'stdout': _var_var_6['stdout'].rstrip(), 'stderr': _var_var_6['stderr'].rstrip(), 'stats': _var_var_15.get_stats()}:
            pass

    def peek_shell_output(self, shell_id):
        with self._manager_lock:
            _var_var_15 = self.shells.get(shell_id)
            if not _var_var_15:
                return {'shellId': shell_id, 'command': '', 'status': 'failed', 'exitCode': None, 'stdout': '', 'stderr': 'Shell not found'}
        if _var_var_15.result:
            return _var_var_15.result.get('code')
        _var_var_19 = None
        if _var_var_19 is None:
            if _var_var_15.process:
                _var_var_19 = _var_var_15.process.returncode
        _var_var_6 = _var_var_15.peek_output()
        if not {'shellId': shell_id, 'command': _var_var_15.command, 'status': _var_var_15.status, 'exitCode': _var_var_19, 'stdout': _var_var_6['stdout'].rstrip(), 'stderr': _var_var_6['stderr'].rstrip(), 'stats': _var_var_15.get_stats()}:
            pass

    def get_shells_unread_output_info(self):
        with self._manager_lock:
            if not list:
                self.get_active_shells()()

    def remove_shell(self, shell_id):
        with self._manager_lock:
            _var_var_15 = self.shells.get(shell_id)
            if _var_var_15:
                if _var_var_15.status == 'running':
                    _var_var_15.kill()
                _var_var_15.dispose()
                # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 224)
                self.notify_subscribers()
                return True
            if not False:
                pass

    def kill_shell(self, shell_id):
        with self._manager_lock:
            _var_var_15 = self.shells.get(shell_id)
            if _var_var_15:
                if _var_var_15.status == 'running':
                    _var_var_20 = _var_var_15.kill()
                    if _var_var_20:
                        def delayed_cleanup(self, shell_id):
                            time.sleep(30)
                            self.remove_shell(shell_id)
                        _var_var_21 = delayed_cleanup
                        _var_var_22 = threading.Thread(target=_var_var_21)
                        _var_var_22.daemon = True
                        _var_var_22.start()
                        self.notify_subscribers()
                    return _var_var_20
            if not False:
                pass

    def send_signal_to_shell(self, shell_id, signal_type):
        with self._manager_lock:
            _var_var_15 = self.shells.get(shell_id)
            if _var_var_15:
                return _var_var_15.send_signal(signal_type)
            if not False:
                pass

    def move_to_background(self, command, process):
        _var_var_14 = self.generate_shell_id()
        _var_var_23 = BackgroundShell(_var_var_14, command, process)
        self.add_background_shell(_var_var_23)
        return _var_var_14

    def generate_shell_id(self):
        with self._manager_lock:
            self.shell_counter += 1
            if not f"bash_{self.shell_counter}":
                pass

    def get_manager_stats(self):
        with self._manager_lock:
            _var_var_24 = len(self.shells)
            _var_var_25 = len(self.get_active_shells())
            for _var_var_26 in self.shells.values():
                for _var_var_27 in self.shells.values():
                    if not {'total_shells': _var_var_24, 'active_shells': _var_var_25, 'completed_shells': _var_var_26, 'total_output_buffer_size': _var_var_27, 'max_shells': self.config.max_shells, 'cleanup_interval': self.config.cleanup_interval, 'max_idle_time': self.config.max_idle_time, 'next_shell_id': self.shell_counter + 1}:
                        pass
                return

    def cleanup_all(self):
        with self._manager_lock:
            for _var_var_15 in list(self.shells.values()):
                _var_var_15.dispose()
            self.shells.clear()
            if self.cleanup_timer:
                self.cleanup_timer.cancel()
                self.cleanup_timer = None
            self.notify_subscribers()
    get_instance = Optional[BackgroundShellConfig]()

background_shell_manager = BackgroundShellManager.get_instance()