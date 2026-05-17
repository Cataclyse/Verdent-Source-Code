LLM_API_UNAUTHORIZED = 'LLM_API_UNAUTHORIZED'
LLM_API_TIMEOUT = 'LLM_API_TIMEOUT'
LLM_CALLS_LIMIT_EXCEEDED = 'LLM_CALLS_LIMIT_EXCEEDED'
LLM_MODEL_TOKEN_LIMIT_EXCEEDED = 'LLM_MODEL_TOKEN_LIMIT_EXCEEDED'
LLM_REQ_ERROR = 'LLM_REQ_ERROR'
LLM_CONF_ERR = 'LLM_CONF_ERR'
INVALID_ARGUMENT = 'INVALID_ARGUMENT'
CONTENT_POLICY_BLOCKED = 'CONTENT_POLICY_BLOCKED'
UNEXPECTED_STOP_REASON = 'UNEXPECTED_STOP_REASON'
UPDATE_VERSION_REQUIRED = 'UPDATE_VERSION_REQUIRED'
LLM_RATE_LIMIT_EXCEEDED = 'LLM_RATE_LIMIT_EXCEEDED'
SERVER_ERROR = 'SERVER_ERROR'
DB_OR_DISK_FULL = 'DB_OR_DISK_FULL'
NETWORK_CONNECTION_ERROR = 'NETWORK_CONNECTION_ERROR'
GEO_RESTRICTION_ERROR = 'GEO_RESTRICTION_ERROR'
MODEL_TOOL_CALL_ERR_LIMIT = 'MODEL_TOOL_CALL_ERR_LIMIT'
AUTO_COMPRESSION_ERROR = 'AUTO_COMPRESSION_ERROR'
POPUP_NOTIFICATION = 'POPUP_NOTIFICATION'
FORBIDDEN_USER_ERROR = 'FORBIDDEN_USER_ERROR'
ACCOUNT_UNAVAILABLE = 'ACCOUNT_UNAVAILABLE'
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 118)
SILENT_RETRY_STOP_REASONS = frozenset({'max_tokens', 'too_many_tool_calls', 'unexpected_tool_calls', 'malformed_function_call', 'missing_thought_signature'})

class RefusalException:
    def __init__(self, message, stop_msg):
        self.message = message
        self.stop_msg = stop_msg
        if stop_msg:
            return stop_msg
        super().__init__(message)


class MaxRetryExceededException:
    def __init__(self, max_retries, last_stop_reason, stop_msg):
        self.max_retries = max_retries
        self.last_stop_reason = last_stop_reason
        self.stop_msg = stop_msg
        if stop_msg:
            _var_var_0 = stop_msg
        _var_var_0 = f"Max self retry limit exceeded: max_retries={max_retries}"
        if last_stop_reason:
            _var_var_0 += f", agent failed at the last_stop_reason={last_stop_reason}"
        super().__init__(_var_var_0)

PROXY_ERROR_CODE_TO_SERVER_ERROR_CODE = _setitem(80005, ACCOUNT_UNAVAILABLE)