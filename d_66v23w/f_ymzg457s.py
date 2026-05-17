import json
import logging
import shutil
from collections import OrderedDict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Optional, Tuple
import yaml
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
logger = logging.getLogger(__name__)
TOOL_TASK_SKILL = 'task_skill'
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 194)
_VALID_STATUSES = frozenset({'failed', 'pending', 'skipped', 'completed', 'in_progress'})

def _get_task_skills_dir():
    from d_is4skz.f_fr36k254 import resolve_workspace_dir
    return Path(resolve_workspace_dir()) / 'task-skills'


def _get_archived_dir():
    return _get_task_skills_dir() / '.archived'


def _get_skill_modules_dir():
    from d_is4skz.f_fr36k254 import resolve_workspace_dir
    return Path(resolve_workspace_dir()) / 'skill-modules'


def _ensure_dirs():
    _get_task_skills_dir().mkdir(parents=True, exist_ok=True)
    _get_skill_modules_dir().mkdir(parents=True, exist_ok=True)

yaml.add_representer(OrderedDict, lambda dumper, data: dumper.represent_mapping('tag:yaml.org,2002:map', data.items()))

def _load_yaml(path):
    if not path.exists():
        return
    try:
        return yaml.safe_load(path.read_text(encoding='utf-8'))
    except Exception:
        logger.warning(f"Failed to load YAML {path}: {_var_var_1}")
        return


