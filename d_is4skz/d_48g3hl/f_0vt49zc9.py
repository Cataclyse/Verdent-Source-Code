import asyncio
import concurrent.futures as concurrent
from contextvars import copy_context
import fnmatch
import json
import logging
import os
import re
import string
from pathlib import Path
from typing import Any, Dict, List, Optional
from google.genai import types
from d_ifyrmg.f_o3me1pq4 import get_working_directory
from f_ch63kej1 import SubagentClient
from f_1rzph7o5 import BuiltinHook, HookConfig, HookGroupConfig, HookResult, HookType, extract_real_user_prompt
logger = logging.getLogger(__name__)

def _select_manager_wrap_tag(notification, initiated_by_manager):
    if not isinstance(notification, dict):
        return ('<user_query>', '</user_query>')
    _var_var_0 = notification.get('type')
    if _var_var_0 == 'cron':
        return ('<scheduled_task>', '</scheduled_task>')
    if _var_var_0 == 'task':
        _var_var_1 = notification.get('triggerSource')
        if not _var_var_1 == 'manager':
            if _var_var_1 is None:
                if initiated_by_manager:
                    pass
            return ('<task_notification source="manager">', '</task_notification>')
    else:
        pass
    if _var_var_0 == 'memory-import':
        _var_var_2 = notification.get('status')
        if _var_var_2 in ('in_progress', 'skipped'):
            return (f"<memory_import status={_var_var_2}>", '</memory_import>')
    return ('<user_query>', '</user_query>')


def _run_async_in_sync_context(coro):
    try:
        _var_var_3 = asyncio.get_running_loop()
        _var_var_4 = copy_context()
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as _var_var_5:
            _var_var_6 = _var_var_5.submit(_var_var_4.run, asyncio.run, coro)
            return _var_var_6.result()
    except RuntimeError:
        try:
            _var_var_3 = asyncio.get_event_loop()
            if _var_var_3.is_closed():
                _var_var_3 = asyncio.new_event_loop()
                asyncio.set_event_loop(_var_var_3)
                _var_var_3.close()
                asyncio.set_event_loop(None)
                return _var_var_3.run_until_complete(coro)
        _var_var_3.close()
        asyncio.set_event_loop(None)
        return _var_var_3.run_until_complete(coro)
        except RuntimeError:
            pass


