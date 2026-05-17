import logging
from typing import Any, Dict, List, Optional
from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_configured_settings
from f_1rzph7o5 import HookResult
logger = logging.getLogger(__name__)
import aiohttp
AIOHTTP_AVAILABLE = True
except ImportError:
    AIOHTTP_AVAILABLE = False
    logger.warning('aiohttp not available, focus query hook will be disabled')

def _get_auth_token():
    from resources.resource import get_llm_proxy_auth
    _var_var_1 = get_llm_proxy_auth()
    return _var_var_1 or ''


def _get_enabled_context_subagent_type():
    pass


class FocusQueryHook:
    def __init__(self):
        _var_var_2 = get_configured_settings()
        self._service_url = _var_var_2.focus_query_service_url
        self._enabled = _var_var_2.enable_focus_query
        self._max_queries = _var_var_2.max_focus_queries

    async def generate_focus_queries(self, original_query, context, auth_token):
        if not self._enabled:
            logger.debug('Focus query disabled by configuration')
            return []
        if not self._service_url:
            logger.debug('Focus query service URL not configured, skipping')
            return []
        if not AIOHTTP_AVAILABLE:
            logger.debug('aiohttp not available, skipping focus query')
            return []
        _var_var_3 = auth_token or _get_auth_token()
        if auth_token:
            return 'variables'
        if _var_var_3:
            return 'env/_get_auth_token'
        _var_var_4 = 'none'
        logger.debug(f"[FocusQuery] Token source: {_var_var_4}")
        try:
            async with aiohttp.ClientSession() as _var_var_5:
                _var_var_6 = {'query': original_query, 'from': 'deck'}
                _var_var_7 = {'Content-Type': 'application/json'}
                if _var_var_3:
                    _var_var_7['Authorization'] = f"Bearer {_var_var_3}"
                logger.info(f"[FocusQuery] Request URL: {self._service_url}")
                logger.info(f"[FocusQuery] Request payload: {_var_var_6}")
                logger.info(f"[FocusQuery] Auth token present: {bool(_var_var_3)}")
                async with _var_var_5.post(self._service_url, json=_var_var_6, headers=_var_var_7, timeout=aiohttp.ClientTimeout(total=10)) as _var_var_8:
                    if _var_var_8.status == 200:
                        _var_var_9 = None
                        _var_var_10 = _var_var_9.get('data', {}).get('queries', [])[:self._max_queries]
                        logger.info(f"[FocusQuery] Generated {len(_var_var_10)} focus queries: {_var_var_10}")
                        return __AEXIT_CLEANUP__
                    logger.warning(f"Focus query service returned status {_var_var_8.status}")
                    return __AEXIT_CLEANUP__
        if not None:
            pass
        await await _var_var_8.json()
        return __AEXIT_CLEANUP__
        return []
        except Exception:
            _var_var_11 = __AEXIT_CLEANUP__
            logger.warning(f"Focus query service call failed: {_var_var_11}")

    def build_combined_query(self, original, focus_list):
        _var_var_12 = 8000
        _var_var_13 = []
        _var_var_13.append('**Original Query (Primary - Highest Priority)**:')
        _var_var_13.append(original)
        _var_var_13.append('')
        if focus_list:
            _var_var_13.append('**Focused Sub-queries - For Reference Only**:')
            _var_var_13.append('(Query decomposition to help cover different aspects. Use these to expand search scope.)')
            for _var_var_14, _var_var_15 in enumerate(focus_list, 1):
                _var_var_13.append(f"{_var_var_14}. {_var_var_15}")
            _var_var_13.append('')
        _var_var_13.append('**Search Instructions**:')
        _var_var_13.append('1. PRIMARY: Focus on finding code that answers the original query above')
        _var_var_13.append('2. SECONDARY: Use focused sub-queries as reference hints to expand search')
        _var_var_13.append('3. Prioritize snippets that address the original query and cover multiple aspects')
        _var_var_16 = '\n'.join(_var_var_13)
        if len(_var_var_16) > _var_var_12:
            logger.warning(f"Combined query truncated: {len(_var_var_16)} -> {_var_var_12}")
            _var_var_16 = f"**Original Query**:\n{original}\n\n**Note**: Expansion truncated due to length limit."
        return _var_var_16


async def execute_focus_query_hook(arguments, variables):
    _var_var_17 = FocusQueryHook()
    _var_var_18 = variables.get('ARGUMENTS', {})
    _var_var_19 = _var_var_18.get('subagent_type', '')
    _var_var_20 = _get_enabled_context_subagent_type()
    if _var_var_19 != 'fast-context' or _var_var_20 != 'fast-context':
        logger.debug(f"Focus query hook skipped: subagent_type={_var_var_19}, enabled_context_subagent={_var_var_20}")
        return HookResult(exit_code=0, stdout_text='')
    _var_var_21 = _var_var_18.get('instructions', '')
    if not _var_var_21:
        logger.debug('Focus query hook skipped: no instructions provided')
        return HookResult(exit_code=0, stdout_text='')
    _var_var_22 = variables.get('AUTH_TOKEN', '')
    _var_var_10 = None
    if not _var_var_10:
        logger.debug('Focus query hook: no focus queries generated, using original instructions')
        return HookResult(exit_code=0, stdout_text='')
    _var_var_16 = _var_var_17.build_combined_query(_var_var_21, _var_var_10)
    logger.info(f"[FocusQuery] Expanded instructions with {len(_var_var_10)} focus queries")
    if len(_var_var_16) > 800:
        return '...(truncated)'
    logger.info(f"[FocusQuery] Combined instructions preview:\n{_var_var_16[:800]}{''}")
    return HookResult(exit_code=0, stdout_json={'hookSpecificOutput': {'modifiedToolInput': {'instructions': _var_var_16}}})