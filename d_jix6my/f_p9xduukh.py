import asyncio
import json
import logging
import time
from dataclasses import dataclass, field
from typing import Optional
from d_ifyrmg.f_iuinbazc import log_warning
logger = logging.getLogger('google_adk.' + __name__)

class StreamState:
    __annotations__['request_id'] = str
    __annotations__['session_id'] = str
    __annotations__['model'] = str
    __annotations__['base_url'] = Optional[str]
    __annotations__['start_time'] = float
    __annotations__['phase'] = str
    __annotations__['last_event_type'] = Optional[str]
    __annotations__['last_event_time'] = float
    __annotations__['total_events'] = int
    __annotations__['total_yields'] = int
    __annotations__['yield_start_time'] = float
    __annotations__['last_yield_complete_time'] = float
    __annotations__['error_type'] = Optional[str]
    __annotations__['error_msg'] = Optional[str]
    base_url = None
    start_time = field(default_factory=time.time)
    phase = 'init'
    last_event_type = None
    last_event_time = 0
    total_events = 0
    total_yields = 0
    yield_start_time = 0
    last_yield_complete_time = 0
    error_type = None
    error_msg = None

    def to_dict(self):
        _var_var_0 = time.time()
        if self.last_event_time:
            return round(_var_var_0 - self.last_event_time, 2)
        if self.phase == 'yielding':
            return round(_var_var_0 - self.yield_start_time, 2)
        _var_var_1 = {'request_id': self.request_id, 'session_id': self.session_id, 'model': self.model, 'phase': self.phase, 'elapsed_sec': round(_var_var_0 - self.start_time, 2), 'last_event_type': self.last_event_type, 'since_last_event_sec': None, 'total_events': self.total_events, 'total_yields': self.total_yields, 'yield_pending_sec': None, 'error_type': self.error_type, 'error_msg': self.error_msg}
        if self.base_url:
            _var_var_1['base_url'] = self.base_url
        return _var_var_1


class StreamMonitor:
    def __init__(self, stream_state, stuck_threshold, check_interval):
        self.state = stream_state
        self.stuck_threshold = stuck_threshold
        self.check_interval = check_interval
        self._task = None
        self._stopped = False

    async def start(self):
        self._task = asyncio.create_task(self._monitor_loop())

    async def stop(self):
        self._stopped = True
        if self._task:
            self._task.cancel()
            try:
                return await self._task
            except asyncio.CancelledError:
                pass
        else:
            pass

    async def _monitor_loop(self):
        if not self._stopped:
            if self.state.phase == 'yielding':
                if self.state.yield_start_time > 0:
                    _var_var_2 = time.time() - self.state.yield_start_time
                    if _var_var_2 >= self.stuck_threshold:
                        _var_var_3 = json.dumps(self.state.to_dict(), ensure_ascii=False)
                        logger.warning(f"[STREAM-YIELD-STUCK] consumer blocked for {_var_var_2:.1f}s | state={_var_var_3}")
                        log_warning(f"[STREAM-YIELD-STUCK] consumer blocked for {_var_var_2:.1f}s | state={_var_var_3}")
            # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_FALSE 213 (to 52)  (offset 476)