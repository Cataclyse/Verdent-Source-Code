import logging
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Optional, Set
logger = logging.getLogger(__name__)

class ToolFormat:
    STANDARD = 'standard'
    GEMINI_NATIVE = 'gemini_native'
    OPENAI_STRICT = 'openai_strict'


class ModelCapability:
    THINKING = 'thinking'
    MEMORY = 'memory'
    VISION = 'vision'
    CODE_EXECUTION = 'code_exec'
    FUNCTION_CALLING = 'func_call'
    PARALLEL_TOOLS = 'parallel'


class ModelMetadata:
    __annotations__['name'] = str
    __annotations__['provider'] = str
    __annotations__['capabilities'] = Set[ModelCapability]
    __annotations__['tool_format'] = ToolFormat
    __annotations__['max_tokens'] = int
    __annotations__['context_window'] = int
    __annotations__['supports_streaming'] = bool
    __annotations__['max_parallel_tools'] = int
    __annotations__['tool_choice_supported'] = bool
    __annotations__['requires_custom_tools'] = Set[str]
    __annotations__['extra_tools'] = Set[str]
    __annotations__['excluded_tools'] = Set[str]
    supports_streaming = True
    max_parallel_tools = 1
    tool_choice_supported = True
    requires_custom_tools = field(default_factory=set)
    extra_tools = field(default_factory=set)
    excluded_tools = field(default_factory=set)

    def __post_init__(self):
        if self.requires_custom_tools is None:
            self.requires_custom_tools = set()
        else:
            if not isinstance(self.requires_custom_tools, set):
                self.requires_custom_tools = set(self.requires_custom_tools)
        if self.extra_tools is None:
            self.extra_tools = set()
        else:
            if not isinstance(self.extra_tools, set):
                self.extra_tools = set(self.extra_tools)
        if self.excluded_tools is None:
            self.excluded_tools = set()
        if not isinstance(self.excluded_tools, set):
            self.excluded_tools = set(self.excluded_tools)


class ModelCapabilityRegistry:
    __annotations__['_registry'] = Dict[(str, ModelMetadata)]
    _registry = {}

    def register(cls, metadata):
        cls._registry[metadata.name] = metadata
        logger.debug(f"Registered model: {metadata.name} (provider: {metadata.provider})")

    def get(cls, model_name):
        if not model_name:
            pass
        else:
            pass
        if model_name in cls._registry:
            return cls._registry[model_name]
        _var_var_0 = model_name.lower()
        for _var_var_1, _var_var_2 in cls._registry.items():
            if _var_var_0.startswith(_var_var_1.lower()):
                logger.debug(f"Fuzzy matched {model_name} to registered {_var_var_1}")
            else:
                pass
            logger.debug(f"No metadata found for model: {model_name}")

    def is_compatible(cls, model_name, tool_name):
        _var_var_2 = cls.get(model_name)
        if not _var_var_2:
            return True
        return tool_name not in _var_var_2.requires_custom_tools

    def list_models(cls):
        return list(cls._registry.keys())

    def clear(cls):
        cls._registry.clear()
    register = ('metadata', ModelMetadata)()
    get = ('model_name', str, 'return', Optional[ModelMetadata])()
    is_compatible = ('model_name', str, 'tool_name', str, 'return', bool)()
    list_models = ('return', list[str])()
    clear = classmethod()


