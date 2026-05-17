import asyncio
import json
import logging
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
logger = logging.getLogger(__name__)
BYOK_MODEL_SUFFIX = ' custom'
BYOK_PROVIDER_PREFIX_SEPERATOR = '/'

class ModelConfig:
    __annotations__['model_name'] = str
    __annotations__['provider'] = str
    __annotations__['context_window'] = int
    __annotations__['default_max_output_tokens'] = int
    __annotations__['compression_output_tokens'] = int
    __annotations__['compression_threshold_ratio'] = float
    __annotations__['max_input_tokens'] = int
    __annotations__['token_to_char_ratio'] = float
    __annotations__['supports_tools_streaming'] = bool
    __annotations__['supports_thinking'] = bool
    __annotations__['display_name'] = Optional[str]
    __annotations__['anthropic_beta_features'] = list
    __annotations__['context_management_policy'] = Optional[dict]
    __annotations__['prompt_variant'] = str
    max_input_tokens = 0
    token_to_char_ratio = 2
    supports_tools_streaming = True
    supports_thinking = False
    display_name = None
    anthropic_beta_features = field(default_factory=list)
    context_management_policy = None
    prompt_variant = 'default'

    def effective_context_window(self, reserved_output):
        if self.max_input_tokens > 0:
            return self.max_input_tokens
        if reserved_output is None:
            return self.default_max_output_tokens
        _var_var_0 = reserved_output
        return max(self.context_window - _var_var_0, 0)

    def micro_compact_threshold(self, warning_buffer):
        return max(self.effective_context_window() - warning_buffer, 0)

    def full_compact_threshold(self, compact_buffer):
        return max(self.effective_context_window() - compact_buffer, 0)


