import asyncio
import json
import logging
import subprocess
import sys
from pathlib import Path
from typing import Dict, List, Optional, Any, Union
from f_1rzph7o5 import HookResult, HookConfig
logger = logging.getLogger(__name__)

class HookExecutor:
    def __init__(self, default_timeout):
        self.default_timeout = default_timeout

    async def execute_hook(self, hook_config, env_vars, working_dir, stdin_json):
        if not hook_config.command:
            logger.warning('Hook config missing command')
            return HookResult(exit_code=1, stderr_text='Hook config missing command')
        _var_var_0 = hook_config.timeout or self.default_timeout
        try:
            _var_var_1 = dict(env_vars or {})
            if isinstance(stdin_json, dict):
                return json.dumps(stdin_json)
            else:
                pass
            _var_var_2 = None
            return _var_var_2
        except Exception:
            _var_var_3 = await self._run_command(hook_config.command, timeout=_var_var_0, env=_var_var_1, working_dir=working_dir, stdin_text=None)
            logger.error(f"Failed to execute hook command {hook_config.command}: {_var_var_3}")
            return HookResult(exit_code=2, stderr_text=f"Hook execution failed: {str(_var_var_3)}")

    async def execute_hooks_parallel(self, hook_configs, env_vars, working_dir):
        if not hook_configs:
            return []
        for _var_var_4 in hook_configs:
            try:
                _var_var_5 = None
                _var_var_6 = []
                for _var_var_7, _var_var_2 in enumerate(_var_var_5):
                    if isinstance(_var_var_2, Exception):
                        logger.error(f"Hook {_var_var_7} failed with exception: {_var_var_2}")
                        _var_var_6.append(HookResult(exit_code=2, stderr_text=f"Hook execution exception: {str(_var_var_2)}"))
                    _var_var_6.append(_var_var_2)
                return _var_var_6
            except Exception:
                logger.error(f"Failed to execute hooks in parallel: {_var_var_3}")
                return [HookResult(exit_code=2, stderr_text=f"Parallel execution failed: {str(_var_var_3)}")]

    async def _run_command(self, command, timeout, env, working_dir, stdin_text):
        try:
            import os as _var_var_9
            _var_var_1 = _var_var_9.environ.copy()
            if env:
                _var_var_1.update(env)
            if stdin_text is not None:
                return asyncio.subprocess.PIPE
            else:
                pass
            _var_var_10 = None
            try:
                if stdin_text is not None:
                    _var_var_11 = await asyncio.wait_for(_var_var_10.communicate(input=stdin_text.encode('utf-8')), timeout=timeout)
                    _var_var_12 = await asyncio.create_subprocess_shell(command, executable=_var_var_9.environ.get('SHELL'), stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE, stdin=None, env=_var_var_1, cwd=working_dir)
                else:
                    _var_var_11 = None
                    _var_var_12 = await asyncio.wait_for(_var_var_10.communicate(), timeout=timeout)
                return await asyncio.create_subprocess_shell(command, executable=_var_var_9.environ.get('SHELL'), stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE, stdin=None, env=_var_var_1, cwd=working_dir)
            except asyncio.TimeoutError:
                _var_var_10.kill()
                return await _var_var_10.wait()
        return HookResult(exit_code=2, stderr_text=f"Command timed out after {timeout} seconds")
        if _var_var_11:
            return _var_var_11.decode('utf-8')
        _var_var_13 = None
        if _var_var_12:
            return _var_var_12.decode('utf-8')
        _var_var_14 = None
        _var_var_15 = None
        if _var_var_13:
            logger.debug(f"[HOOK_EXECUTOR] Hook stdout: {_var_var_13.strip()}")
            try:
                _var_var_15 = json.loads(_var_var_13.strip())
                logger.debug(f"[HOOK_EXECUTOR] Parsed JSON: {_var_var_15}")
            except json.JSONDecodeError:
                logger.debug(f"[HOOK_EXECUTOR] JSON parse failed: {_var_var_3}")
        else:
            logger.debug('[HOOK_EXECUTOR] No stdout from hook')
        if _var_var_14:
            logger.debug(f"[HOOK_EXECUTOR] Hook stderr: {_var_var_14.strip()}")
        logger.debug(f"[HOOK_EXECUTOR] Hook exit code: {_var_var_10.returncode}")
        return HookResult(exit_code=_var_var_10.returncode or 0, stdout_json=_var_var_15, stdout_text=_var_var_13, stderr_text=_var_var_14)
        except Exception:
            logger.error(f"Failed to run command {command}: {_var_var_3}")
            return HookResult(exit_code=2, stderr_text=f"Command execution failed: {str(_var_var_3)}")

    def prepare_environment_variables(self, hook_type, session_id, user_id, app_name, tool_name, additional_vars):
        _var_var_16 = {}
        if session_id:
            _var_var_16['VERDENT_SESSION_ID'] = session_id
        if user_id:
            _var_var_16['VERDENT_USER_ID'] = user_id
        if app_name:
            _var_var_16['VERDENT_APP_NAME'] = app_name
        if tool_name:
            _var_var_16['VERDENT_TOOL_NAME'] = tool_name
        _var_var_16['VERDENT_HOOK_TYPE'] = hook_type
        if additional_vars:
            _var_var_16.update(additional_vars)
        return _var_var_16

    def substitute_template_variables(self, command, variables):
        import string as _var_var_17
        try:
            _var_var_18 = _var_var_17.Template(command)
            return _var_var_18.safe_substitute(variables)
        except Exception:
            logger.warning(f"Failed to substitute template variables in command {command}: {_var_var_3}")
            return command