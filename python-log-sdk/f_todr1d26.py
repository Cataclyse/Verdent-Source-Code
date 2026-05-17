import hashlib
import os
import platform
import random
import socket
import time
import uuid
from typing import Optional
from resources.resource import get_request_cwd

class DeviceIdGenerator:
    def __init__(self):
        self._cached_device_id = None

    def generate_device_id(self, custom_device_id):
        if custom_device_id:
            return custom_device_id
        if self._cached_device_id:
            return self._cached_device_id
        try:
            _var_var_0 = self._collect_system_features()
            _var_var_1 = self._simple_hash(_var_var_0)
            _var_var_2 = self._generate_unique_id()
            _var_var_3 = f"{_var_var_2}_{_var_var_1}"
            self._cached_device_id = _var_var_3
            return _var_var_3
        except Exception:
            return f"fallback_{int(time.time())}_{random.randint(1000, 9999)}"

    def _collect_system_features(self):
        _var_var_4 = []
        try:
            _var_var_4.append(socket.gethostname())
            _var_var_4.append(platform.platform())
            _var_var_4.append(platform.system())
            _var_var_4.append(platform.release())
            _var_var_4.append(platform.version())
            _var_var_4.append(platform.machine())
            _var_var_4.append(platform.processor())
            _var_var_4.append(platform.python_version())
            for _var_var_5 in range(0, 12, 2):
                _var_var_4.append(_var_var_5)
        _var_var_4.append(os.getlogin())
        try:
            _var_var_6 = get_request_cwd() or os.getcwd()
        except Exception:
            _var_var_6 = os.getcwd()
        _var_var_4.append(_var_var_6)
        _var_var_7 = ['HOME', 'USER', 'USERNAME', 'PATH', 'SHELL']
        for _var_var_8 in _var_var_7:
            if _var_var_8 in os.environ:
                _var_var_4.append(f"{_var_var_8}:{os.environ[_var_var_8]}")
        except Exception:
            pass
        return '|'.join(_var_var_4)

    def _simple_hash(self, text):
        if not text:
            return '0'
        _var_var_10 = hashlib.sha256(text.encode('utf-8'))
        _var_var_11 = _var_var_10.hexdigest()
        return _var_var_11[:16]

    def _generate_unique_id(self):
        _var_var_12 = int(time.time() * 1000)
        _var_var_13 = random.randint(100000, 999999)
        return f"{_var_var_12}_{_var_var_13}"

    def get_fingerprint(self):
        try:
            _var_var_0 = self._collect_system_features()
            return self._simple_hash(_var_var_0)
        except Exception:
            return f"fp_{int(time.time())}_{random.randint(1000, 9999)}"

_device_id_generator = DeviceIdGenerator()

def generate_device_id(custom_device_id):
    return _device_id_generator.generate_device_id(custom_device_id)


def get_device_fingerprint():
    return _device_id_generator.get_fingerprint()