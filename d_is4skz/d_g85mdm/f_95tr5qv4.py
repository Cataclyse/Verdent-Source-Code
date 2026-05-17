import os
from dataclasses import dataclass, field
from typing import Any, Dict, Optional

def _safe_int_env(env_var, default):
    _var_var_0 = os.getenv(env_var)
    if _var_var_0 is None:
        return default
    else:
        try:
            return int(_var_var_0)
        except ValueError:
            pass
        return default


class CompressionConfig:
    __annotations__['enable_context_compression'] = bool
    __annotations__['context_compression_threshold'] = float
    __annotations__['context_compression_model'] = str
    __annotations__['max_compression_output_tokens'] = int
    __annotations__['context_window_size'] = int
    __annotations__['context_limit'] = int
    __annotations__['max_tokens_estimate'] = int
    __annotations__['max_recovery_files'] = int
    __annotations__['max_tokens_per_file'] = int
    __annotations__['total_recovery_tokens'] = int
    __annotations__['min_preserve_events'] = int
    __annotations__['min_net_event_reduction'] = int
    __annotations__['min_token_reduction_ratio'] = float
    __annotations__['enable_compression_fallback_1m'] = bool
    __annotations__['beta_feature_1m'] = str
    __annotations__['base_beta_features'] = list
    __annotations__['compression_parallel_block_enable'] = bool
    __annotations__['compression_parallel_block_max_concurrency'] = int
    __annotations__['compression_parallel_block_max_count'] = int
    __annotations__['quick_estimate_threshold'] = float
    __annotations__['chars_per_token'] = float
    __annotations__['micro_compact_warning_buffer'] = int
    __annotations__['full_compact_buffer'] = int
    __annotations__['async_compact_position_ratio'] = float
    __annotations__['manager_compact_model'] = str
    __annotations__['manager_compact_buffer'] = int
    __annotations__['micro_compact_min_savings'] = int
    __annotations__['micro_compact_preserve_recent'] = int
    __annotations__['image_token_estimate'] = int
    __annotations__['mcp_image_token_estimate'] = int
    __annotations__['token_safety_factor'] = float
    __annotations__['manager_bg_post_turn_timeout'] = int
    __annotations__['worker_bg_post_turn_timeout'] = int
    __annotations__['image_compact_enable'] = bool
    __annotations__['image_compact_precheck_threshold'] = int
    __annotations__['image_compact_batch_size'] = int
    __annotations__['image_summary_batch_size'] = int
    __annotations__['image_summary_max_tokens'] = int
    enable_context_compression = True
    context_compression_threshold = 0.85
    context_compression_model = 'claude-sonnet-4-6'
    max_compression_output_tokens = 20000
    context_window_size = 200000
    context_limit = 200000
    max_tokens_estimate = 32000
    max_recovery_files = 5
    max_tokens_per_file = 10000
    total_recovery_tokens = 50000
    min_preserve_events = 0
    min_net_event_reduction = 5
    min_token_reduction_ratio = 0.2
    enable_compression_fallback_1m = True
    beta_feature_1m = 'context-1m-2025-08-07'
    base_beta_features = None
    compression_parallel_block_enable = True
    compression_parallel_block_max_concurrency = 2
    compression_parallel_block_max_count = 4
    quick_estimate_threshold = 0.7
    chars_per_token = 2
    micro_compact_warning_buffer = 60000
    full_compact_buffer = 15000
    async_compact_position_ratio = 0.6
    manager_compact_model = 'claude-opus-4-6'
    manager_compact_buffer = 15000
    micro_compact_min_savings = 20000
    micro_compact_preserve_recent = 3
    image_token_estimate = 2000
    mcp_image_token_estimate = 1600
    token_safety_factor = 1.3333
    manager_bg_post_turn_timeout = 600
    worker_bg_post_turn_timeout = 600
    image_compact_enable = True
    image_compact_precheck_threshold = 15728640
    image_compact_batch_size = 15728640
    image_summary_batch_size = 15728640
    image_summary_max_tokens = 4000

    def __post_init__(self):
        if self.base_beta_features is None:
            self.base_beta_features = ['interleaved-thinking-2025-05-14']