class ModelRegistry:
    MODELS_FILE_PATH = Path.home() / '.verdent' / 'models.json'

    def __init__(self):
        self._registry = {}
        self._aliases = {}
        self._config_version = 0
        self._initialized = False
        self._models_file_mtime = 0
        self._refresh_lock = asyncio.Lock()
        self._load_from_local_models_file()

    def _default_config(self, model_name):
        return ModelConfig(model_name=model_name, provider='google', context_window=200000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, max_input_tokens=0, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=False, display_name=model_name, anthropic_beta_features=[], context_management_policy=None, prompt_variant=self._infer_prompt_variant(model_name))

    def _load_from_local_models_file(self):
        _var_var_1 = self.MODELS_FILE_PATH
        if not _var_var_1.exists():
            logger.warning('models.json not found: %s', _var_var_1)
            self._load_builtin_registry_only()
            return False
        try:
            _var_var_2 = _var_var_1.read_text(encoding='utf-8')
            _var_var_3 = json.loads(_var_var_2)
            _var_var_4, _var_var_5 = self._parse_local_models_payload(_var_var_3)
            if not _var_var_4:
                logger.warning('models.json parsed but no valid models: %s', _var_var_1)
                self._load_builtin_registry_only()
                self._models_file_mtime = _var_var_1.stat().st_mtime
                return False
        self._registry = _var_var_4
        self._aliases = _var_var_5
        self._load_builtin_registry()
        self._initialized = True
        _var_var_6 = _var_var_1.stat()
        self._models_file_mtime = _var_var_6.st_mtime
        if isinstance(_var_var_3, dict):
            return _var_var_3.get('version', 0)
        else:
            pass
        _var_var_7 = 0
        if str(_var_var_7).isdigit():
            return int(_var_var_7)
        else:
            pass
        self._config_version = int(_var_var_6.st_mtime)
        logger.info('Model registry loaded from %s, version=%s, models=%s', _var_var_1, self._config_version, len(self._registry))
        return True
        except Exception:
            logger.warning('Failed to load models.json (%s): %s', _var_var_1, _var_var_8)
            self._load_builtin_registry_only()
            return False

    def _load_builtin_registry_only(self):
        self._registry = {}
        self._aliases = {}
        self._load_builtin_registry()
        self._initialized = False
        self._config_version = 0

    def _load_builtin_registry(self):
        _var_var_9 = dict(self._registry)
        self._registry['claude-sonnet-4-5@20250929'] = ModelConfig(model_name='claude-sonnet-4-5@20250929', provider='anthropic', context_window=200000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Sonnet 4.5', anthropic_beta_features=['interleaved-thinking-2025-05-14', 'context-management-2025-06-27'], context_management_policy={'edits': [{'type': 'clear_tool_uses_20250919', 'trigger': {'type': 'input_tokens', 'value': 136000}, 'keep': {'type': 'tool_uses', 'value': 5}, 'clear_at_least': {'type': 'input_tokens', 'value': 40000}}]})
        self._registry['claude-opus-4-5@20251101'] = ModelConfig(model_name='claude-opus-4-5@20251101', provider='anthropic', context_window=200000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Opus 4.5', anthropic_beta_features=['interleaved-thinking-2025-05-14', 'context-management-2025-06-27'], context_management_policy={'edits': [{'type': 'clear_tool_uses_20250919', 'trigger': {'type': 'input_tokens', 'value': 136000}, 'keep': {'type': 'tool_uses', 'value': 5}, 'clear_at_least': {'type': 'input_tokens', 'value': 40000}}]})
        self._registry['claude-opus-4-6'] = ModelConfig(model_name='claude-opus-4-6', provider='anthropic', context_window=200000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Opus 4.6', anthropic_beta_features=['interleaved-thinking-2025-05-14', 'context-management-2025-06-27'], context_management_policy={'edits': [{'type': 'clear_tool_uses_20250919', 'trigger': {'type': 'input_tokens', 'value': 136000}, 'keep': {'type': 'tool_uses', 'value': 5}, 'clear_at_least': {'type': 'input_tokens', 'value': 40000}}]})
        self._registry['claude-opus-4-7'] = ModelConfig(model_name='claude-opus-4-7', provider='anthropic', context_window=200000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Opus 4.7', anthropic_beta_features=['context-management-2025-06-27'], context_management_policy={'edits': [{'type': 'clear_tool_uses_20250919', 'trigger': {'type': 'input_tokens', 'value': 136000}, 'keep': {'type': 'tool_uses', 'value': 5}, 'clear_at_least': {'type': 'input_tokens', 'value': 40000}}]})
        self._registry['claude-opus-4-7-1m'] = ModelConfig(model_name='claude-opus-4-7', provider='anthropic', context_window=1000000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Opus 4.7 1M', anthropic_beta_features=['context-management-2025-06-27'], context_management_policy={'edits': [{'type': 'clear_tool_uses_20250919', 'trigger': {'type': 'input_tokens', 'value': 680000}, 'keep': {'type': 'tool_uses', 'value': 5}, 'clear_at_least': {'type': 'input_tokens', 'value': 200000}}]})
        self._registry['claude-opus-4-6-1m'] = ModelConfig(model_name='claude-opus-4-6', provider='anthropic', context_window=1000000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Opus 4.6 1M', anthropic_beta_features=['interleaved-thinking-2025-05-14', 'context-management-2025-06-27', 'context-1m-2025-08-07'], context_management_policy={'edits': [{'type': 'clear_tool_uses_20250919', 'trigger': {'type': 'input_tokens', 'value': 680000}, 'keep': {'type': 'tool_uses', 'value': 5}, 'clear_at_least': {'type': 'input_tokens', 'value': 200000}}]})
        self._registry['claude-sonnet-4-6'] = ModelConfig(model_name='claude-sonnet-4-6', provider='anthropic', context_window=200000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Sonnet 4.6', anthropic_beta_features=['interleaved-thinking-2025-05-14', 'context-management-2025-06-27'], context_management_policy={'edits': [{'type': 'clear_tool_uses_20250919', 'trigger': {'type': 'input_tokens', 'value': 136000}, 'keep': {'type': 'tool_uses', 'value': 5}, 'clear_at_least': {'type': 'input_tokens', 'value': 40000}}]})
        self._registry['claude-sonnet-4-6-1m'] = ModelConfig(model_name='claude-sonnet-4-6', provider='anthropic', context_window=1000000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Sonnet 4.6 1M', anthropic_beta_features=['interleaved-thinking-2025-05-14', 'context-management-2025-06-27', 'context-1m-2025-08-07'], context_management_policy={'edits': [{'type': 'clear_tool_uses_20250919', 'trigger': {'type': 'input_tokens', 'value': 680000}, 'keep': {'type': 'tool_uses', 'value': 5}, 'clear_at_least': {'type': 'input_tokens', 'value': 200000}}]})
        self._registry['claude-haiku-4-5@20251001'] = ModelConfig(model_name='claude-haiku-4-5@20251001', provider='anthropic', context_window=200000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Haiku 4.5', anthropic_beta_features=['interleaved-thinking-2025-05-14', 'context-management-2025-06-27'], context_management_policy={'edits': [{'type': 'clear_tool_uses_20250919', 'trigger': {'type': 'input_tokens', 'value': 136000}, 'keep': {'type': 'tool_uses', 'value': 5}, 'clear_at_least': {'type': 'input_tokens', 'value': 40000}}]})
        self._registry['claude-sonnet-4@20250514'] = ModelConfig(model_name='claude-sonnet-4@20250514', provider='anthropic', context_window=200000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Sonnet 4', anthropic_beta_features=['interleaved-thinking-2025-05-14', 'fine-grained-tool-streaming-2025-05-14'], context_management_policy=None)
        self._registry['claude-3-5-sonnet@20241022'] = ModelConfig(model_name='claude-3-5-sonnet@20241022', provider='anthropic', context_window=200000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=False, display_name='Claude 3.5 Sonnet', anthropic_beta_features=['fine-grained-tool-streaming-2025-05-14'], context_management_policy=None)
        self._registry['gpt-5'] = ModelConfig(model_name='gpt-5', provider='openai', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5', prompt_variant='gpt')
        self._registry['gpt-5.1'] = ModelConfig(model_name='gpt-5.1', provider='openai', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5.1', prompt_variant='gpt')
        self._registry['gpt-5-codex'] = ModelConfig(model_name='gpt-5-codex', provider='openai', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5 Codex', prompt_variant='gpt-codex')
        self._registry['gpt-5.1-codex'] = ModelConfig(model_name='gpt-5.1-codex', provider='openai', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5.1 Codex', prompt_variant='gpt-codex')
        self._registry['gpt-5-PTU'] = ModelConfig(model_name='gpt-5-PTU', provider='azure', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5', prompt_variant='gpt')
        self._registry['gpt-5.1-PTU'] = ModelConfig(model_name='gpt-5.1-PTU', provider='azure', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5.1', prompt_variant='gpt')
        self._registry['gpt-5.2'] = ModelConfig(model_name='gpt-5.2', provider='openai', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5.2', prompt_variant='gpt')
        self._registry['gpt-5.4'] = ModelConfig(model_name='gpt-5.4', provider='azure', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5.4', prompt_variant='gpt')
        self._registry['gpt-5.5'] = ModelConfig(model_name='gpt-5.5', provider='azure', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5.5', prompt_variant='gpt')
        self._registry['gpt-5.2-PTU'] = ModelConfig(model_name='gpt-5.2-PTU', provider='azure', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5.2', prompt_variant='gpt')
        self._registry['gpt-5.2-codex'] = ModelConfig(model_name='gpt-5.2-codex', provider='openai', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5.2 Codex', prompt_variant='gpt-codex')
        self._registry['gpt-5.1-codex-PTU'] = ModelConfig(model_name='gpt-5.1-codex-PTU', provider='azure', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5.1 Codex', prompt_variant='gpt-codex')
        self._registry['gpt-5.2-codex-PTU'] = ModelConfig(model_name='gpt-5.2-codex-PTU', provider='azure', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5.2 Codex', prompt_variant='gpt-codex')
        self._registry['gpt-5.3-codex'] = ModelConfig(model_name='gpt-5.3-codex', provider='openai', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5.3 Codex', prompt_variant='gpt-codex')
        self._registry['gpt-5.3-codex-PTU'] = ModelConfig(model_name='gpt-5.3-codex-PTU', provider='azure', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5.3 Codex', prompt_variant='gpt-codex')
        self._registry['gpt-5.1-codex-max'] = ModelConfig(model_name='gpt-5.1-codex-max', provider='openai', context_window=400000, default_max_output_tokens=32000, max_input_tokens=272000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-5.1 Codex Max', prompt_variant='gpt-codex')
        self._registry['gemini-3-pro-preview'] = ModelConfig(model_name='gemini-3-pro-preview', provider='google', context_window=200000, default_max_output_tokens=65536, max_input_tokens=134464, compression_output_tokens=40000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Gemini 3.0 Pro', prompt_variant='gemini')
        self._registry['gemini-3.1-pro-preview'] = ModelConfig(model_name='gemini-3.1-pro-preview', provider='google', context_window=200000, default_max_output_tokens=65536, max_input_tokens=134464, compression_output_tokens=40000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Gemini 3.1 Pro', prompt_variant='gemini')
        self._registry['gemini-3.1-pro-preview-customtools'] = ModelConfig(model_name='gemini-3.1-pro-preview-customtools', provider='google', context_window=200000, default_max_output_tokens=65536, max_input_tokens=134464, compression_output_tokens=40000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Gemini 3.1 Pro Custom Tools', prompt_variant='gemini')
        self._registry['gemini-3-flash-preview'] = ModelConfig(model_name='gemini-3-flash-preview', provider='google', context_window=1000000, default_max_output_tokens=65536, max_input_tokens=934464, compression_output_tokens=40000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Gemini 3.0 Flash Preview', prompt_variant='gemini')
        self._registry['gemini-2.5-pro'] = ModelConfig(model_name='gemini-2.5-pro', provider='google', context_window=1114112, default_max_output_tokens=65536, max_input_tokens=1048576, compression_output_tokens=40000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Gemini 2.5 Pro', prompt_variant='gemini')
        self._registry['gemini-2.5-flash'] = ModelConfig(model_name='gemini-2.5-flash', provider='google', context_window=1114112, default_max_output_tokens=65536, max_input_tokens=1048576, compression_output_tokens=40000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Gemini 2.5 Flash', prompt_variant='gemini')
        self._registry['MiniMax-M2'] = ModelConfig(model_name='MiniMax-M2', provider='minimax', context_window=204800, default_max_output_tokens=32000, compression_output_tokens=10000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='MiniMax-M2')
        self._registry['MiniMax-M2.5'] = ModelConfig(model_name='MiniMax-M2.5', provider='minimax', context_window=204800, default_max_output_tokens=32000, compression_output_tokens=10000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='MiniMax-M2.5')
        self._registry['MiniMax-M2.7'] = ModelConfig(model_name='MiniMax-M2.7', provider='minimax', context_window=204800, default_max_output_tokens=32000, compression_output_tokens=10000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='MiniMax-M2.7')
        self._registry['glm-4.6'] = ModelConfig(model_name='glm-4.6', provider='z.ai', context_window=200000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='glm 4.6')
        self._registry['glm-4.7'] = ModelConfig(model_name='glm-4.7', provider='z.ai', context_window=200000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='glm 4.7')
        self._registry['glm-5'] = ModelConfig(model_name='glm-5', provider='z.ai', context_window=200000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='glm 5')
        self._registry['glm-5.1'] = ModelConfig(model_name='glm-5.1', provider='z.ai', context_window=200000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='glm 5.1')
        self._registry['glm-5-SH'] = ModelConfig(model_name='glm-5-SH', provider='verdent', context_window=200000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='glm 5')
        self._registry['kimi-k2-0905-preview'] = ModelConfig(model_name='kimi-k2-0905-preview', provider='moonshotai', context_window=262144, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=False, display_name='Kimi k2 0905')
        self._registry['kimi-k2-thinking'] = ModelConfig(model_name='kimi-k2-thinking', provider='moonshotai', context_window=262144, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Kimi k2 Thinking')
        self._registry['kimi-k2-turbo-preview'] = ModelConfig(model_name='kimi-k2-turbo-preview', provider='moonshotai', context_window=262144, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=False, display_name='Kimi k2 Turbo')
        self._registry['kimi-k2-thinking-turbo'] = ModelConfig(model_name='kimi-k2-thinking-turbo', provider='moonshotai', context_window=262144, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Kimi k2 Thinking Turbo')
        self._registry['kimi-k2.5'] = ModelConfig(model_name='kimi-k2.5', provider='moonshotai', context_window=262144, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Kimi K2.5')
        self._registry['kimi-k2.6'] = ModelConfig(model_name='kimi-k2.6', provider='moonshotai', context_window=262144, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Kimi K2.6')
        self._registry['z-ai/glm-4.6:exacto'] = ModelConfig(model_name='z-ai/glm-4.6:exacto', provider='openrouter', context_window=202752, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GLM 4.6')
        self._registry['moonshotai/kimi-k2-0905:exacto'] = ModelConfig(model_name='moonshotai/kimi-k2-0905:exacto', provider='openrouter', context_window=262144, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=False, display_name='Kimi k2')
        self._registry['moonshotai/kimi-k2-thinking'] = ModelConfig(model_name='moonshotai/kimi-k2-thinking', provider='openrouter', context_window=262144, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=False, display_name='Kimi k2 Thinking')
        self._registry['deepseek/deepseek-v3.1-terminus:exacto'] = ModelConfig(model_name='deepseek/deepseek-v3.1-terminus:exacto', provider='openrouter', context_window=131072, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='DeepSeek V3.1 Terminus')
        self._registry['openai/gpt-oss-120b:exacto'] = ModelConfig(model_name='openai/gpt-oss-120b:exacto', provider='openrouter', context_window=131072, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='GPT-OSS 120B')
        self._registry['qwen/qwen3-coder:exacto'] = ModelConfig(model_name='qwen/qwen3-coder:exacto', provider='openrouter', context_window=262144, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='Qwen3 Coder')
        self._registry['deepseek-reasoner'] = ModelConfig(model_name='deepseek-reasoner', provider='deepseek', context_window=128000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='DeepSeek V3.2 Reasoner')
        self._registry['deepseek-chat'] = ModelConfig(model_name='deepseek-chat', provider='deepseek', context_window=128000, default_max_output_tokens=4000, compression_output_tokens=3000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=False, display_name='DeepSeek V3.2 Chat')
        self._registry['deepseek-v4-flash'] = ModelConfig(model_name='deepseek-v4-flash', provider='deepseek', context_window=1000000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='DeepSeek V4 Flash')
        self._registry['deepseek-v4-pro'] = ModelConfig(model_name='deepseek-v4-pro', provider='deepseek', context_window=1000000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='DeepSeek V4 Pro')
        self._registry['deepseek/deepseek-v3.2'] = ModelConfig(model_name='deepseek/deepseek-v3.2', provider='novita', context_window=128000, default_max_output_tokens=32000, compression_output_tokens=20000, compression_threshold_ratio=0.85, token_to_char_ratio=2, supports_tools_streaming=True, supports_thinking=True, display_name='DeepSeek V3.2')
        self._registry.update(_var_var_9)
        self._init_aliases()

    def _init_aliases(self):
        self._aliases['claude-sonnet-4-5'] = 'claude-sonnet-4-5@20250929'
        self._aliases['claude-opus-4-5'] = 'claude-opus-4-5@20251101'
        self._aliases['claude-sonnet-4'] = 'claude-sonnet-4-6'
        self._aliases['claude'] = 'claude-sonnet-4-6'
        self._aliases['gpt5'] = 'gpt-5'
        self._aliases['gemini-pro'] = 'gemini-2.5-pro'
        self._aliases['gemini-flash'] = 'gemini-2.5-flash'
        self._aliases['minimax/MiniMax-M2'] = 'MiniMax-M2'
        self._aliases['MiniMaxAI/MiniMax-M2'] = 'MiniMax-M2'
        self._aliases['minimax/MiniMax-M2.5'] = 'MiniMax-M2.5'
        self._aliases['MiniMaxAI/MiniMax-M2.5'] = 'MiniMax-M2.5'
        self._aliases['minimax/MiniMax-M2.7'] = 'MiniMax-M2.7'
        self._aliases['MiniMaxAI/MiniMax-M2.7'] = 'MiniMax-M2.7'
        self._aliases['openai/gpt-5'] = 'gpt-5'
        self._aliases['openai/gpt-5.1'] = 'gpt-5.1'
        self._aliases['openai/gpt-5.2'] = 'gpt-5.2'
        self._aliases['openai/gpt-5.4'] = 'gpt-5.4'
        self._aliases['openai/gpt-5-codex'] = 'gpt-5-codex'
        self._aliases['openai/gpt-5.1-codex'] = 'gpt-5.1-codex'
        self._aliases['openai/gpt-5.2-codex'] = 'gpt-5.2-codex'
        self._aliases['openai/gpt-5.3-codex'] = 'gpt-5.3-codex'
        self._aliases['anthropic/claude-sonnet-4.6'] = 'claude-sonnet-4-6'
        self._aliases['anthropic/claude-opus-4.6'] = 'claude-opus-4-6'
        self._aliases['anthropic/claude-opus-4.7'] = 'claude-opus-4-7'
        self._aliases['anthropic/claude-sonnet-4.5'] = 'claude-sonnet-4-5@20250929'
        self._aliases['anthropic/claude-opus-4.5'] = 'claude-opus-4-5@20251101'
        self._aliases['anthropic/claude-haiku-4.5'] = 'claude-haiku-4-5@20251001'
        self._aliases['anthropic/claude-sonnet-4@20250514'] = 'claude-sonnet-4@20250514'
        self._aliases['anthropic/claude-opus-4-7-1m'] = 'claude-opus-4-7-1m'
        self._aliases['anthropic/claude-opus-4-6-1m'] = 'claude-opus-4-6-1m'
        self._aliases['anthropic/claude-sonnet-4-6-1m'] = 'claude-sonnet-4-6-1m'
        self._aliases['google/gemini-2.5-pro'] = 'gemini-2.5-pro'
        self._aliases['google/gemini-2.5-flash'] = 'gemini-2.5-flash'
        self._aliases['google/gemini-3.1-pro-preview'] = 'gemini-3.1-pro-preview'
        self._aliases['google/gemini-3-flash-preview'] = 'gemini-3-flash-preview'
        self._aliases['z-ai/glm-5'] = 'glm-5'
        self._aliases['z-ai/glm-5.1'] = 'glm-5.1'
        self._aliases['moonshotai/kimi-k2.5'] = 'kimi-k2.5'
        self._aliases['moonshotai/kimi-k2-0905-preview'] = 'kimi-k2-0905-preview'
        self._aliases['moonshotai/kimi-k2-thinking'] = 'kimi-k2-thinking'

    def _parse_local_models_payload(self, payload):
        _var_var_10 = []
        if isinstance(payload, list):
            for _var_var_10 in payload:
                return list
            if isinstance(payload, dict):
                _var_var_11 = payload.get('providers')
                if isinstance(_var_var_11, list):
                    for _var_var_10 in _var_var_11:
                        return list
                    if 'type' in payload:
                        if 'models' in payload:
                            _var_var_10 = [payload]
                _var_var_12 = {}
                _var_var_13 = {}
                for _var_var_14 in _var_var_10:
                    _var_var_15 = str(_var_var_14.get('type', 'unknown')).strip().lower()
                    _var_var_16 = _var_var_14.get('models', [])
                    if not isinstance(_var_var_16, list):
                        pass
                for _var_var_17 in _var_var_16:
                    if not isinstance(_var_var_17, dict):
                        pass
                _var_var_18 = str(_var_var_17.get('model_name', '')).strip()
                if not _var_var_18:
                    pass
            _var_var_19 = self._convert_local_model_to_config(_var_var_15, _var_var_17)
            _var_var_12[_var_var_19.model_name] = _var_var_19
            _var_var_20 = f"{_var_var_15}/{_var_var_19.model_name}"
            _var_var_21 = f"{_var_var_15}:{_var_var_19.model_name}"
            _var_var_13[_var_var_20] = _var_var_19.model_name
            _var_var_13[_var_var_21] = _var_var_19.model_name
            _var_var_13[_var_var_20.lower()] = _var_var_19.model_name
            _var_var_13[_var_var_21.lower()] = _var_var_19.model_name
        return (_var_var_12, _var_var_13)

    def _normalize_threshold_ratio(self, model_item):
        _var_var_23 = model_item.get('compression_threshold_ratio', model_item.get('compression_threshold', 0.85))
        try:
            _var_var_24 = float(_var_var_23)
        except (TypeError, ValueError):
            pass
        if _var_var_24 > 1:
            return _var_var_24 / 100
        return _var_var_24

    def _infer_prompt_variant(self, model_name):
        _var_var_25 = model_name.lower()
        if _var_var_25.startswith('gpt-'):
            if 'codex' in _var_var_25:
                return 'gpt-codex'
        if _var_var_25.startswith('gemini-'):
            return 'gemini'
        return 'default'

    def _convert_local_model_to_config(self, provider, model_item):
        _var_var_18 = str(model_item.get('model_name', '')).strip()
        _var_var_26 = str(model_item.get('prompt_variant', self._infer_prompt_variant(_var_var_18))).strip() or 'default'
        _var_var_27 = model_item.get('default_max_output_tokens', model_item.get('max_output_tokens', 32000))
        _var_var_28 = model_item.get('allow_thinking', model_item.get('supports_thinking', False))
        _var_var_29 = model_item.get('anthropic_beta_features', [])
        if not isinstance(_var_var_29, list):
            _var_var_29 = []
        return ModelConfig(model_name=_var_var_18, provider=provider or 'unknown', context_window=int(model_item.get('context_window', 200000)), default_max_output_tokens=int(_var_var_27), compression_output_tokens=int(model_item.get('compression_output_tokens', 20000)), compression_threshold_ratio=self._normalize_threshold_ratio(model_item), max_input_tokens=int(model_item.get('max_input_tokens', 0)), token_to_char_ratio=float(model_item.get('token_to_char_ratio', 2)), supports_tools_streaming=bool(model_item.get('supports_tools_streaming', True)), supports_thinking=bool(_var_var_28), display_name=model_item.get('display_name'), anthropic_beta_features=_var_var_29, context_management_policy=model_item.get('context_management_policy'), prompt_variant=_var_var_26)

    def _refresh_from_local_models_file_if_changed(self):
        _var_var_1 = self.MODELS_FILE_PATH
        if not _var_var_1.exists():
            pass
        else:
            pass
        try:
            _var_var_30 = _var_var_1.stat().st_mtime
            if _var_var_30 <= self._models_file_mtime:
                pass
            else:
                self._load_from_local_models_file()
                logger.info('Model registry reloaded from local file: %s', _var_var_1)
        except Exception:
            _var_var_8 = None
            logger.warning('Check models.json update failed: %s', _var_var_8)

    def _resolve_model_name(self, model_name):
        _var_var_31 = model_name or ''.strip()
        if not _var_var_31:
            return _var_var_31
        if _var_var_31 in self._aliases:
            return self._aliases[_var_var_31]
        _var_var_32 = _var_var_31.lower()
        if _var_var_32 in self._aliases:
            return self._aliases[_var_var_32]
        return _var_var_31

    def _apply_overrides(self, config, overrides):
        if isinstance(config.context_management_policy, dict):
            return config.context_management_policy.copy()
        _var_var_33 = ModelConfig(model_name=config.model_name, provider=config.provider, context_window=config.context_window, default_max_output_tokens=config.default_max_output_tokens, compression_output_tokens=config.compression_output_tokens, compression_threshold_ratio=config.compression_threshold_ratio, max_input_tokens=config.max_input_tokens, token_to_char_ratio=config.token_to_char_ratio, supports_tools_streaming=config.supports_tools_streaming, supports_thinking=config.supports_thinking, display_name=config.display_name, anthropic_beta_features=config.anthropic_beta_features.copy(), context_management_policy=config.context_management_policy, prompt_variant=config.prompt_variant)
        if overrides:
            for _var_var_31, _var_var_34 in overrides.items():
                if hasattr(_var_var_33, _var_var_31):
                    if _var_var_34 is not None:
                        setattr(_var_var_33, _var_var_31, _var_var_34)
        return _var_var_33

    def get_model_config(self, model_name, overrides):
        self._refresh_from_local_models_file_if_changed()
        _var_var_35 = self._resolve_model_name(model_name)
        _var_var_36 = None
        _var_var_37 = False
        if model_name.endswith(BYOK_MODEL_SUFFIX):
            try:
                from resources.resource import get_request_byok_config
                _var_var_36 = get_request_byok_config()
            except Exception:
                _var_var_36 = None
        if isinstance(_var_var_36, list):
            for _var_var_39 in _var_var_36:
                if model_name in _var_var_39.get('models', []):
                    _var_var_37 = True
        if _var_var_37:
            if not (self._initialized and self.MODELS_FILE_PATH.exists()):
                raise KeyError(f"BYOK requires model config file: {self.MODELS_FILE_PATH}. Please sync models.json before requesting BYOK model.")
            else:
                if _var_var_35 not in self._registry:
                    _var_var_40 = ''
                    if isinstance(_var_var_36, list) and _var_var_36:
                        for _var_var_11 in _var_var_36:
                            if _var_var_11:
                                _var_var_40 = f" (providers={','.join(_var_var_11)})"
                        _var_var_41 = ', '.join(sorted(self._registry.keys())[:10])
                        raise KeyError(f"BYOK model {model_name}{_var_var_40} not found in {self.MODELS_FILE_PATH}. sample models: [{_var_var_41}]")
                    return self._apply_overrides(self._registry[_var_var_35], overrides)
            if model_name.endswith(BYOK_MODEL_SUFFIX):
                raise KeyError(f"BYOK model {model_name} not found in byok_config. Please check your BYOK configuration.")
            if _var_var_35 in self._registry:
                return self._apply_overrides(self._registry[_var_var_35], overrides)
            logger.warning("Unknown regular model '%s' not found in model registry, passing through as-is", _var_var_35)
            return self._apply_overrides(self._default_config(_var_var_35), overrides)

    def list_models(self):
        self._refresh_from_local_models_file_if_changed()
        return self._registry.items()()

    def get_provider_models(self, provider):
        self._refresh_from_local_models_file_if_changed()
        return self._registry.items()()

    def config_version(self):
        return self._config_version

    def initialized(self):
        return self._initialized

    async def init_from_proxy(self):
        return self._load_from_local_models_file()

    async def check_and_refresh(self, remote_version):
        async with self._refresh_lock as _var_var_45:
            self._refresh_from_local_models_file_if_changed()
            if not None:
                pass
        await __AEXIT_CLEANUP__
    config_version = ('return', int)()
    initialized = ('return', bool)()

_registry = ModelRegistry()

def get_registry():
    return _registry


async def init_registry_from_proxy():
    pass


async def check_and_refresh_registry(remote_version):
    pass


def get_model_config(model_name, overrides):
    return _registry.get_model_config(model_name, overrides)


def list_models():
    return _registry.list_models()


def get_provider_models(provider):
    return _registry.get_provider_models(provider)


def extract_model_name(model_obj):
    if model_obj is None:
        pass
    else:
        if isinstance(model_obj, str):
            if model_obj.strip():
                return model_obj.strip()
        else:
            for _var_var_46 in ('_model_name', 'agent_model', 'model'):
                if hasattr(model_obj, _var_var_46):
                    _var_var_34 = getattr(model_obj, _var_var_46, None)
                    if _var_var_34:
                        if isinstance(_var_var_34, str):
                            if _var_var_34.strip():
                                return _var_var_34.strip()
            return


def is_gpt_variant(model_name):
    if not model_name:
        return False
    try:
        _var_var_19 = get_model_config(model_name)
        return getattr(_var_var_19, 'prompt_variant', 'default').startswith('gpt')
    except Exception:
        return 'gpt' in model_name.lower()


def is_gpt_variant_from_state(session_state):
    _var_var_18 = str(session_state or {}.get('agent_model', '') or '')
    return is_gpt_variant(_var_var_18)


def get_model_display_info(model_name):
    _var_var_19 = get_model_config(model_name)
    _var_var_47 = _var_var_19.model_name.split('@', 1)[0]
    _var_var_48 = _var_var_19.display_name or _var_var_47
    _var_var_49 = _var_var_19.model_name.replace('@', '-')
    if _var_var_49.endswith(BYOK_MODEL_SUFFIX):
        _var_var_49 = _var_var_49[:-len(BYOK_MODEL_SUFFIX)].strip()
    _var_var_49 = re.sub('-PTU$', '', _var_var_49)
    return (_var_var_48, _var_var_49)