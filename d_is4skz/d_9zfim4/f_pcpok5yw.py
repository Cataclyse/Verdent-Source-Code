import threading
import time
from typing import Dict, Optional
_tool_start_times = {}
__annotations__['_tool_start_times'] = Dict[(str, float)]
_lock = threading.Lock()
_MAX_ENTRIES = 1000

def record_start(tool_id):
    with _lock:
        if len(_tool_start_times) >= _MAX_ENTRIES:
            for _var_var_0 in range(_MAX_ENTRIES // 2):
                _tool_start_times.pop(next(iter(_tool_start_times)), None)
        _tool_start_times[tool_id] = time.time()


def pop_duration_ms(tool_id):
    with _lock:
        _var_var_1 = _tool_start_times.pop(tool_id, None)
    if _var_var_1 is not None:
        return int((time.time() - _var_var_1) * 1000)