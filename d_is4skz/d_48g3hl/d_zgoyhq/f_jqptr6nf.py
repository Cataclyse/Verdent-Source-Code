import hashlib
import logging
import os
from typing import Dict, List, Optional
from f_1rzph7o5 import BuiltinHook, BuiltinHookContext, HookResult
logger = logging.getLogger(__name__)

def _get_task_skills_dir():
    from d_is4skz.f_fr36k254 import resolve_workspace_dir
    return os.path.join(resolve_workspace_dir(), 'task-skills')


class TaskSkillProgressHook:
    __annotations__['_last_skill_state_hash'] = Optional[str]
    _last_skill_state_hash = None

    def name(self):
        pass

    def hook_event(self):
        pass

    def conditions(self):
        return {'mode': 'manager'}

    async def execute(self, context):
        logger.info('[SKILL_PROGRESS_HOOK] execute() called')
        _var_var_1 = []
        _var_var_2 = self._check_skill_state_signature()
        if _var_var_2:
            _var_var_1.append('[Task Skill State Changed] Skill state has changed since last prompt. Review active skills for progress updates.')
        _var_var_3 = context.session_state.get('_last_prediction') or {}
        _var_var_4 = _var_var_3.get('task_skill_action', 'none')
        _var_var_5 = _var_var_3.get('task_skill_reason', '')
        logger.info('[SKILL_PROGRESS_HOOK] predictor skill_action=%s, reason=%s', _var_var_4, _var_var_5)
        if _var_var_4 in ('advance', 'verify'):
            if _var_var_4 == 'advance':
                return 'advance'
            _var_var_6 = 'verify'
            _var_var_7 = f"[Task Skill — {_var_var_6}]"
            if _var_var_5:
                _var_var_7 += f" {_var_var_5}"
            if _var_var_4 == 'advance':
                _var_var_7 += '\n→ Run `task_skill read <name>` then `task_skill update <name>` to advance.'
            else:
                _var_var_7 += '\n→ Dispatch an independent Evaluator task with VERIFY criteria from SKILL.md.'
            _var_var_1.append(_var_var_7)
        if not _var_var_1:
            return HookResult(exit_code=0)
        _var_var_8 = '\n'.join(_var_var_1)
        logger.info('[SKILL_PROGRESS_HOOK] injecting: %s', _var_var_8)
        return HookResult(exit_code=0, stdout_json={'hookSpecificOutput': {'additionalContext': f"\n{_var_var_8}"}})

    def _check_skill_state_signature(self):
        _var_var_9 = _get_task_skills_dir()
        if not os.path.isdir(_var_var_9):
            return False
        try:
            import yaml as _var_var_10
        except ImportError:
            pass
        _var_var_11 = []
        for _var_var_12 in sorted(os.listdir(_var_var_9)):
            _var_var_13 = os.path.join(_var_var_9, _var_var_12, 'state.yaml')
            if not os.path.isfile(_var_var_13):
                pass
        try:
            with open(_var_var_13, 'r', encoding='utf-8') as _var_var_14:
                _var_var_15 = _var_var_10.safe_load(_var_var_14)
                return False
            if not _var_var_15 or _var_var_15.get('status') == 'completed':
                pass
            _var_var_16 = _var_var_15.get('status', '?')
            _var_var_17 = _var_var_15.get('current_phase', '?')
            _var_var_18 = _var_var_15.get('current_step', '?')
            _var_var_19 = []
            for _var_var_20 in _var_var_15.get('phases', {}).values():
                if not isinstance(_var_var_20, dict):
                    pass
            for _var_var_21, _var_var_22 in _var_var_20.get('steps', {}).items():
                if isinstance(_var_var_22, dict):
                    _var_var_19.append(f"{_var_var_21}={_var_var_22.get('status', '?')}")
        _var_var_11.append(f"{_var_var_12}:{_var_var_16}:{_var_var_17}:{_var_var_18}:{','.join(sorted(_var_var_19))}")
        except Exception:
            pass
        if not _var_var_11:
            TaskSkillProgressHook._last_skill_state_hash = None
            return False
        _var_var_23 = hashlib.md5('|'.join(_var_var_11).encode()).hexdigest()
        _var_var_24 = self._last_skill_state_hash is not None and _var_var_23 != self._last_skill_state_hash
        TaskSkillProgressHook._last_skill_state_hash = _var_var_23
        return _var_var_24
    name = ('return', str)()
    hook_event = ('return', str)()
    conditions = ('return', Optional[Dict])()