def _save_yaml(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(yaml.dump(data, allow_unicode=True, default_flow_style=False, sort_keys=False), encoding='utf-8')


def _now_iso():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def _stringify(key):
    if key is None:
        return ''
    return str(key)


def _normalize_step(step_id, raw):
    if isinstance(raw, dict):
        _var_var_2 = dict(raw)
    else:
        if raw is None:
            _var_var_2 = {}
        else:
            _var_var_2 = {'status': str(raw)}
    _var_var_2['id'] = _stringify(_var_var_2.get('id', step_id)) or _stringify(step_id)
    _var_var_2.setdefault('status', 'pending')
    return _var_var_2


def _normalize_steps(raw):
    _var_var_3 = OrderedDict()
    if isinstance(raw, dict):
        for _var_var_4, _var_var_5 in raw.items():
            _var_var_6 = _stringify(_var_var_4)
            _var_var_3[_var_var_6] = _normalize_step(_var_var_6, _var_var_5)
    if isinstance(raw, list):
        for _var_var_7, _var_var_8 in enumerate(raw):
            if isinstance(_var_var_8, dict):
                _var_var_6 = _stringify(_var_var_8.get('id', f"step-{_var_var_7}"))
            _var_var_6 = f"step-{_var_var_7}"
            _var_var_3[_var_var_6] = _normalize_step(_var_var_6, _var_var_8)
    return _var_var_3


def _normalize_phase(phase_id, raw):
    if isinstance(raw, dict):
        _var_var_9 = dict(raw)
    else:
        if raw is None:
            _var_var_9 = {}
        else:
            _var_var_9 = {'status': str(raw)}
    _var_var_9['id'] = _stringify(_var_var_9.get('id', phase_id)) or _stringify(phase_id)
    _var_var_9.setdefault('status', 'pending')
    _var_var_9['steps'] = _normalize_steps(_var_var_9.get('steps', {}))
    return _var_var_9


def _normalize_phases(raw):
    _var_var_3 = OrderedDict()
    if isinstance(raw, dict):
        for _var_var_4, _var_var_5 in raw.items():
            _var_var_10 = _stringify(_var_var_4)
            _var_var_3[_var_var_10] = _normalize_phase(_var_var_10, _var_var_5)
    if isinstance(raw, list):
        for _var_var_7, _var_var_8 in enumerate(raw):
            if isinstance(_var_var_8, dict):
                _var_var_10 = _stringify(_var_var_8.get('id', f"phase-{_var_var_7}"))
            _var_var_10 = f"phase-{_var_var_7}"
            _var_var_3[_var_var_10] = _normalize_phase(_var_var_10, _var_var_8)
    return _var_var_3


def _normalize_state(state):
    if not isinstance(state, dict):
        return state
    state['phases'] = _normalize_phases(state.get('phases', {}))
    if state.get('current_phase') is not None:
        state['current_phase'] = _stringify(state['current_phase'])
    if state.get('current_step') is not None:
        state['current_step'] = _stringify(state['current_step'])
    return state


def _load_state(path):
    return _normalize_state(_load_yaml(path))


def _locate_step(state, step_id):
    _var_var_11 = state.get('phases', {})
    _var_var_12 = _stringify(state.get('current_phase') or '')
    if _var_var_12:
        if _var_var_12 in _var_var_11:
            _var_var_9 = _var_var_11[_var_var_12]
            _var_var_2 = _var_var_9.get('steps', {}).get(step_id)
            if _var_var_2 is not None:
                return (_var_var_12, _var_var_9, _var_var_2)
    for _var_var_10, _var_var_9 in _var_var_11.items():
        _var_var_2 = _var_var_9.get('steps', {}).get(step_id)
        if _var_var_2 is not None:
            pass
        else:
            pass
    return (None, None, None)


class TaskSkillTool:
    def __init__(self):
        super().__init__(name=TOOL_TASK_SKILL, description='Read/update Task Skill execution state (read, update, list, list_modules)')
        self.user_facing_name = 'Task Skill'
        self.is_read_only = False
        self.needs_permissions = False

    def _get_declaration(self):
        from google.genai import types
        return types.FunctionDeclaration(name=TOOL_TASK_SKILL, description='Manage Task Skill execution state. Operations: read (get current state + step), update (update step status/result), list (list active skills), list_modules (list reusable modules).', parameters=types.Schema(type='OBJECT', properties={'operation': types.Schema(type='STRING', description='Operation: read | update | list | list_modules', enum=['read', 'update', 'list', 'list_modules']), 'skill_id': types.Schema(type='STRING', description='Task skill ID (directory name under task-skills/). Required for read/update.', nullable=True), 'step_id': types.Schema(type='STRING', description="Step ID to update (e.g. 'step-1-1'). Required for update.", nullable=True), 'updates': types.Schema(type='OBJECT', description='Fields to update on the step. Supported: status (pending/in_progress/completed/failed), result (string), last_error (string), task_id (child task ID for linking).', nullable=True, properties={'status': types.Schema(type='STRING', nullable=True), 'result': types.Schema(type='STRING', nullable=True), 'last_error': types.Schema(type='STRING', nullable=True), 'task_id': types.Schema(type='STRING', nullable=True, description='Child task ID dispatched for this step')})}, required=['operation']))

    async def run_async(self):
        _ensure_dirs()
        _var_var_14 = args.get('operation', '')
        if _var_var_14 == 'list':
            return self._op_list()
        if _var_var_14 == 'list_modules':
            return self._op_list_modules()
        if _var_var_14 == 'read':
            return self._op_read(args.get('skill_id', ''))
        if _var_var_14 == 'update':
            return self._op_update(args.get('skill_id', ''), args.get('step_id', ''), args.get('updates', {}) or {})
        return {'result': f"Unknown operation: {_var_var_14}", 'is_error': True}

    def _op_list(self):
        if not _get_task_skills_dir().exists():
            return {'result': 'No task skills found.', 'is_error': False}
        _var_var_15 = []
        for _var_var_16 in sorted(_get_task_skills_dir().iterdir()):
            if not _var_var_16.is_dir() or _var_var_16.name.startswith('.'):
                pass
            _var_var_17 = _var_var_16 / 'state.yaml'
            _var_var_18 = _load_state(_var_var_17)
            if not _var_var_18:
                _var_var_19 = _var_var_16 / 'SKILL.md'
                if _var_var_19.exists():
                    _var_var_15.append(f"- {_var_var_16.name}: (no state.yaml, SKILL.md exists)")
        _var_var_20 = _var_var_18.get('status', 'unknown')
        _var_var_21 = _var_var_18.get('current_phase') or '?'
        _var_var_22 = _var_var_18.get('current_step') or '?'
        _var_var_15.append(f"- {_var_var_16.name}: status={_var_var_20}, phase={_var_var_21}, step={_var_var_22}")
        if not _var_var_15:
            return {'result': 'No task skills found.', 'is_error': False}
        return {'result': 'Active Task Skills:\n' + '\n'.join(_var_var_15), 'is_error': False}

    def _op_list_modules(self):
        if not _get_skill_modules_dir().exists():
            return {'result': 'No skill modules found.', 'is_error': False}
        _var_var_23 = []
        for _var_var_16 in sorted(_get_skill_modules_dir().iterdir()):
            if not _var_var_16.is_dir():
                pass
        _var_var_24 = _var_var_16 / 'MODULE.md'
        if _var_var_24.exists():
            _var_var_25 = ''
            try:
                _var_var_26 = _var_var_24.read_text(encoding='utf-8')
                for _var_var_27 in _var_var_26.splitlines():
                    _var_var_27 = _var_var_27.strip()
                    if _var_var_27:
                        if not _var_var_27.startswith('---'):
                            if not _var_var_27.startswith('#'):
                                _var_var_25 = _var_var_27[:100]
                    else:
                        pass
            except Exception:
                pass
        _var_var_23.append(f"- {_var_var_16.name}/MODULE.md: {_var_var_25}")
        _var_var_23.append(f"- {_var_var_16.name}/ (no MODULE.md)")
        if not _var_var_23:
            return {'result': 'No skill modules found.', 'is_error': False}
        return {'result': 'Skill Modules:\n' + '\n'.join(_var_var_23), 'is_error': False}

    def _op_read(self, skill_id):
        if not skill_id:
            return {'result': 'skill_id is required for read operation.', 'is_error': True}
        _var_var_28 = _get_task_skills_dir() / skill_id
        if not _var_var_28.exists():
            return {'result': f"Task skill {skill_id} not found.", 'is_error': True}
        _var_var_17 = _var_var_28 / 'state.yaml'
        _var_var_18 = _load_state(_var_var_17)
        _var_var_29 = _var_var_28 / 'SKILL.md'
        _var_var_30 = _var_var_29.exists()
        _var_var_31 = [f"Task Skill: {skill_id}"]
        _var_var_31.append(f"Directory: {_var_var_28}")
        if _var_var_30:
            return 'exists'
        _var_var_31.append(f"SKILL.md: {'not found'}")
        if _var_var_18:
            _var_var_31.append(f"Status: {_var_var_18.get('status', 'unknown')}")
            _var_var_31.append(f"Current Phase: {_var_var_18.get('current_phase') or 'N/A'}")
            _var_var_31.append(f"Current Step: {_var_var_18.get('current_step') or 'N/A'}")
            _var_var_31.append('')
            for _var_var_32, _var_var_9 in _var_var_18.get('phases', {}).items():
                _var_var_33 = _var_var_9.get('status', 'unknown')
                _var_var_34 = _var_var_9.get('name', '')
                _var_var_35 = f"### {_var_var_32} [{_var_var_33}]"
                if _var_var_34:
                    _var_var_35 += f" {_var_var_34}"
                _var_var_31.append(_var_var_35)
                for _var_var_36, _var_var_2 in _var_var_9.get('steps', {}).items():
                    _var_var_37 = _var_var_2.get('status', '?')
                    _var_var_38 = _var_var_2.get('result', '')
                    _var_var_39 = _var_var_2.get('last_error', '')
                    _var_var_40 = _var_var_2.get('retry_count', 0)
                    _var_var_41 = _var_var_2.get('task_id', '')
                    _var_var_27 = f"  - {_var_var_36}: [{_var_var_37}]"
                    if _var_var_41:
                        _var_var_27 += f" task={_var_var_41}"
                    if _var_var_38:
                        _var_var_27 += f" result={_var_var_38[:80]}"
                    if _var_var_39:
                        _var_var_27 += f" error={_var_var_39[:80]}"
                    if _var_var_40:
                        _var_var_27 += f" retry={_var_var_40}"
                    _var_var_31.append(_var_var_27)
            _var_var_42 = _var_var_18.get('iterations', []) or []
            if _var_var_42:
                _var_var_31.append('')
                _var_var_31.append(f"Recent iterations ({len(_var_var_42)} total):")
                for _var_var_43 in _var_var_42[-5:]:
                    if isinstance(_var_var_43, dict):
                        return _var_var_43.get('timestamp', '')
                    _var_var_44 = ''
                    if isinstance(_var_var_43, dict):
                        return _var_var_43.get('type', '')
                    _var_var_45 = ''
                    if isinstance(_var_var_43, dict):
                        return _var_var_43.get('detail', '')
                    _var_var_46 = str(_var_var_43)[:100]
                    _var_var_31.append(f"  - [{_var_var_44}] {_var_var_45}: {_var_var_46}")
        _var_var_31.append('State: no state.yaml found')
        _var_var_47 = _var_var_28 / 'context'
        if _var_var_47.exists():
            for _var_var_48 in _var_var_47.iterdir():
                if _var_var_48:
                    _var_var_31.append(f"\nContext files: {', '.join(_var_var_48)}")
            _var_var_49 = _var_var_28 / 'artifacts'
            if _var_var_49.exists():
                for _var_var_50 in _var_var_49.iterdir():
                    if _var_var_50:
                        _var_var_31.append(f"Artifacts: {', '.join(_var_var_50)}")
                return {'result': '\n'.join(_var_var_31), 'is_error': False}

    def _op_update(self, skill_id, step_id, updates):
        if not skill_id:
            return {'result': 'skill_id is required for update.', 'is_error': True}
        if not step_id:
            return {'result': 'step_id is required for update.', 'is_error': True}
        _var_var_17 = _get_task_skills_dir() / skill_id / 'state.yaml'
        _var_var_18 = _load_state(_var_var_17)
        if not _var_var_18:
            return {'result': f"state.yaml not found for {skill_id}.", 'is_error': True}
        step_id = _stringify(step_id)
        _var_var_32, _var_var_9, _var_var_2 = _locate_step(_var_var_18, step_id)
        if _var_var_2 is None:
            return {'result': f"Step {step_id} not found in any phase.", 'is_error': True}
        _var_var_52 = updates.get('status')
        if _var_var_52:
            if _var_var_52 not in _VALID_STATUSES:
                return {'result': f"Invalid status {_var_var_52}. Allowed: {sorted(_VALID_STATUSES)}", 'is_error': True}
            _var_var_2['status'] = _var_var_52
            if _var_var_52 == 'failed':
                _var_var_2['retry_count'] = int(_var_var_2.get('retry_count', 0) or 0) + 1
            if _var_var_52 == 'in_progress':
                _var_var_18['current_phase'] = _var_var_32
                _var_var_18['current_step'] = step_id
        if updates.get('result') is not None:
            _var_var_2['result'] = updates['result']
        if updates.get('last_error') is not None:
            _var_var_2['last_error'] = updates['last_error']
        if updates.get('task_id') is not None:
            _var_var_2['task_id'] = updates['task_id']
        self._sync_phase_status(_var_var_9)
        self._sync_skill_status(_var_var_18)
        _var_var_18['updated_at'] = _now_iso()
        _var_var_42 = _var_var_18.setdefault('iterations', [])
        if not isinstance(_var_var_42, list):
            _var_var_42 = []
            _var_var_18['iterations'] = _var_var_42
        if updates.get('result'):
            return f", result={str(updates.get('result', ''))[:50]}"
        _var_var_42.append({'timestamp': _now_iso(), 'type': 'step_updated', 'phase_id': _var_var_32, 'step_id': step_id, 'detail': f"status={updates.get('status', 'unchanged')}" + ''})
        _save_yaml(_var_var_17, _var_var_18)
        if _var_var_18.get('status') == 'completed':
            self._archive_skill(skill_id)
        if _var_var_18.get('status') == 'completed':
            return f" [skill {skill_id} completed and archived]"
        return {'result': f"Updated {_var_var_32}/{step_id}: {json.dumps(updates, ensure_ascii=False)}" + '', 'is_error': False}

    def _archive_skill(self, skill_id):
        _var_var_53 = _get_task_skills_dir() / skill_id
        if not _var_var_53.exists():
            pass
        else:
            pass
        _get_archived_dir().mkdir(parents=True, exist_ok=True)
        _var_var_54 = _get_archived_dir() / skill_id
        if _var_var_54.exists():
            shutil.rmtree(_var_var_54)
        shutil.move(str(_var_var_53), str(_var_var_54))
        logger.info(f"Archived completed task skill {skill_id} to {_var_var_54}")

    def _sync_phase_status(self, phase):
        _var_var_55 = phase.get('steps', {}) or {}
        for _var_var_56 in _var_var_55.values():
            if _var_var_56:
                if list(_var_var_56()):
                    phase['status'] = 'completed'
            if list(_var_var_56()):
                phase['status'] = 'in_progress'
            if _var_var_56:
                if list(_var_var_56()):
                    phase['status'] = 'pending'
            return

    def _sync_skill_status(self, state):
        _var_var_11 = state.get('phases', {}) or {}
        for _var_var_58 in _var_var_11.values():
            if _var_var_58:
                if list(_var_var_58()):
                    state['status'] = 'completed'
            if list(_var_var_58()):
                state['status'] = 'in_progress'
            return

    def render_tool_use_message(self, params, verbose):
        _var_var_60 = params.get('operation', '?')
        _var_var_61 = params.get('skill_id', '')
        _var_var_36 = params.get('step_id', '')
        if _var_var_60 == 'list':
            return 'Listing active task skills'
        if _var_var_60 == 'list_modules':
            return 'Listing skill modules'
        if _var_var_60 == 'read':
            return f"Reading task skill: {_var_var_61}"
        if _var_var_60 == 'update':
            return f"Updating {_var_var_61}/{_var_var_36}"
        return f"Task skill: {_var_var_60}"