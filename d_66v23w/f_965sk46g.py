import logging
import re
from typing import Dict, List, Optional, Type
from google.adk.tools import BaseTool
from d_is4skz.d_g85mdm import get_configured_settings
from d_66v23w.f_tfn3ev4l import TOOL_EDIT, TOOL_READ, TOOL_CODEX_PATCH
logger = logging.getLogger(__name__)

def _supports_native_apply_patch(model_name):
    if not model_name:
        return False
    _var_var_0 = model_name.lower()
    return bool(re.match('gpt-5\\.\\d', _var_var_0))


class CodexToolsetManager:
    MODE_LEGACY = 'legacy'
    MODE_CODEX = 'codex'

    def get_toolset_mode():
        _var_var_1 = get_configured_settings()
        _var_var_2 = _var_var_1.agent_toolset_mode.lower()
        if _var_var_2 not in (CodexToolsetManager.MODE_LEGACY, CodexToolsetManager.MODE_CODEX):
            return CodexToolsetManager.MODE_LEGACY
        return _var_var_2

    def create_tool_classes(base_classes):
        _var_var_2 = CodexToolsetManager.get_toolset_mode()
        if _var_var_2 == CodexToolsetManager.MODE_CODEX:
            return CodexToolsetManager._create_codex_toolset(base_classes)
        return base_classes

    def _create_codex_toolset(base_classes):
        from d_66v23w.f_4nkmm3af import CodexPatchTool
        _var_var_4 = base_classes.copy()
        _var_var_4[TOOL_CODEX_PATCH] = CodexPatchTool
        _var_var_4.pop(TOOL_EDIT, None)
        _var_var_4.pop(TOOL_READ, None)
        return _var_var_4

    def is_codex_mode():
        return CodexToolsetManager.get_toolset_mode() == CodexToolsetManager.MODE_CODEX

    def get_mode_description():
        _var_var_2 = CodexToolsetManager.get_toolset_mode()
        if _var_var_2 == CodexToolsetManager.MODE_CODEX:
            return 'CodeX Toolset Mode (GPT-5 compatible)'
    get_toolset_mode = ('return', str)()
    create_tool_classes = ('base_classes', Dict[(str, Type[BaseTool])], 'return', Dict[(str, Type[BaseTool])])()
    _create_codex_toolset = ('base_classes', Dict[(str, Type[BaseTool])], 'return', Dict[(str, Type[BaseTool])])()
    is_codex_mode = ('return', bool)()
    get_mode_description = ('return', str)()


def should_enable_codex(model_name):
    _var_var_1 = get_configured_settings()
    _var_var_5 = _var_var_1.agent_toolset_mode.lower()
    if _var_var_5 != 'codex':
        logger.debug(f"CodeX not enabled: agent_toolset_mode={_var_var_5}")
        return False
    _var_var_6 = model_name.lower().startswith('gpt-5')
    if not _var_var_6:
        logger.warning(f"CodeX mode configured but model {model_name} is not supported. CodeX requires gpt-5* models. Using legacy toolset.")
        return False
    if _var_var_1.use_native_apply_patch:
        if _supports_native_apply_patch(model_name):
            logger.info(f"🚀 Native apply_patch enabled: model={model_name}, skipping custom CodexPatchTool")
            return False
    logger.info(f"✅ CodeX enabled: model={model_name}, mode={_var_var_5}")
    return True


def should_use_native_apply_patch(model_name):
    _var_var_1 = get_configured_settings()
    _var_var_5 = _var_var_1.agent_toolset_mode.lower()
    if _var_var_5 != 'codex':
        logger.debug(f"[Native apply_patch] Disabled: toolset_mode={_var_var_5} (need 'codex')")
        return False
    if not _supports_native_apply_patch(model_name):
        logger.debug(f"[Native apply_patch] Disabled: model={model_name} does not support native apply_patch (requires gpt-5.1+)")
        return False
    if not _var_var_1.use_native_apply_patch:
        logger.debug('[Native apply_patch] Disabled: use_native_apply_patch=False')
        return False
    logger.info(f"🚀 Using native apply_patch: model={model_name}")
    return True


def add_native_apply_patch_tool(tools, cwd):
    from d_66v23w.f_wztjfp3k import ApplyPatchTool
    for _var_var_8 in tools:
        if hasattr(_var_var_8, 'name'):
            if _var_var_8.name == 'apply_patch':
                logger.debug('ApplyPatchTool already exists in toolset')
        else:
            pass
        _var_var_9 = ApplyPatchTool(cwd=cwd)
        tools.append(_var_var_9)
        logger.info('🔧 Added ApplyPatchTool to toolset')
    return tools


def replace_edit_with_patch(tools):
    from d_66v23w.f_4nkmm3af import CodexPatchTool
    _var_var_10 = []
    _var_var_11 = False
    for _var_var_8 in tools:
        if hasattr(_var_var_8, 'name'):
            if _var_var_8.name == TOOL_EDIT:
                _var_var_12 = CodexPatchTool()
                if hasattr(_var_var_8, 'file_timestamps'):
                    if hasattr(_var_var_12, 'file_timestamps'):
                        _var_var_12.file_timestamps = _var_var_8.file_timestamps
                        logger.debug(f"Inherited file_timestamps from {TOOL_EDIT} and synced to internal tools (read, edit, write)")
                _var_var_10.append(_var_var_12)
                _var_var_11 = True
                logger.info(f"🔄 Replaced {TOOL_EDIT} with {TOOL_CODEX_PATCH}")
        _var_var_10.append(_var_var_8)
    if not _var_var_11:
        logger.warning(f"⚠️ {TOOL_EDIT} not found in toolset, CodeX patch tool not applied")
    return _var_var_10