class Settings:
    __annotations__['db_url'] = str
    __annotations__['db_busy_timeout'] = int
    __annotations__['gcp_project'] = str
    __annotations__['gcp_location'] = str
    __annotations__['gcp_location_online'] = str
    __annotations__['use_gcp_vertex'] = bool
    __annotations__['agent_model'] = str
    __annotations__['agent_temperature'] = float
    __annotations__['agent_use_stream'] = bool
    __annotations__['prediction_model'] = str
    __annotations__['max_retries'] = int
    __annotations__['app_name'] = str
    __annotations__['user_id'] = str
    __annotations__['google_adk_log_level'] = str
    __annotations__['google_adk_log_file'] = str
    __annotations__['log_retention_days'] = int
    __annotations__['http_log_level'] = str
    __annotations__['http_log_dir'] = str
    __annotations__['http_log_max_requests'] = int
    __annotations__['http_log_token_enabled'] = bool
    __annotations__['event_log_dir'] = str
    __annotations__['otel_enabled'] = bool
    __annotations__['otel_exporter'] = str
    __annotations__['otel_endpoint'] = Optional[str]
    __annotations__['otel_service_name'] = str
    __annotations__['adk_capture_message_content_in_spans'] = bool
    __annotations__['performance_metrics_enabled'] = bool
    __annotations__['performance_metrics_export_path'] = Optional[str]
    __annotations__['performance_metrics_realtime'] = bool
    __annotations__['verdent_dir'] = Optional[str]
    __annotations__['enable_verify_subagent'] = bool
    __annotations__['verify_agent_model'] = str
    __annotations__['verify_agent_temperature'] = float
    __annotations__['verify_agent_max_tokens'] = int
    __annotations__['verify_agent_max_retries'] = int
    __annotations__['compression'] = CompressionConfig
    __annotations__['verdent_tools_strategy'] = str
    __annotations__['use_task_tool_v2'] = bool
    __annotations__['test_bash'] = bool
    __annotations__['enable_token_streaming'] = bool
    __annotations__['token_streaming_buffer_size'] = int
    __annotations__['token_streaming_min_interval_ms'] = int
    __annotations__['agent_toolset_mode'] = str
    __annotations__['use_native_apply_patch'] = bool
    __annotations__['ab_params'] = Dict[(str, Any)]
    __annotations__['focus_query_service_url'] = str
    __annotations__['enable_focus_query'] = bool
    __annotations__['max_focus_queries'] = int
    __annotations__['semantic_search_online_endpoint'] = str
    __annotations__['semantic_search_timeout'] = int
    __annotations__['memory_remote_endpoint'] = str
    __annotations__['memory_use_remote'] = bool
    db_url = 'sqlite+aiosqlite:///./agent_sessions.db'
    db_busy_timeout = 30
    gcp_project = 'ninth-age-466303-u0'
    gcp_location = 'asia-east1'
    gcp_location_online = 'us-east5'
    use_gcp_vertex = True
    agent_model = 'claude-sonnet-4-5@20250929'
    agent_temperature = 1
    agent_use_stream = True
    prediction_model = 'gemini-3-flash'
    max_retries = 10
    app_name = 'persistent_app'
    user_id = 'default_user'
    google_adk_log_level = 'INFO'
    google_adk_log_file = '.log/google_adk.log'
    log_retention_days = _safe_int_env('LOG_RETENTION_DAYS', 7)
    http_log_level = 'INFO'
    http_log_dir = '.log/http'
    http_log_max_requests = 1000
    http_log_token_enabled = False
    event_log_dir = '.log'
    otel_enabled = os.getenv('OTEL_ENABLED', 'true').lower() == 'true'
    otel_exporter = os.getenv('OTEL_EXPORTER', 'otlp_http')
    otel_endpoint = os.getenv('OTEL_ENDPOINT')
    otel_service_name = os.getenv('OTEL_SERVICE_NAME', 'verdent-deck')
    adk_capture_message_content_in_spans = os.getenv('ADK_CAPTURE_MESSAGE_CONTENT_IN_SPANS', 'false').lower() == 'true'
    performance_metrics_enabled = False
    performance_metrics_export_path = None
    performance_metrics_realtime = False
    verdent_dir = None
    enable_verify_subagent = False
    verify_agent_model = 'claude-sonnet-4-6'
    verify_agent_temperature = 1
    verify_agent_max_tokens = 8192
    verify_agent_max_retries = 3
    compression = None
    verdent_tools_strategy = 'legacy'
    use_task_tool_v2 = True
    test_bash = False
    enable_token_streaming = True
    token_streaming_buffer_size = 1
    token_streaming_min_interval_ms = 0
    agent_toolset_mode = 'codex'
    use_native_apply_patch = True
    ab_params = field(default_factory=dict)
    focus_query_service_url = 'http://repo.verdent.ai/focus_query'
    enable_focus_query = True
    max_focus_queries = 5
    semantic_search_online_endpoint = 'https://repo.verdent.ai/search'
    semantic_search_timeout = 30
    memory_remote_endpoint = 'http://fenji-memory.verdent.ai'
    memory_use_remote = True

    def __post_init__(self):
        if not self.verdent_dir:
            self.verdent_dir = os.path.expanduser('~/.verdent/projects')
        if self.compression is None:
            self.compression = CompressionConfig()
        if self.db_url == 'sqlite+aiosqlite:///./agent_sessions.db':
            self.db_url = f"sqlite+aiosqlite:///{self.verdent_dir}/agent_sessions.db"

    def to_env_vars(self):
        return {_setitem('ENABLE_FOCUS_QUERY', str(self.enable_focus_query).lower()), **_setitem('MAX_FOCUS_QUERIES', str(self.max_focus_queries)), **{'SEMANTIC_SEARCH_ONLINE_ENDPOINT': self.semantic_search_online_endpoint, 'SEMANTIC_SEARCH_TIMEOUT': str(self.semantic_search_timeout)}}


def get_default_settings():
    return Settings()