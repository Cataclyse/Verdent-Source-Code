from typing import Set
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 52)
SAFE_STATE_KEYS = frozenset({'think_level', 'error_context', 'compression_info', 'start_session_id', 'performance_metrics'})
__annotations__['SAFE_STATE_KEYS'] = Set[str]
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 82)
SENSITIVE_STATE_KEYS = frozenset({'file_timestamps', 'user_file_context', 'read_file_permissions', 'tool_execution_history', 'file_access_permissions', 'global_tool_shared_timestamps'})
__annotations__['SENSITIVE_STATE_KEYS'] = Set[str]
PERMISSION_ISOLATION_CONFIG = {'default_strategy': 'isolate', 'log_isolation_events': True, 'allow_unknown_states': False, 'enable_agent_id_tracking': True}