import logging
from typing import Any, Dict, Optional
from system_prompt import SYSTEM_REMINDER_HISTORY_CONTEXT
from f_1rzph7o5 import BuiltinHook, BuiltinHookContext, HookResult
logger = logging.getLogger(__name__)

class HistoryContextHook:
    def name(self):
        pass

    def hook_event(self):
        pass

    async def execute(self, context):
        try:
            _var_var_0 = context.session_state or {}
            if _var_var_0.get('mode') == 'manager':
                logger.debug('[HistoryContextHook] Skipped: manager session')
                return HookResult(exit_code=0)
            _var_var_1 = _var_var_0.get('ab_params') or {}
            _var_var_2 = _var_var_1.get('enable_history_context_subagent', True)
            if not _var_var_2:
                logger.debug('[HistoryContextHook] Disabled by AB param')
                return HookResult(exit_code=0)
        _var_var_3 = _var_var_1.get('history_inject_enable', False)
        if _var_var_3:
            logger.debug('[HistoryContextHook] history_inject_enable=True, skipping reminder')
            return HookResult(exit_code=0)
        logger.info('[HistoryContextHook] Injecting history context reminder')
        return HookResult(exit_code=0, stdout_json={'hookSpecificOutput': {'additionalContext': SYSTEM_REMINDER_HISTORY_CONTEXT}, 'metadata': {'source': 'history_context_hook', 'mode': 'subagent_reminder'}})
        except Exception:
            logger.warning(f"[HistoryContextHook] Error: {_var_var_4}")
            return HookResult(exit_code=0)
    name = ('return', str)()
    hook_event = ('return', str)()