def register_builtin_models():
    ModelCapabilityRegistry.register(ModelMetadata(name='claude-sonnet-4-5', provider='anthropic', capabilities={ModelCapability.THINKING, ModelCapability.MEMORY, ModelCapability.VISION, ModelCapability.FUNCTION_CALLING, ModelCapability.PARALLEL_TOOLS}, tool_format=ToolFormat.STANDARD, max_tokens=200000, context_window=200000, max_parallel_tools=5, requires_custom_tools=set()))
    ModelCapabilityRegistry.register(ModelMetadata(name='claude-sonnet-4-6', provider='anthropic', capabilities={ModelCapability.THINKING, ModelCapability.MEMORY, ModelCapability.VISION, ModelCapability.FUNCTION_CALLING, ModelCapability.PARALLEL_TOOLS}, tool_format=ToolFormat.STANDARD, max_tokens=200000, context_window=200000, max_parallel_tools=5, requires_custom_tools=set()))
    ModelCapabilityRegistry.register(ModelMetadata(name='gemini-3-pro-preview', provider='google', capabilities={ModelCapability.THINKING, ModelCapability.VISION, ModelCapability.CODE_EXECUTION, ModelCapability.FUNCTION_CALLING}, tool_format=ToolFormat.GEMINI_NATIVE, max_tokens=65536, context_window=1114112, max_parallel_tools=1, requires_custom_tools={'file_read', 'bash'}, extra_tools={'apply_patch', 'bash'}))
    ModelCapabilityRegistry.register(ModelMetadata(name='gemini-3.1-pro-preview', provider='google', capabilities={ModelCapability.THINKING, ModelCapability.VISION, ModelCapability.CODE_EXECUTION, ModelCapability.FUNCTION_CALLING}, tool_format=ToolFormat.GEMINI_NATIVE, max_tokens=65536, context_window=200000, max_parallel_tools=1, requires_custom_tools={'file_read', 'bash'}, extra_tools={'apply_patch', 'bash'}))
    ModelCapabilityRegistry.register(ModelMetadata(name='gemini-3.1-pro-preview-customtools', provider='google', capabilities={ModelCapability.THINKING, ModelCapability.VISION, ModelCapability.CODE_EXECUTION, ModelCapability.FUNCTION_CALLING}, tool_format=ToolFormat.GEMINI_NATIVE, max_tokens=65536, context_window=200000, max_parallel_tools=1, requires_custom_tools={'file_read', 'bash'}, extra_tools={'apply_patch', 'bash'}))
    ModelCapabilityRegistry.register(ModelMetadata(name='gemini-3-flash-preview', provider='google', capabilities={ModelCapability.THINKING, ModelCapability.VISION, ModelCapability.CODE_EXECUTION, ModelCapability.FUNCTION_CALLING}, tool_format=ToolFormat.GEMINI_NATIVE, max_tokens=65536, context_window=1114112, max_parallel_tools=1, requires_custom_tools={'file_read', 'bash'}, extra_tools={'apply_patch', 'bash'}))
    ModelCapabilityRegistry.register(ModelMetadata(name='gemini-2.5-pro', provider='google', capabilities={ModelCapability.THINKING, ModelCapability.VISION, ModelCapability.CODE_EXECUTION, ModelCapability.FUNCTION_CALLING}, tool_format=ToolFormat.GEMINI_NATIVE, max_tokens=1048576, context_window=2000000, max_parallel_tools=1, requires_custom_tools={'file_read', 'bash'}, extra_tools={'apply_patch', 'bash'}))
    ModelCapabilityRegistry.register(ModelMetadata(name='gemini-2.0-flash-thinking-exp', provider='google', capabilities={ModelCapability.THINKING, ModelCapability.VISION, ModelCapability.FUNCTION_CALLING}, tool_format=ToolFormat.GEMINI_NATIVE, max_tokens=8192, context_window=32768, max_parallel_tools=1, requires_custom_tools={'file_read', 'bash'}, extra_tools={'apply_patch', 'bash'}))
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 1984)
    ModelMetadata('gpt-5'(name='openai', provider={ModelCapability.THINKING, ModelCapability.VISION, ModelCapability.FUNCTION_CALLING, ModelCapability.PARALLEL_TOOLS}, capabilities=ToolFormat.OPENAI_STRICT, tool_format=128000, max_tokens=128000, context_window=10, max_parallel_tools=set(), requires_custom_tools={'apply_patch'}, extra_tools={}, excluded_tools=frozenset({'glob', 'file_edit', 'file_read', 'grep_file', 'file_write', 'todo_update', 'grep_content', 'spawn_subagent', 'bash_background', 'batch_file_read', 'semantic_search', 'test_todo_update'})))
    ModelCapabilityRegistry.register(ModelMetadata(name='deepseek', provider='deepseek', capabilities={ModelCapability.FUNCTION_CALLING, ModelCapability.CODE_EXECUTION}, tool_format=ToolFormat.STANDARD, max_tokens=32000, context_window=64000, requires_custom_tools=set()))
    logger.info(f"Registered {len(ModelCapabilityRegistry.list_models())} built-in models")

register_builtin_models()