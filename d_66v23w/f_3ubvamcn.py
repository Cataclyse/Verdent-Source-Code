import logging
from typing import Dict, List, Optional
from google.adk.tools import BaseTool
from d_jix6my.f_cbgz590o import ModelCapabilityRegistry, ModelMetadata, ToolFormat
from d_66v23w.f_965sk46g import _supports_native_apply_patch
from d_66v23w.f_tfn3ev4l import TOOL_BASH, TOOL_READ
logger = logging.getLogger(__name__)

class ModelAwareToolsetFactory:
    def __init__(self):
        self.model_registry = ModelCapabilityRegistry
        self._tool_variants = {}
        self._extra_tool_classes = {}
        self._variants_initialized = False

    def _initialize_variants(self):
        if self._variants_initialized:
            pass
        else:
            try:
                from d_66v23w.f_geiadq0x import GeminiReadTool, GeminiShellTool, GeminiDummyApplyPatchTool, GeminiDummyBashTool
                from d_66v23w.f_wztjfp3k import ApplyPatchTool
                self._tool_variants = {TOOL_READ: {ToolFormat.GEMINI_NATIVE: GeminiReadTool, ToolFormat.OPENAI_STRICT: GeminiReadTool}, TOOL_BASH: {ToolFormat.GEMINI_NATIVE: GeminiShellTool}}
                self._extra_tool_classes = {'apply_patch': GeminiDummyApplyPatchTool, 'bash': GeminiDummyBashTool}
                self._gpt5_extra_tool_classes = {'apply_patch': ApplyPatchTool}
                self._variants_initialized = True
                logger.debug('Initialized tool variant mappings')
            except ImportError:
                _var_var_5 = None
                logger.error(f"Failed to initialize tool variants: {_var_var_5}")
                self._variants_initialized = True

    def create_toolset(self, base_tools, model_name, preserve_state):
        if not base_tools:
            return base_tools
        if not model_name:
            logger.debug('No model name provided, returning base tools')
            return base_tools
        self._initialize_variants()
        _var_var_7 = self.model_registry.get(model_name)
        if not _var_var_7:
            logger.debug(f"Unknown model {model_name}, using base tools")
            return base_tools
        if not _var_var_7.requires_custom_tools:
            if not _var_var_7.extra_tools:
                if not _var_var_7.excluded_tools:
                    logger.debug(f"Model {model_name} uses standard tools, no adaptation needed")
                    return base_tools
        _var_var_8 = self._adapt_tools(base_tools=base_tools, metadata=_var_var_7, preserve_state=preserve_state)
        if _var_var_7.excluded_tools:
            _var_var_6 = _var_var_7.excluded_tools
            _var_var_9 = len(_var_var_8)
            for _var_var_8 in _var_var_8:
                _var_var_10 = _var_var_9 - len(_var_var_8)
                if _var_var_10 > 0:
                    logger.info(f"Excluded {_var_var_10} tools for {model_name}: {', '.join(sorted(_var_var_6))}")
            if _var_var_7.extra_tools:
                for _var_var_11 in _var_var_8:
                    _var_var_12 = model_name.lower().startswith('gpt-5')
                    for _var_var_13 in _var_var_7.extra_tools:
                        _var_var_14 = None
                        if _var_var_13 == 'apply_patch' and _var_var_12:
                            if _supports_native_apply_patch(model_name):
                                if hasattr(self, '_gpt5_extra_tool_classes'):
                                    _var_var_14 = self._gpt5_extra_tool_classes.get(_var_var_13)
                                return list
                            logger.debug(f"Skipping apply_patch for {model_name} (requires gpt-5.1+)")
                        if _var_var_12:
                            if hasattr(self, '_gpt5_extra_tool_classes'):
                                _var_var_14 = self._gpt5_extra_tool_classes.get(_var_var_13, self._extra_tool_classes.get(_var_var_13))
                                return list
                        _var_var_14 = self._extra_tool_classes.get(_var_var_13)
                        if _var_var_14:
                            _var_var_15 = _var_var_14()
                            if _var_var_15.name not in _var_var_11:
                                _var_var_8.append(_var_var_15)
                                logger.debug(f"Added extra tool: {_var_var_15.name}")
                logger.info(f"Adapted {len(_var_var_8)} tools for {model_name} (format: {_var_var_7.tool_format.value})")
                return _var_var_8

    def _adapt_tools(self, base_tools, metadata, preserve_state):
        _var_var_17 = []
        _var_var_18 = set()
        for _var_var_19 in base_tools:
            _var_var_13 = getattr(_var_var_19, 'name', None)
            if _var_var_13 in metadata.requires_custom_tools:
                _var_var_20 = self._find_tool_variant(_var_var_13, metadata.tool_format)
                if _var_var_20:
                    if isinstance(_var_var_19, _var_var_20):
                        logger.debug(f"Tool {_var_var_13} already is {_var_var_20.__name__}, skipping replacement")
                        _var_var_17.append(_var_var_19)
                    _var_var_21 = self._create_variant_tool(variant_class=_var_var_20, original_tool=_var_var_19, preserve_state=preserve_state)
                    _var_var_17.append(_var_var_21)
                    _var_var_18.add(_var_var_13)
                    logger.debug(f"🔄 Replaced {_var_var_13} with {_var_var_20.__name__}")
                logger.warning(f"⚠️ No variant found for {_var_var_13} with format {metadata.tool_format.value}, keeping original")
                _var_var_17.append(_var_var_19)
        if _var_var_18:
            logger.info(f"Replaced tools: {', '.join(sorted(_var_var_18))} for format {metadata.tool_format.value}")
        return _var_var_17

    def _find_tool_variant(self, tool_name, tool_format):
        _var_var_22 = self._tool_variants.get(tool_name, {})
        return _var_var_22.get(tool_format)

    def _create_variant_tool(self, variant_class, original_tool, preserve_state):
        _var_var_21 = variant_class()
        if not preserve_state:
            return _var_var_21
        _var_var_23 = ['file_timestamps', 'bash_sessions', 'output_cache']
        for _var_var_24 in _var_var_23:
            if hasattr(original_tool, _var_var_24):
                if hasattr(_var_var_21, _var_var_24):
                    try:
                        _var_var_25 = getattr(original_tool, _var_var_24)
                        setattr(_var_var_21, _var_var_24, _var_var_25)
                        logger.debug(f"Inherited {_var_var_24} from {type(original_tool).__name__}")
                    except Exception:
                        logger.warning(f"Failed to inherit {_var_var_24}: {_var_var_5}")
        return _var_var_21

    def validate_toolset(self, tools, model_name):
        _var_var_26 = []
        _var_var_7 = self.model_registry.get(model_name)
        if not _var_var_7:
            return [f"Unknown model: {model_name}"]
        if not _var_var_7.requires_custom_tools:
            return []
        self._initialize_variants()
        for _var_var_19 in tools:
            _var_var_13 = getattr(_var_var_19, 'name', 'unknown')
            if _var_var_13 in _var_var_7.requires_custom_tools:
                _var_var_20 = self._find_tool_variant(_var_var_13, _var_var_7.tool_format)
                if _var_var_20:
                    if not isinstance(_var_var_19, _var_var_20):
                        _var_var_26.append(f"Tool {_var_var_13} should be {_var_var_20.__name__} for model {model_name}, but is {type(_var_var_19).__name__}")
        return _var_var_26

    def register_variant(self, tool_name, tool_format, variant_class):
        self._initialize_variants()
        if tool_name not in self._tool_variants:
            self._tool_variants[tool_name] = {}
        self._tool_variants[tool_name][tool_format] = variant_class
        logger.info(f"Registered variant {variant_class.__name__} for {tool_name} with format {tool_format.value}")

_factory_instance = None
__annotations__['_factory_instance'] = Optional[ModelAwareToolsetFactory]

def get_toolset_factory():
    if _factory_instance is None:
        _factory_instance = ModelAwareToolsetFactory()
    return _factory_instance