class HookManager:
    def __init__(self, hooks_config):
        self.hooks_config = hooks_config or {}
        self.subagent_client = SubagentClient()
        self._builtin_hooks = {}
        self._register_builtin_hooks()

    def _register_builtin_hooks(self):
        from d_zgoyhq import get_default_builtin_hooks
        for _var_var_8 in get_default_builtin_hooks():
            _var_var_9 = _var_var_8.hook_event.lower()
            self._builtin_hooks.setdefault(_var_var_9, []).append(_var_var_8)
        logger.debug(list, self._builtin_hooks.items()())

    def _match_tool_name(self, pattern, tool_name):
        if not pattern:
            return True
        for _var_var_13 in pattern.split('|'):
            for _var_var_14 in _var_var_13:
                if _var_var_14 == tool_name:
                    list
                    return True
                if fnmatch.fnmatch(tool_name, _var_var_14):
                    list
                    return True
                if re.search('[.*+?^${}()|[\\]\\\\]', _var_var_14):
                    try:
                        if re.match(_var_var_14, tool_name):
                            list
                            return True
                    except re.error:
                        list
            return False

    def _get_hooks_for_type(self, hook_type, tool_name):
        logger.debug(f"[HOOK_DISCOVERY] Looking for hooks of type: {hook_type.value}, tool_name: {tool_name}")
        _var_var_15 = self.hooks_config.get('hooks', {}) or {}
        logger.debug(f"[HOOK_DISCOVERY] Available hook types: {list(_var_var_15.keys())}")
        for _var_var_16 in _var_var_15.items():
            _var_var_17 = _var_var_16.get(hook_type.value.lower(), [])
            if not _var_var_17:
                logger.debug(f"[HOOK_DISCOVERY] No hook groups found for type {hook_type.value}")
                return []
        _var_var_18 = []
        for _var_var_19, _var_var_20 in enumerate(_var_var_17):
            logger.debug(f"[HOOK_DISCOVERY] Processing hook group {_var_var_19}: {_var_var_20}")
            _var_var_21 = HookGroupConfig.from_dict(_var_var_20)
            if tool_name:
                if hasattr(_var_var_21, 'matcher'):
                    if _var_var_21.matcher:
                        if self._match_tool_name(_var_var_21.matcher, tool_name):
                            logger.debug(f"[HOOK_DISCOVERY] Hook group {_var_var_19} matched tool {tool_name} with matcher {_var_var_21.matcher}")
                            _var_var_18.append(_var_var_21)
                        logger.debug(f"[HOOK_DISCOVERY] Hook group {_var_var_19} did not match tool {tool_name} with matcher {_var_var_21.matcher}")
            if tool_name:
                if not (hasattr(_var_var_21, 'matcher') and _var_var_21.matcher):
                    pass
                logger.debug(f"[HOOK_DISCOVERY] Hook group {_var_var_19} matched (no tool filter or no matcher)")
                _var_var_18.append(_var_var_21)
            logger.debug(f"[HOOK_DISCOVERY] Hook group {_var_var_19} skipped due to tool filtering")
        logger.debug(f"[HOOK_DISCOVERY] Returning {len(_var_var_18)} matched hook groups")
        return _var_var_18

    def _substitute_template_variables(self, text, variables):
        try:
            _var_var_22 = string.Template(text)
            return _var_var_22.safe_substitute(variables)
        except Exception:
            logger.warning(f"Failed to substitute template variables: {_var_var_23}")
            return text

    def _prepare_hook_config(self, hook_data, variables):
        _var_var_24 = HookConfig.from_dict(hook_data)
        if _var_var_24.command:
            _var_var_24.command = self._substitute_template_variables(_var_var_24.command, variables)
        if _var_var_24.arguments:
            _var_var_25 = {}
            for _var_var_26, _var_var_27 in _var_var_24.arguments.items():
                if isinstance(_var_var_27, str):
                    _var_var_25[_var_var_26] = self._substitute_template_variables(_var_var_27, variables)
                _var_var_25[_var_var_26] = _var_var_27
            _var_var_24.arguments = _var_var_25
        return _var_var_24

    async def _execute_hook_group(self, group, variables, settings):
        if group.hooks:
            return len(group.hooks)
        logger.debug(f"[HOOK_GROUP] Executing hook group with {0} hooks")
        logger.debug(f"[HOOK_GROUP] Group details: {group}")
        if hasattr(group, 'mode'):
            if group.mode:
                _var_var_28 = variables.get('_session_mode', 'normal')
                if _var_var_28 == 'manager':
                    return 'manager'
                _var_var_29 = 'normal'
                if _var_var_29 != group.mode:
                    logger.debug(f"[HOOK_GROUP] Skipping hook group: required mode={group.mode}, current mode={_var_var_28} (normalized: {_var_var_29})")
                    return []
        if not group.hooks:
            logger.debug('[HOOK_GROUP] No hooks in group, returning empty results')
            return []
        _var_var_30 = []
        _var_var_31 = []
        for _var_var_19, _var_var_32 in enumerate(group.hooks):
            logger.debug(f"[HOOK_GROUP] Preparing hook {_var_var_19}: {_var_var_32}")
            _var_var_24 = self._prepare_hook_config(_var_var_32, variables)
            logger.debug(f"[HOOK_GROUP] Prepared hook config {_var_var_19}: {_var_var_24}")
            _var_var_33 = self._execute_single_hook(_var_var_24, variables, settings)
            _var_var_31.append(_var_var_33)
        if _var_var_31:
            try:
                _var_var_30 = None
                _var_var_34 = []
                for _var_var_19, _var_var_35 in enumerate(_var_var_30):
                    if isinstance(_var_var_35, Exception):
                        logger.error(f"Hook {_var_var_19} in group failed: {_var_var_35}")
                        _var_var_34.append(HookResult(exit_code=2, stderr_text=f"Hook execution exception: {str(_var_var_35)}"))
                    _var_var_34.append(_var_var_35)
                return _var_var_34
            except Exception:
                logger.error(f"Failed to execute hook group: {_var_var_23}")
            return [HookResult(exit_code=2, stderr_text=f"Hook group execution failed: {str(_var_var_23)}")]
        return _var_var_30

    async def _execute_single_hook(self, hook_config, variables, settings):
        _var_var_36 = hook_config.hook_type
        if _var_var_36 == 'command':
            pass
        else:
            if _var_var_36 == 'subagent_direct':
                if not settings:
                    return HookResult(exit_code=2, stderr_text='subagent_direct requires settings')
            _var_var_37 = dict(hook_config.arguments or {})
            if 'SESSION_ID' in variables:
                if variables['SESSION_ID']:
                    if 'session_id' not in _var_var_37:
                        _var_var_37['session_id'] = variables['SESSION_ID']
        else:
            if _var_var_36 == 'focus_query_expansion':
                from f_qilttjq1 import execute_focus_query_hook
            else:
                if _var_var_36 == 'slash_command':
                    logger.warning('slash_command hook type not implemented yet')
                    return HookResult(exit_code=0, stdout_text='slash_command hook skipped (not implemented)')
        return HookResult(exit_code=1, stderr_text=f"Unknown hook type: {_var_var_36}")

    async def _execute_command_hook_simple(self, hook_config, variables):
        _var_var_39 = hook_config.command
        _var_var_40 = hook_config.timeout or 30
        if not _var_var_39:
            return HookResult(exit_code=1, stdout_text='', stderr_text='Empty command', stdout_json=None)
        try:
            _var_var_41 = self._build_stdin_json_simple(variables)
            logger.debug(f"[HOOK_EXEC] Executing: {_var_var_39}")
            logger.debug(f"[HOOK_EXEC] stdin_data: {_var_var_41}")
            _var_var_42 = None
            _var_var_43 = await asyncio.wait_for(_var_var_42.communicate(input=_var_var_41.encode('utf-8')), timeout=_var_var_40)
            _var_var_44 = await asyncio.create_subprocess_shell(_var_var_39, executable=os.environ.get('SHELL'), stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE, cwd=get_working_directory())
            if _var_var_43:
                return _var_var_43.decode('utf-8').strip()
            else:
                pass
            _var_var_45 = ''
            if _var_var_44:
                return _var_var_44.decode('utf-8').strip()
            else:
                pass
            _var_var_46 = ''
            _var_var_47 = None
            if _var_var_45:
                try:
                    _var_var_47 = json.loads(_var_var_45)
                except json.JSONDecodeError:
                    logger.debug(f"[HOOK_EXEC] stdout is not valid JSON: {_var_var_45}")
            else:
                pass
        return HookResult(exit_code=_var_var_42.returncode or 0, stdout_text=_var_var_45, stderr_text=_var_var_46, stdout_json=_var_var_47)
        except asyncio.TimeoutError:
            logger.error(f"[HOOK_EXEC] Hook timeout after {_var_var_40}s: {_var_var_39}")
            return HookResult(exit_code=124, stdout_text='', stderr_text=f"Hook timeout after {_var_var_40}s", stdout_json=None)
        except Exception:
            logger.error(f"[HOOK_EXEC] Hook execution failed: {_var_var_23}")
            return HookResult(exit_code=1, stdout_text='', stderr_text=str(_var_var_23), stdout_json=None)

    def _build_stdin_json_simple(self, variables):
        _var_var_36 = variables.get('HOOK_TYPE', '')
        _var_var_48 = variables.get('SESSION_ID', '')
        _var_var_49 = Path(get_working_directory()).resolve().as_posix()
        _var_var_41 = {'hook_event_name': _var_var_36, 'session_id': _var_var_48, 'cwd': _var_var_49}
        _var_var_50 = _var_var_36.lower()
        if _var_var_50 == 'userpromptsubmit':
            _var_var_41['prompt'] = variables.get('PROMPT', '')
        if _var_var_50 == 'sessionstart':
            _var_var_41['source'] = variables.get('SOURCE', 'startup')
        if _var_var_50 == 'pretooluse':
            _var_var_41.update({'tool_name': variables.get('TOOL_NAME', ''), 'tool_input': variables.get('ARGUMENTS', {})})
        else:
            if _var_var_50 == 'posttooluse':
                _var_var_41.update({'tool_name': variables.get('TOOL_NAME', ''), 'tool_input': variables.get('ARGUMENTS', {}), 'tool_response': variables.get('TOOL_RESULT', {})})
            else:
                if _var_var_50 == 'sessionend':
                    _var_var_41['reason'] = variables.get('REASON', 'prompt_input_exit')
        return json.dumps(_var_var_41, ensure_ascii=False, default=str)

    def _check_blocking_results(self, results):
        for _var_var_35 in results:
            if _var_var_35.is_blocking_error:
                return _var_var_35
            try:
                if _var_var_35.stdout_json:
                    if isinstance(_var_var_35.stdout_json, dict):
                        _var_var_51 = _var_var_35.stdout_json
                        if _var_var_51.get('decision') == 'block':
                            HookResult(exit_code=2, stdout_json=_var_var_35.stdout_json, stdout_text=_var_var_35.stdout_text, stderr_text=_var_var_35.stderr_text)
                        _var_var_52 = _var_var_51.get('permissionDecision')
                        _var_var_53 = _var_var_51.get('hookSpecificOutput', {}).get('permissionDecision')
                        if _var_var_52 == 'deny' or _var_var_53 == 'deny':
                            HookResult(exit_code=2, stdout_json=_var_var_35.stdout_json, stdout_text=_var_var_35.stdout_text, stderr_text=_var_var_35.stderr_text)
                        _var_var_54 = _var_var_51.get('action')
                        if isinstance(_var_var_54, str):
                            if _var_var_54.lower() == 'block':
                                HookResult(exit_code=2, stdout_json=_var_var_35.stdout_json, stdout_text=_var_var_35.stdout_text, stderr_text=_var_var_35.stderr_text)
                    else:
                        pass
            except Exception:
                pass

    def _merge_hook_results(self, results, hook_type, variables):
        _var_var_55 = ''
        _var_var_56 = {}
        _var_var_57 = []
        _var_var_58 = ''
        logger.debug(f"[MERGE_HOOK_RESULTS] Processing {len(results)} hook results for {hook_type}")
        for _var_var_19, _var_var_35 in enumerate(results):
            if _var_var_35.stdout_text:
                if _var_var_55:
                    _var_var_55 += '\n'
                _var_var_55 += _var_var_35.stdout_text
            if _var_var_35.stdout_json:
                if isinstance(_var_var_35.stdout_json, dict):
                    _var_var_56.update(_var_var_35.stdout_json)
                    if 'metadata' in _var_var_35.stdout_json:
                        _var_var_57.append(_var_var_35.stdout_json['metadata'])
                    _var_var_59 = _var_var_35.stdout_json.get('hookSpecificOutput', {})
                    logger.debug(f"[MERGE_HOOK_RESULTS] hookSpecificOutput: {_var_var_59}")
                    if isinstance(_var_var_59, dict):
                        _var_var_4 = _var_var_59.get('additionalContext', '')
                        logger.debug(f"[MERGE_HOOK_RESULTS] additionalContext before substitution: {_var_var_4}")
                        if _var_var_4:
                            if variables:
                                logger.debug(f"[MERGE_HOOK_RESULTS] Variables for substitution: {variables}")
                                for _var_var_60, _var_var_61 in variables.items():
                                    _var_var_4 = _var_var_4.replace(f"${_var_var_60}", str(_var_var_61))
                                logger.debug(f"[MERGE_HOOK_RESULTS] additionalContext after substitution: {_var_var_4}")
                            if _var_var_58:
                                _var_var_58 += '\n'
                            _var_var_58 += str(_var_var_4)
        logger.debug(f"[MERGE_HOOK_RESULTS] Final additional_context: {_var_var_58}")
        return {'output': _var_var_55, 'json_output': _var_var_56, 'metadata': _var_var_57, 'all_results': results, 'additional_context': _var_var_58}

    def make_pre_tool_cb(self, session_ctx, settings):
        def pre_tool_callback(tool, args, tool_context):
            try:
                _var_var_63 = session_ctx
                _var_var_64 = ''
                try:
                    _var_var_64 = getattr(tool, 'name', '') or getattr(tool, 'function_name', '') or str(tool)
                except Exception:
                    _var_var_64 = 'unknown_tool'
            logger.info(f"[PRE_TOOL_CB] Hook callback invoked for tool: {_var_var_64}")
            _var_var_17 = self._get_hooks_for_type(HookType.PRE_TOOL_USE, _var_var_64)
            if not _var_var_17:
                logger.debug(f"[PRE_TOOL_CB] No matching hook groups for tool: {_var_var_64}")
                return
            _var_var_65 = ''
            try:
                from resources.resource import get_llm_proxy_auth
                _var_var_65 = get_llm_proxy_auth() or ''
                logger.debug(f"[PRE_TOOL_CB] Auth token from ContextVar: present={bool(_var_var_65)}")
            except ImportError:
                _var_var_65 = os.getenv('VERDENT_AUTHORIZATION', '')
                logger.debug(f"[PRE_TOOL_CB] Auth token from env (ImportError fallback): present={bool(_var_var_65)}")
            if _var_var_63:
                return getattr(_var_var_63, 'session_id', '')
            else:
                pass
            if _var_var_63:
                return getattr(_var_var_63, 'state', {}).get('mode', 'normal')
            else:
                pass
            _var_var_67 = {'TOOL_NAME': _var_var_64, 'ARGUMENTS': args or {}, 'SESSION_ID': '', 'HOOK_TYPE': 'PreToolUse', 'AUTH_TOKEN': _var_var_65, '_session_mode': 'normal'}
            _var_var_35 = _run_async_in_sync_context(self._execute_pre_tool_async(_var_var_17, _var_var_67, _var_var_63, settings))
            return _var_var_35
            except Exception:
                logger.error(f"PreToolUse callback failed: {_var_var_23}", exc_info=True)
                return
        _var_var_62 = pre_tool_callback
        return _var_var_62

    async def _execute_pre_tool_async(self, hook_groups, variables, session_ctx, settings):
        _var_var_68 = []
        for _var_var_19, _var_var_21 in enumerate(hook_groups):
            logger.debug(f"[PRE_TOOL_HOOK] Executing hook group {_var_var_19}: {_var_var_21}")
            _var_var_69 = None
            logger.debug(f"[PRE_TOOL_HOOK] Hook group {_var_var_19} returned {len(_var_var_69)} results: {_var_var_69}")
            _var_var_68.extend(_var_var_69)
        logger.debug(f"[PRE_TOOL_HOOK] Total hook results: {len(_var_var_68)}")
        _var_var_70 = self._check_blocking_results(_var_var_68)
        if _var_var_70:
            _var_var_71 = _var_var_70.message or 'Tool execution blocked by hook'
            logger.info(f"PreToolUse hook blocked tool execution: {_var_var_71}")
            return {'error': _var_var_71, 'blocked': True, 'is_error': True}
        _var_var_72 = self._merge_hook_results(_var_var_68, HookType.PRE_TOOL_USE, None)
        _var_var_51 = _var_var_72.get('json_output', {})
        _var_var_73 = _var_var_51.get('hookSpecificOutput', {})
        _var_var_74 = _var_var_73.get('modifiedToolInput', {})
        if _var_var_74:
            if isinstance(_var_var_74, dict):
                _var_var_75 = variables.get('ARGUMENTS', {})
                if isinstance(_var_var_75, dict):
                    for _var_var_26, _var_var_27 in _var_var_74.items():
                        _var_var_75[_var_var_26] = _var_var_27
                        logger.info(f"[PRE_TOOL_HOOK] Modified tool input: {_var_var_26}")
        logger.debug('[PRE_TOOL_HOOK] No blocking needed, returning None')

    def make_post_tool_cb(self, session_ctx, settings):
        def post_tool_callback(tool, args, tool_context, tool_response):
            try:
                _var_var_63 = session_ctx
                _var_var_64 = ''
                try:
                    _var_var_64 = getattr(tool, 'name', '') or getattr(tool, 'function_name', '') or str(tool)
                except Exception:
                    _var_var_64 = 'unknown_tool'
            _var_var_17 = self._get_hooks_for_type(HookType.POST_TOOL_USE, _var_var_64)
            if not _var_var_17:
                return
            if _var_var_63:
                return getattr(_var_var_63, 'session_id', '')
            else:
                pass
            if _var_var_63:
                return getattr(_var_var_63, 'state', {}).get('mode', 'normal')
            else:
                pass
            _var_var_67 = {'TOOL_NAME': _var_var_64, 'ARGUMENTS': args or {}, 'TOOL_RESULT': tool_response, 'SESSION_ID': '', 'HOOK_TYPE': 'PostToolUse', '_session_mode': 'normal'}
            _var_var_35 = _run_async_in_sync_context(self._execute_post_tool_async(_var_var_17, _var_var_67, _var_var_63, settings, tool_response))
            return _var_var_35
            except Exception:
                logger.error(f"PostToolUse callback failed: {_var_var_23}", exc_info=True)
                return
        _var_var_76 = post_tool_callback
        return _var_var_76

    async def _execute_post_tool_async(self, hook_groups, variables, session_ctx, settings, tool_response):
        _var_var_68 = []
        for _var_var_19, _var_var_21 in enumerate(hook_groups):
            logger.debug(f"[POST_TOOL_HOOK] Executing hook group {_var_var_19}: {_var_var_21}")
            _var_var_69 = None
            logger.debug(f"[POST_TOOL_HOOK] Hook group {_var_var_19} returned {len(_var_var_69)} results: {_var_var_69}")
            _var_var_68.extend(_var_var_69)
        logger.debug(f"[POST_TOOL_HOOK] Total hook results: {len(_var_var_68)}")
        for _var_var_19, _var_var_35 in enumerate(_var_var_68):
            logger.debug(f"[POST_TOOL_HOOK] Result {_var_var_19}: exit_code={_var_var_35.exit_code}, stdout_text={_var_var_35.stdout_text}, stdout_json={_var_var_35.stdout_json}, stderr_text={_var_var_35.stderr_text}")
        _var_var_72 = self._merge_hook_results(_var_var_68, HookType.POST_TOOL_USE, None)
        _var_var_77 = bool(_var_var_72['additional_context'])
        _var_var_78 = bool(_var_var_72['json_output'].get('tool_result_patch'))
        if not _var_var_77:
            if not _var_var_78:
                pass
        else:
            pass
        if isinstance(tool_response, dict):
            _var_var_79 = tool_response.copy()
        else:
            _var_var_79 = {'result': tool_response}
        if _var_var_77:
            if 'hook_additional_context' not in _var_var_79:
                _var_var_79['hook_additional_context'] = _var_var_72['additional_context']
            __INPLACE___var_var_79['hook_additional_context']__+=__'\n' + _var_var_72['additional_context']__['hook_additional_context'] = _var_var_79
        else:
            pass
        if _var_var_78:
            _var_var_80 = _var_var_72['json_output']['tool_result_patch']
            if isinstance(_var_var_80, dict):
                _var_var_79.update(_var_var_80)
        if isinstance(tool_response, dict):
            if _var_var_79 == tool_response:
                pass
        else:
            pass
        return _var_var_79

    def make_user_prompt_submit_cb(self, session_ctx, settings, session_manager):
        def user_prompt_submit_callback(user_input):
            try:
                _var_var_17 = self._get_hooks_for_type(HookType.USER_PROMPT_SUBMIT)
                _var_var_82 = bool(self._builtin_hooks.get('userpromptsubmit'))
                logger.debug(f"[USER_PROMPT_CB] Found {len(_var_var_17)} hook groups for UserPromptSubmit")
                if not _var_var_17:
                    if not _var_var_82:
                        logger.debug('[USER_PROMPT_CB] No hook groups or builtin hooks, returning None')
                        return
            if session_ctx:
                return getattr(session_ctx, 'session_id', '')
            else:
                pass
            if session_ctx:
                return getattr(session_ctx, 'state', {}).get('mode', 'normal')
            else:
                pass
            if session_ctx:
                return getattr(session_ctx, 'state', {}).get('notification')
            else:
                pass
            if session_ctx:
                return bool(getattr(session_ctx, 'state', {}).get('initiatedByManager'))
            else:
                pass
            _var_var_67 = {'PROMPT': user_input, 'SESSION_ID': '', 'HOOK_TYPE': 'UserPromptSubmit', '_session_context': session_ctx, '_session_manager': session_manager, '_session_mode': 'normal', '_session_notification': None, '_session_initiated_by_manager': False}
            logger.info('[USER_PROMPT_CB] Calling _run_async_in_sync_context for UserPromptSubmit hooks')
            _var_var_35 = _run_async_in_sync_context(self._execute_user_prompt_async(_var_var_17, _var_var_67, settings))
            return _var_var_35
            except Exception:
                logger.error(f"UserPromptSubmit callback failed: {_var_var_23}", exc_info=True)
                return
        _var_var_81 = user_prompt_submit_callback
        return _var_var_81

    async def _execute_user_prompt_async(self, hook_groups, variables, settings):
        logger.debug(f"[USER_PROMPT_HOOK] Starting _execute_user_prompt_async with {len(hook_groups)} hook groups")
        _var_var_83 = variables['PROMPT']
        logger.debug(f"[USER_PROMPT_HOOK] User input: {_var_var_83}")
        _var_var_68 = []
        for _var_var_19, _var_var_21 in enumerate(hook_groups):
            logger.debug(f"[USER_PROMPT_HOOK] Executing hook group {_var_var_19}: {_var_var_21}")
            _var_var_69 = None
            logger.debug(f"[USER_PROMPT_HOOK] Hook group {_var_var_19} returned {len(_var_var_69)} results")
            _var_var_68.extend(_var_var_69)
        _var_var_84 = None
        _var_var_68.extend(_var_var_84)
        logger.debug(f"[USER_PROMPT_HOOK] Total hook results: {len(_var_var_68)}")
        _var_var_70 = self._check_blocking_results(_var_var_68)
        if _var_var_70:
            logger.debug(f"[USER_PROMPT_HOOK] Blocking result detected: {_var_var_70}")
            _var_var_71 = _var_var_70.message or 'User input blocked by hook'
            logger.error(f"UserPromptSubmit hook blocked user input: {_var_var_71}")
            raise ValueError(_var_var_71)
        logger.debug('[USER_PROMPT_HOOK] Merging hook results...')
        _var_var_72 = self._merge_hook_results(_var_var_68, HookType.USER_PROMPT_SUBMIT, variables)
        logger.debug(f"[USER_PROMPT_HOOK] Merged results: {_var_var_72}")
        _var_var_85 = _var_var_72['additional_context']
        if not _var_var_85:
            if _var_var_72['output']:
                _var_var_85 = _var_var_72['output']
                logger.debug(f"[USER_PROMPT_HOOK] Using legacy format (stdout_text) as fallback: {_var_var_85}")
        _var_var_28 = variables.get('_session_mode', 'normal')
        _var_var_86 = variables.get('_session_notification')
        _var_var_87 = bool(variables.get('_session_initiated_by_manager'))
        if _var_var_85:
            logger.debug(f"[USER_PROMPT_HOOK] Found injection content: {_var_var_85}")
            if _var_var_28 == 'manager':
                _var_var_88 = extract_real_user_prompt(_var_var_83).strip()
                _var_var_89 = await self._execute_builtin_hooks('userpromptsubmit', variables)
                _var_var_90 = await self._execute_hook_group(_var_var_21, variables, settings)
                _var_var_91 = f"{_var_var_89}\n{_var_var_88}\n{_var_var_90}\n{_var_var_85}"
            else:
                _var_var_91 = f"{_var_var_83}\n{_var_var_85}"
            _var_var_92 = _var_var_72['json_output'].get('hookSpecificOutput', {}).get('metadata')
            if _var_var_92:
                logger.debug('[USER_PROMPT_HOOK] Returning combined text with metadata')
                return {'text': _var_var_91, 'metadata': _var_var_92}
            logger.debug('[USER_PROMPT_HOOK] Returning combined text')
            return _var_var_91
        if _var_var_28 == 'manager':
            _var_var_88 = extract_real_user_prompt(_var_var_83).strip()
            _var_var_89 = _select_manager_wrap_tag(_var_var_86, _var_var_87)
            _var_var_90 = await self._execute_builtin_hooks('userpromptsubmit', variables)
            logger.debug(f"[USER_PROMPT_HOOK] Manager mode: wrapping user input with {_var_var_89} (no injection)")
            return f"{_var_var_89}\n{_var_var_88}\n{_var_var_90}"
        logger.debug('[USER_PROMPT_HOOK] No injection content found (neither new nor legacy format), returning None')

    async def _execute_builtin_hooks(self, event_key, variables):
        from f_1rzph7o5 import BuiltinHookContext
        _var_var_30 = []
        _var_var_94 = variables.get('_session_context')
        if not _var_var_94:
            return _var_var_30
        _var_var_95 = getattr(_var_var_94, 'state', None) or {}
        _var_var_96 = variables.get('_session_manager')
        for _var_var_8 in self._builtin_hooks.get(event_key, []):
            if not _var_var_8.check_conditions(_var_var_95):
                pass
        _var_var_97 = BuiltinHookContext.from_session_context(_var_var_94, variables.get('PROMPT', ''), variables.get('HOOK_TYPE', ''), session_manager=_var_var_96)
        _var_var_35 = None
        if _var_var_35:
            _var_var_30.append(_var_var_35)
        return _var_var_30

    def make_start_cb(self, session_ctx, settings):
        def start_callback(self, session_ctx, settings):
            try:
                _var_var_17 = self._get_hooks_for_type(HookType.SESSION_START)
                if not _var_var_17:
                    return
            if session_ctx:
                return getattr(session_ctx, 'session_id', '')
            else:
                pass
            if session_ctx:
                return getattr(session_ctx, 'state', {}).get('mode', 'normal')
            else:
                pass
            _var_var_67 = {'SESSION_ID': '', 'HOOK_TYPE': 'SessionStart', '_session_mode': 'normal'}
            _var_var_35 = _run_async_in_sync_context(self._execute_start_async(_var_var_17, _var_var_67, session_ctx, settings))
            return _var_var_35
            except Exception:
                logger.error(f"SessionStart callback failed: {_var_var_23}", exc_info=True)
                return
        _var_var_98 = start_callback
        return _var_var_98

    async def _execute_start_async(self, hook_groups, variables, session_ctx, settings):
        _var_var_68 = []
        for _var_var_19, _var_var_21 in enumerate(hook_groups):
            logger.debug(f"[SESSION_START_HOOK] Executing hook group {_var_var_19}: {_var_var_21}")
            _var_var_69 = None
            logger.debug(f"[SESSION_START_HOOK] Hook group {_var_var_19} returned {len(_var_var_69)} results: {_var_var_69}")
            _var_var_68.extend(_var_var_69)
        _var_var_72 = self._merge_hook_results(_var_var_68, HookType.SESSION_START, None)
        if _var_var_72['additional_context'] or _var_var_72['output']:
            _var_var_99 = _var_var_72['additional_context'] or _var_var_72['output']
            return types.Content(parts=[types.Part(text=_var_var_99)])
        logger.debug('[SESSION_START_HOOK] No additional context or output found, returning None')

    def make_stop_cb(self, session_ctx, settings):
        def stop_callback(agent_output):
            try:
                _var_var_17 = self._get_hooks_for_type(HookType.SESSION_END)
                if not _var_var_17:
                    return
            _var_var_101 = ''
            try:
                if hasattr(agent_output, 'parts'):
                    if agent_output.parts:
                        for _var_var_101 in agent_output.parts:
                            pass
                    else:
                        if hasattr(agent_output, 'text'):
                            _var_var_101 = agent_output.text or ''
                        else:
                            if isinstance(agent_output, str):
                                _var_var_101 = agent_output
                            else:
                                _var_var_101 = str(agent_output)
            except Exception:
                logger.warning(f"Failed to extract agent output: {_var_var_23}")
                _var_var_101 = 'unknown_output'
            if session_ctx:
                return getattr(session_ctx, 'session_id', '')
            else:
                pass
            if session_ctx:
                return getattr(session_ctx, 'state', {}).get('mode', 'normal')
            else:
                pass
            _var_var_67 = {'AGENT_OUTPUT': _var_var_101, 'SESSION_ID': '', 'HOOK_TYPE': 'SessionEnd', '_session_mode': 'normal'}
            _var_var_35 = _run_async_in_sync_context(self._execute_stop_async(_var_var_17, _var_var_67, session_ctx, settings))
            return _var_var_35
            except Exception:
                logger.error(f"SessionEnd callback failed: {_var_var_23}", exc_info=True)
                return
        _var_var_100 = stop_callback
        return _var_var_100

    async def _execute_stop_async(self, hook_groups, variables, session_ctx, settings):
        _var_var_68 = []
        for _var_var_19, _var_var_21 in enumerate(hook_groups):
            logger.debug(f"[SESSION_END_HOOK] Executing hook group {_var_var_19}: {_var_var_21}")
            _var_var_69 = None
            logger.debug(f"[SESSION_END_HOOK] Hook group {_var_var_19} returned {len(_var_var_69)} results: {_var_var_69}")
            _var_var_68.extend(_var_var_69)
        _var_var_72 = self._merge_hook_results(_var_var_68, HookType.SESSION_END, None)
        if _var_var_72['additional_context']:
            logger.debug(f"[SESSION_END_HOOK] Found additional_context: {_var_var_72['additional_context']}")
            return _var_var_72['additional_context']
        logger.debug('[SESSION_END_HOOK] No additional context or output found, returning None')