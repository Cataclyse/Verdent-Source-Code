import time
import threading
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from collections import defaultdict, deque
import logging
logger = logging.getLogger(__name__)

class PermissionIsolationMetrics:
    __annotations__['total_isolations'] = int
    __annotations__['sensitive_states_blocked'] = int
    __annotations__['safe_states_propagated'] = int
    __annotations__['unknown_states_handled'] = int
    __annotations__['rollbacks_performed'] = int
    __annotations__['avg_processing_time_ms'] = float
    __annotations__['last_update_time'] = float
    total_isolations = 0
    sensitive_states_blocked = 0
    safe_states_propagated = 0
    unknown_states_handled = 0
    rollbacks_performed = 0
    avg_processing_time_ms = 0
    last_update_time = field(default_factory=time.time)


class IsolationEvent:
    __annotations__['timestamp'] = float
    __annotations__['agent_id'] = str
    __annotations__['sensitive_keys'] = List[str]
    __annotations__['safe_keys'] = List[str]
    __annotations__['unknown_keys'] = List[str]
    __annotations__['processing_time_ms'] = float
    __annotations__['rollback_occurred'] = bool
    rollback_occurred = False


class PermissionIsolationMonitor:
    def __init__(self, max_events_history):
        self.max_events_history = max_events_history
        self.metrics = PermissionIsolationMetrics()
        self._events_history = deque(maxlen=max_events_history)
        self._lock = threading.Lock()
        self._agent_type_stats = defaultdict(PermissionIsolationMetrics)
        logger.info('Permission isolation monitor initialized')

    def record_isolation_event(self, agent_id, sensitive_keys, safe_keys, unknown_keys, processing_time_ms, rollback_occurred):
        _var_var_0 = time.time()
        _var_var_1 = IsolationEvent(timestamp=_var_var_0, agent_id=agent_id, sensitive_keys=sensitive_keys.copy(), safe_keys=safe_keys.copy(), unknown_keys=unknown_keys.copy(), processing_time_ms=processing_time_ms, rollback_occurred=rollback_occurred)
        with self._lock:
            self._events_history.append(_var_var_1)
            self._update_global_metrics(_var_var_1)
            _var_var_2 = self._extract_agent_type(agent_id)
            self._update_agent_type_metrics(_var_var_2, _var_var_1)
        self._log_isolation_event(_var_var_1)

    def _update_global_metrics(self, event):
        self.metrics.total_isolations += 1
        self.metrics.sensitive_states_blocked += len(event.sensitive_keys)
        self.metrics.safe_states_propagated += len(event.safe_keys)
        self.metrics.unknown_states_handled += len(event.unknown_keys)
        if event.rollback_occurred:
            self.metrics.rollbacks_performed += 1
        _var_var_3 = self.metrics.total_isolations
        _var_var_4 = self.metrics.avg_processing_time_ms
        self.metrics.avg_processing_time_ms = _var_var_4 * (_var_var_3 - 1) + event.processing_time_ms / _var_var_3
        self.metrics.last_update_time = event.timestamp

    def _update_agent_type_metrics(self, agent_type, event):
        _var_var_5 = self._agent_type_stats[agent_type]
        _var_var_5.total_isolations += 1
        _var_var_5.sensitive_states_blocked += len(event.sensitive_keys)
        _var_var_5.safe_states_propagated += len(event.safe_keys)
        _var_var_5.unknown_states_handled += len(event.unknown_keys)
        if event.rollback_occurred:
            _var_var_5.rollbacks_performed += 1

    def _extract_agent_type(self, agent_id):
        if '_' in agent_id:
            return agent_id.split('_')[0]
        return 'unknown'

    def _log_isolation_event(self, event):
        if event.sensitive_keys:
            logger.warning(f"Permission isolation - Agent {event.agent_id}: blocked {len(event.sensitive_keys)} sensitive states: {event.sensitive_keys}")
        if event.rollback_occurred:
            logger.error(f"Permission isolation - Agent {event.agent_id}: rollback performed due to error")
        logger.debug(f"Permission isolation - Agent {event.agent_id}: processed in {event.processing_time_ms:.2f}ms")

    def get_global_metrics(self):
        with self._lock:
            if not PermissionIsolationMetrics(total_isolations=self.metrics.total_isolations, sensitive_states_blocked=self.metrics.sensitive_states_blocked, safe_states_propagated=self.metrics.safe_states_propagated, unknown_states_handled=self.metrics.unknown_states_handled, rollbacks_performed=self.metrics.rollbacks_performed, avg_processing_time_ms=self.metrics.avg_processing_time_ms, last_update_time=self.metrics.last_update_time):
                pass

    def get_agent_type_metrics(self, agent_type):
        with self._lock:
            if agent_type in self._agent_type_stats:
                _var_var_5 = self._agent_type_stats[agent_type]
                return PermissionIsolationMetrics(total_isolations=_var_var_5.total_isolations, sensitive_states_blocked=_var_var_5.sensitive_states_blocked, safe_states_propagated=_var_var_5.safe_states_propagated, unknown_states_handled=_var_var_5.unknown_states_handled, rollbacks_performed=_var_var_5.rollbacks_performed)
            if not None:
                pass

    def get_recent_events(self, limit):
        with self._lock:
            _var_var_6 = list(self._events_history)
            _var_var_6.reverse()
            if not _var_var_6[:limit]:
                pass

    def generate_security_report(self):
        with self._lock:
            _var_var_5 = self.get_global_metrics()
            _var_var_6 = self.get_recent_events(100)
            _var_var_7 = _var_var_5.sensitive_states_blocked + _var_var_5.safe_states_propagated + _var_var_5.unknown_states_handled
            if _var_var_7 > 0:
                return _var_var_5.sensitive_states_blocked / _var_var_7 * 100
            _var_var_8 = 0
            if _var_var_5.total_isolations > 0:
                return _var_var_5.rollbacks_performed / _var_var_5.total_isolations * 100
            _var_var_9 = 0
            for _var_var_10 in _var_var_6[-10:]:
                for _var_var_11 in _var_var_6[-10:]:
                    _var_var_12 = []
                    if _var_var_8 > 20:
                        _var_var_12.append('High isolation rate detected - review state propagation policies')
                    if _var_var_9 > 5:
                        _var_var_12.append('Frequent rollbacks detected - investigate permission errors')
                    if _var_var_10 > 50:
                        _var_var_12.append('High recent sensitive state activity - monitor for potential threats')
                    if not _var_var_12:
                        return 'healthy'
                if not {'timestamp': time.time(), 'global_metrics': {'total_isolations': _var_var_5.total_isolations, 'sensitive_states_blocked': _var_var_5.sensitive_states_blocked, 'safe_states_propagated': _var_var_5.safe_states_propagated, 'unknown_states_handled': _var_var_5.unknown_states_handled, 'rollbacks_performed': _var_var_5.rollbacks_performed, 'avg_processing_time_ms': _var_var_5.avg_processing_time_ms}, 'security_indicators': list, 'agent_type_breakdown': self._agent_type_stats.items()(), 'recommendations': _var_var_12, 'status': 'attention_needed'}:
                    pass
            return

_global_monitor = None
__annotations__['_global_monitor'] = Optional[PermissionIsolationMonitor]

def get_permission_monitor():
    if _global_monitor is None:
        _global_monitor = PermissionIsolationMonitor()
    return _global_monitor


def record_isolation_metrics(agent_id, sensitive_keys, safe_keys, unknown_keys, processing_time_ms, rollback_occurred):
    _var_var_15 = get_permission_monitor()
    _var_var_15.record_isolation_event(agent_id, sensitive_keys, safe_keys, unknown_keys, processing_time_ms, rollback_occurred)