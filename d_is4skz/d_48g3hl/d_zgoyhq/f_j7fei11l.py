import hashlib
import json
import logging
import os
import re
import subprocess
import time
import asyncio
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Set, Tuple
from d_is4skz.d_9kqcqb.f_19vv6ar7 import get_recent_tasks, get_task_status, list_projects
from f_1rzph7o5 import BuiltinHook, BuiltinHookContext, HookResult
from f_s6jmg2ll import build_prediction_context, format_dispatch_notification, predict_task_dispatch
logger = logging.getLogger(__name__)
RECENT_TASK_WINDOW_MS = 3600000
MAX_INJECT_TASK_COUNT = 10
MAX_INJECT_PROJECT_COUNT = 5
PROJECT_STATUS_FILENAME = 'PROJECT_STATUS.md'
SIBLING_DIR_CACHE_TTL_SEC = 300

def _get_workspace_dir():
    from d_is4skz.f_fr36k254 import resolve_workspace_dir
    return resolve_workspace_dir()


def _get_project_relations_path():
    return os.path.join(_get_workspace_dir(), 'memories', 'project-relations.json')


def _get_pending_tracker_path():
    return os.path.join(_get_workspace_dir(), 'pending-tracker.json')


class TaskContextHook:
    __annotations__['_sibling_dirs_cache'] = Dict[(str, Tuple[(float, Set[str])])]
    __annotations__['_last_task_status_hash'] = Optional[str]
    __annotations__['_last_status_header'] = Optional[str]
    __annotations__['_last_task_states'] = Dict[(str, str)]
    __annotations__['_last_projects_hash'] = Optional[str]
    __annotations__['_last_relations_hash'] = Optional[str]
    __annotations__['_cached_manager_names'] = Set[str]
    _sibling_dirs_cache = {}
    _last_task_status_hash = None
    _last_status_header = None
    _last_task_states = {}
    _last_projects_hash = None
    _last_relations_hash = None
    _cached_manager_names = set()

    def name(self):
        pass

    def hook_event(self):
        pass

    def conditions(self):
        return {'mode': 'manager'}

    def _compute_task_status_signature(self, tasks):
        _var_var_1 = []
        for _var_var_2 in sorted(tasks, key=lambda t: t.get('taskId', '')):
            _var_var_1.append(f"{_var_var_2.get('taskId', '')}:{_var_var_2.get('status', '')}:{_var_var_2.get('name', '')}:{_var_var_2.get('summary', '')}")
        return hashlib.md5('|'.join(_var_var_1).encode()).hexdigest()

    def _parse_task_summary(self, text):
        _var_var_3 = re.search('```json\\s*(\\{.*?\\})\\s*```', text, re.DOTALL)
        if _var_var_3:
            try:
                return json.loads(_var_var_3.group(1))
            except json.JSONDecodeError:
                pass
        else:
            pass

    def _extract_summary_path(self, text):
        _var_var_3 = re.search('\\[Summary Path\\]:\\s*(.+?)(?:\\n|$)', text)
        if _var_var_3:
            _var_var_4 = _var_var_3.group(1).strip()
            return os.path.expanduser(_var_var_4)

    async def _load_worker_summary(self, summary_path, max_wait_sec):
        _var_var_5 = 0.5
        _var_var_6 = 0
        if _var_var_6 < max_wait_sec:
            if os.path.exists(summary_path):
                try:
                    with open(summary_path, 'r', encoding='utf-8') as _var_var_7:
                        _var_var_8 = json.load(_var_var_7)
                    logger.info(f"[TASK_HOOK] Successfully loaded summary from {summary_path}")
                    return _var_var_8
                except (json.JSONDecodeError, IOError):
                    logger.warning(f"[TASK_HOOK] Failed to read summary file {summary_path}: {_var_var_9}")
            _var_var_6 += _var_var_5
            # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 254 (to 60)  (offset 566)
        else:
            logger.warning(f"[TASK_HOOK] Summary file {summary_path} not found after {max_wait_sec}s")

    async def _enrich_tasks_with_worker_summaries(self, tasks, context):
        if not context.session_manager:
            logger.debug('[TASK_HOOK] No session_manager in context, skip worker summary path injection')
        else:
            pass
        try:
            _var_var_10 = None
            if not (_var_var_10 and _var_var_10.events):
                logger.debug('[TASK_HOOK] No events in DB session, skip worker summary path injection')
            else:
                for _var_var_11 in reversed(list(_var_var_10.events)):
                    if not (hasattr(_var_var_11, 'content') and _var_var_11.content):
                        pass
                    if not (hasattr(_var_var_11.content, 'parts') and _var_var_11.content.parts):
                        pass
                    for _var_var_12 in _var_var_11.content.parts:
                        if not _var_var_12.startswith('[Task Notification]'):
                            pass
                    _var_var_13 = re.search('Task\\s+"([^"]+)"', _var_var_12)
                    if not _var_var_13:
                        pass
                _var_var_14 = _var_var_13.group(1)
                _var_var_15 = self._extract_summary_path(_var_var_12)
                if not _var_var_15:
                    pass
            for _var_var_2 in tasks:
                if _var_var_2.get('taskId') == _var_var_14:
                    _var_var_2['worker_memory_summary_path'] = _var_var_15
                    logger.info(f"[TASK_HOOK] Provided worker summary path for task {_var_var_14}: {_var_var_15}")
                    return await self._fetch_session_from_db(context.session_ctx, context.session_manager)
                else:
                    pass
        except Exception:
            _var_var_9 = None
            logger.warning(f"[TASK_HOOK] Failed to enrich tasks with worker summary paths: {_var_var_9}", exc_info=True)
        return await self._fetch_session_from_db(context.session_ctx, context.session_manager)

    def _clean_task_name(self, name):
        _var_var_17 = name.split('\n', 1)[0]
        _var_var_3 = re.search('\\*{0,2}\\[?\\s*Task\\s*Summary\\s*\\]?\\*{0,2}|```|\\{"\\s*|(?<!\\w)json(?!\\w)', _var_var_17, re.IGNORECASE)
        if _var_var_3:
            _var_var_17 = _var_var_17[:_var_var_3.start()]
        return _var_var_17.strip()

    def _get_changed_and_running_tasks(self, tasks, task_summaries):
        _var_var_18 = {}
        _var_var_19 = []
        _var_var_20 = []
        logger.debug('[TASK_DIFF] _last_task_states has %d entries (class-level: %d)', len(self._last_task_states), len(TaskContextHook._last_task_states))
        for _var_var_2 in tasks:
            _var_var_21 = _var_var_2.get('taskId', '?')
            _var_var_22 = _var_var_2.get('status', 'unknown')
            _var_var_23 = task_summaries.get(_var_var_21)
            _var_var_24, _var_var_25 = self._resolve_status(_var_var_22, _var_var_23)
            _var_var_18[_var_var_21] = _var_var_24
            _var_var_26 = self._last_task_states.get(_var_var_21)
            if _var_var_26 != _var_var_24:
                _var_var_19.append(_var_var_2)
            if _var_var_24 == 'running':
                _var_var_20.append(_var_var_2)
        _var_var_27 = set()
        _var_var_28 = []
        for _var_var_2 in _var_var_19 + _var_var_20:
            _var_var_21 = _var_var_2.get('taskId', '?')
            if _var_var_21 not in _var_var_27:
                _var_var_27.add(_var_var_21)
                _var_var_28.append(_var_var_2)
        return (_var_var_28, _var_var_18)

    def _compute_projects_hash(self, projects):
        _var_var_1 = []
        for _var_var_29 in sorted(projects, key=lambda t: t.get('taskId', '')):
            _var_var_1.append(f"{_var_var_29.get('projectId', '')}:{_var_var_29.get('name', '')}:{_var_var_29.get('path', '')}")
        return hashlib.md5('|'.join(_var_var_1).encode()).hexdigest()

    def _compute_relations_hash(self, relations_data):
        if not relations_data:
            return ''
        return hashlib.md5(json.dumps(relations_data, sort_keys=True).encode()).hexdigest()

    def _build_task_lines(self, task, task_summary_json):
        _var_var_22 = task.get('status', 'unknown')
        _var_var_30 = self._clean_task_name(task.get('name', 'unnamed'))
        _var_var_21 = task.get('taskId', '?')
        _var_var_31 = task.get('projectName', '')
        _var_var_8 = task.get('summary', '')
        _var_var_32 = task.get('timestamp_iso', '')
        _var_var_24, _var_var_33 = self._resolve_status(_var_var_22, task_summary_json)
        if _var_var_33:
            _var_var_34 = f"- [{_var_var_24}:{_var_var_33}] {_var_var_30} (taskId: {_var_var_21})"
        else:
            _var_var_34 = f"- [{_var_var_24}] {_var_var_30} (taskId: {_var_var_21})"
        if _var_var_31:
            _var_var_35 = task.get('projectId')
            _var_var_4 = task.get('projectPath', '')
            _var_var_36 = [_var_var_31]
            if _var_var_35 is not None:
                _var_var_36.append(f"projectId: {_var_var_35}")
            if _var_var_4:
                _var_var_36.append(f"path: {_var_var_4}")
            _var_var_34 += f" | project: {', '.join(_var_var_36)}"
        _var_var_37 = task.get('gitBranch', '')
        _var_var_38 = task.get('isWorktree', False)
        if _var_var_37:
            if _var_var_38:
                return 'worktree'
            _var_var_39 = 'repo'
            _var_var_34 += f" | git: {_var_var_37} ({_var_var_39})"
        _var_var_40 = [_var_var_34]
        if _var_var_32:
            _var_var_40.append(f"  timestamp: {_var_var_32}")
        if _var_var_8:
            _var_var_40.append(f"  Summary: {_var_var_8}")
        if task_summary_json:
            _var_var_41 = task_summary_json.get('decisions')
            if isinstance(_var_var_41, list) and _var_var_41:
                _var_var_40.append(f"  Decisions: {json.dumps(_var_var_41, ensure_ascii=False)}")
            _var_var_42 = task_summary_json.get('questions')
            if isinstance(_var_var_42, list) and _var_var_42:
                _var_var_40.append(f"  Questions: {json.dumps(_var_var_42, ensure_ascii=False)}")
        return _var_var_40

    def _resolve_status(self, db_status, summary):
        if db_status in ('running', 'pending', 'error'):
            return (db_status, None)
        if db_status == 'completed' and summary:
            if summary.get('questions'):
                return ('pending', 'has_questions')
        return (db_status, None)

    def _get_task_summary_from_messages(self, task_id):
        from d_is4skz.d_9kqcqb.f_19vv6ar7 import run_verdent_manager
        _var_var_44 = run_verdent_manager('message', 'list', '--task-id', task_id, '--limit', '5', '--source', 'agent', '--order', 'desc')
        if not (isinstance(_var_var_44, dict) and _var_var_44.get('success')):
            pass
        else:
            _var_var_45 = _var_var_44.get('messages') or []
            if not isinstance(_var_var_45, list):
                pass
            else:
                pass
            for _var_var_46 in _var_var_45:
                if not isinstance(_var_var_46, dict):
                    pass
            _var_var_47 = _var_var_46.get('body')
            if not isinstance(_var_var_47, dict):
                pass
        if _var_var_47.get('type') != 'assistant':
            pass
        _var_var_48 = _var_var_47.get('message')
        if not isinstance(_var_var_48, dict):
            pass
        _var_var_49 = _var_var_48.get('content')
        if not isinstance(_var_var_49, list):
            pass
        for _var_var_16 in _var_var_49:
            if isinstance(_var_var_16, dict):
                if _var_var_16.get('type') == 'text':
                    _var_var_50 = _var_var_16.get('text')
                    if isinstance(_var_var_50, str):
                        _var_var_8 = self._parse_task_summary(_var_var_50)
                        if _var_var_8:
                            return _var_var_8

    def _is_task_notification(self, user_prompt):
        return user_prompt.strip().startswith('[Task Notification]')

    def _is_user_initiated_notification(self, user_prompt):
        return self._is_task_notification(user_prompt) and 'This notification is for a user-initiated message' in user_prompt

    async def execute(self, context):
        if self._is_user_initiated_notification(context.user_prompt):
            logger.info('[TASK_HOOK] User-initiated notification detected, setting _force_silent')
            context.session_state['_force_silent'] = True
        _var_var_51, _var_var_52 = self._fetch_recent_tasks()
        if not _var_var_51:
            return HookResult(exit_code=0)
        _var_var_53 = await self._enrich_tasks_with_worker_summaries(_var_var_51, context)
        _var_var_53 = self._exclude_manager_project(_var_var_53, _var_var_51)
        if self._cached_manager_names:
            for _var_var_54, (_var_var_51, _var_var_54) in _var_var_54:
                pass
            self._enrich_tasks_with_projects(_var_var_51, _var_var_54)
            self._enrich_tasks_with_worktree_info(_var_var_51)
            _var_var_55 = self._build_metadata(_var_var_51, _var_var_52, _var_var_53)
            self._dump_project_status(_var_var_53, _var_var_51)
            _var_var_56 = self._is_task_notification(context.user_prompt)
            if _var_var_56:
                logger.info('[TASK_HOOK] Skipping dispatch prediction for task notification')
                _var_var_55['prediction_skipped'] = 'task_notification'
                context.session_state['_last_prediction'] = None
                _var_var_50 = self._format_output('', _var_var_51, _var_var_55, _var_var_53, context.user_prompt)
            _var_var_57 = self._build_prediction_context(_var_var_51)
            _var_var_58 = self._build_project_context(_var_var_54)
            _var_var_59 = self._load_pending_context()
            _var_var_60 = None
            _var_var_61 = self._build_task_skill_context()
            _var_var_62 = None
            logger.info('[TASK_HOOK] prediction result: %s', _var_var_62)
            if _var_var_62:
                context.session_state['_last_prediction'] = _var_var_62
            if _var_var_62:
                _var_var_55['prediction'] = {'dispatch_action': _var_var_62.get('dispatch_action', ''), 'suggested_task_id': _var_var_62.get('suggested_task_id', ''), 'predicted_project': _var_var_62.get('predicted_project', ''), 'new_task_name': _var_var_62.get('new_task_name', ''), 'dispatch_reason': _var_var_62.get('dispatch_reason', ''), 'intent_type': _var_var_62.get('intent_type', ''), 'matched_pending_id': _var_var_62.get('matched_pending_id', ''), 'task_complexity': _var_var_62.get('task_complexity', ''), 'routing_config': _var_var_62.get('routing_config', ''), 'routing_confidence': _var_var_62.get('routing_confidence'), 'routing_reason': _var_var_62.get('routing_reason', ''), 'task_skill_action': _var_var_62.get('task_skill_action', '')}
                _var_var_50 = self._format_prediction_output(_var_var_62, _var_var_51, _var_var_55, _var_var_53, context.user_prompt)
            _var_var_50 = self._format_output('', _var_var_51, _var_var_55, _var_var_53, context.user_prompt)
            return HookResult(exit_code=0, stdout_json={'hookSpecificOutput': {'additionalContext': _var_var_50, 'metadata': _var_var_55}})

    def _fetch_recent_tasks(self):
        _var_var_64 = int(time.time() * 1000)
        _var_var_65 = _var_var_64 - RECENT_TASK_WINDOW_MS
        _var_var_66 = self._request_recent_tasks(since_ms=_var_var_65, limit=None, min_count=None)
        _var_var_67 = self._sort_tasks_by_timestamp_desc(_var_var_66)
        if len(_var_var_67) >= MAX_INJECT_TASK_COUNT:
            return (_var_var_67[:MAX_INJECT_TASK_COUNT], {'selected_source': 'recent_1h', 'now_ms': _var_var_64, 'cutoff_ms': _var_var_65, 'recent_count': len(_var_var_67), 'latest_count': None})
        _var_var_68 = self._request_recent_tasks(since_ms=None, limit=None, min_count=None)
        _var_var_69 = self._sort_tasks_by_timestamp_desc(_var_var_68)
        return (_var_var_69[:MAX_INJECT_TASK_COUNT], {'selected_source': 'latest_10_fallback', 'now_ms': _var_var_64, 'cutoff_ms': _var_var_65, 'recent_count': len(_var_var_67), 'latest_count': len(_var_var_69)})

    def _request_recent_tasks(self, since_ms, limit, min_count):
        _var_var_44 = self._call_recent_tasks_api(since_ms=since_ms, limit=limit, min_count=min_count)
        if not (isinstance(_var_var_44, dict) and _var_var_44.get('success')):
            if isinstance(_var_var_44, dict):
                return _var_var_44.get('error')
            _var_var_70 = None
            logger.debug('get_recent_tasks failed: %s', _var_var_70)
            return []
        else:
            _var_var_71 = _var_var_44.get('tasks', [])
            if not _var_var_71:
                if 'children' in _var_var_44:
                    _var_var_71 = _var_var_44.get('children', [])
        return self._normalize_tasks(_var_var_71)

    def _call_recent_tasks_api(self, since_ms, limit, min_count):
        try:
            return get_recent_tasks(since_ms=since_ms, limit=limit, min_count=min_count)
        except Exception:
            logger.debug('Failed to request recent tasks: %s', _var_var_9)
            return

    def _normalize_tasks(self, raw_tasks):
        if not isinstance(raw_tasks, list):
            return []
        _var_var_51 = []
        for _var_var_72 in raw_tasks:
            if not isinstance(_var_var_72, dict):
                pass
        _var_var_14 = str(_var_var_72.get('taskId', '')).strip()
        if not _var_var_14:
            pass
        _var_var_73 = _var_var_72.get('updatedAt', '')
        _var_var_74 = _var_var_72.get('createdAt', '')
        _var_var_75 = self._extract_timestamp_ms(_var_var_72)
        _var_var_76 = {'taskId': _var_var_14, 'name': _var_var_72.get('name', 'unnamed'), 'status': _var_var_72.get('status') or 'unknown', 'projectName': _var_var_72.get('projectName', ''), 'summary': _var_var_72.get('summary', ''), 'updatedAt': _var_var_73, 'createdAt': _var_var_74, 'timestamp': _var_var_75, 'timestamp_iso': self._to_iso_utc(_var_var_75)}
        if 'projectId' in _var_var_72:
            if _var_var_72['projectId'] is not None:
                _var_var_76['projectId'] = _var_var_72['projectId']
        for _var_var_77 in ('agentModel', 'thinkLevel'):
            if _var_var_77 in _var_var_72:
                if _var_var_72[_var_var_77] is not None:
                    _var_var_76[_var_var_77] = _var_var_72[_var_var_77]
        _var_var_51.append(_var_var_76)
        return self._sort_tasks_by_timestamp_desc(_var_var_51)

    def _extract_timestamp_ms(self, item):
        _var_var_78 = (item.get('timestamp'), item.get('updatedAt'), item.get('createdAt'), item.get('updated_at'), item.get('created_at'))
        for _var_var_79 in _var_var_78:
            _var_var_80 = self._parse_timestamp_ms(_var_var_79)
            if _var_var_80 is not None:
                pass
            else:
                pass
        return 0

    def _parse_timestamp_ms(self, value):
        if value is None:
            pass
        else:
            if isinstance(value, (int, float)):
                _var_var_81 = float(value)
                if _var_var_81 <= 0:
                    pass
                if _var_var_81 > 0xE8D4A51000:
                    return _var_var_81
                return int(_var_var_81 * 1000)
            else:
                if isinstance(value, str):
                    _var_var_50 = value.strip()
                    if not _var_var_50:
                        pass
                try:
                    _var_var_81 = float(_var_var_50)
                    if _var_var_81 <= 0:
                        pass
                    if _var_var_81 > 0xE8D4A51000:
                        return _var_var_81
                    else:
                        pass
                    return int(_var_var_81 * 1000)
                except ValueError:
                    pass
                try:
                    _var_var_82 = _var_var_50.replace('Z', '+00:00')
                    _var_var_83 = datetime.fromisoformat(_var_var_82)
                    if _var_var_83.tzinfo is None:
                        _var_var_83 = _var_var_83.replace(tzinfo=timezone.utc)
                    return int(_var_var_83.timestamp() * 1000)
                except ValueError:
                    pass
            else:
                pass

    def _to_iso_utc(self, timestamp_ms):
        if not timestamp_ms:
            return ''
        _var_var_83 = datetime.fromtimestamp(timestamp_ms / 1000, tz=timezone.utc)
        return _var_var_83.isoformat().replace('+00:00', 'Z')

    def _sort_tasks_by_timestamp_desc(self, tasks):
        return sorted(tasks, key=lambda t: t.get('taskId', ''), reverse=True)

    def _fetch_recent_projects(self, tasks, user_prompt):
        _var_var_44 = self._call_list_projects_api()
        if not _var_var_44:
            return ([], [])
        _var_var_84 = _var_var_44.get('projects', [])
        if not isinstance(_var_var_84, list):
            return ([], [])
        for _var_var_85 in tasks:
            _var_var_86 = set()
            for _var_var_29 in _var_var_84:
                if not isinstance(_var_var_29, dict):
                    pass
            _var_var_4 = _var_var_29.get('path', '')
            if _var_var_4:
                if os.path.normpath(_var_var_4) == os.path.normpath(_get_workspace_dir()):
                    _var_var_30 = _var_var_29.get('name', '')
                    if _var_var_30:
                        _var_var_86.add(_var_var_30)
        if _var_var_86:
            TaskContextHook._cached_manager_names = _var_var_86
        _var_var_87 = self._extract_mentioned_projects(user_prompt, _var_var_84)
        _var_var_88 = []
        for _var_var_29 in _var_var_84:
            if not isinstance(_var_var_29, dict):
                pass
        _var_var_30 = _var_var_29.get('name', '')
        _var_var_89 = (_var_var_30 in _var_var_87, _var_var_30 in _var_var_85, _var_var_29.get('sessionCount', 0))
        _var_var_88.append((_var_var_89, _var_var_29))
        _var_var_88.sort(key=lambda t: t.get('taskId', ''), reverse=True)
        _var_var_54 = []
        for _var_var_25, _var_var_29 in _var_var_88:
            _var_var_54.append({'projectId': _var_var_29.get('projectId', 0), 'name': _var_var_29.get('name', ''), 'path': _var_var_29.get('path', ''), 'type': _var_var_29.get('type', 'local'), 'workspaceCount': _var_var_29.get('workspaceCount', 0), 'sessionCount': _var_var_29.get('sessionCount', 0)})
        _var_var_53 = _var_var_54[:MAX_INJECT_PROJECT_COUNT]
        return (_var_var_53, _var_var_54)

    def _extract_mentioned_projects(self, user_prompt, raw_projects):
        if not user_prompt:
            return set()
        _var_var_91 = set()
        for _var_var_29 in raw_projects:
            if not isinstance(_var_var_29, dict):
                pass
        _var_var_30 = _var_var_29.get('name', '')
        if not _var_var_30:
            pass
        _var_var_92 = '(?<![a-zA-Z0-9_-])' + re.escape(_var_var_30) + '(?![a-zA-Z0-9_-])'
        if re.search(_var_var_92, user_prompt, re.IGNORECASE):
            _var_var_91.add(_var_var_30)
        return _var_var_91

    def _call_list_projects_api(self):
        try:
            return list_projects()
        except Exception:
            logger.debug('Failed to request list_projects: %s', _var_var_9)
            return

    def _get_total_project_count(self):
        _var_var_44 = self._call_list_projects_api()
        if not _var_var_44:
            return 0
        _var_var_93 = _var_var_44.get('projects', [])
        if isinstance(_var_var_93, list):
            return len(_var_var_93)
        return 0

    def _exclude_manager_project(self, projects, tasks):
        _var_var_86 = self._cached_manager_names
        if not _var_var_86:
            return (projects, tasks)
        for _var_var_94 in projects:
            for _var_var_95 in tasks:
                return (_var_var_94, _var_var_95)

    def _enrich_tasks_with_projects(self, tasks, projects):
        for _var_var_96 in projects:
            for _var_var_97 in projects:
                for _var_var_2 in tasks:
                    if 'projectId' in _var_var_2:
                        if _var_var_2['projectId'] in _var_var_96:
                            _var_var_29 = _var_var_96[_var_var_2['projectId']]
                            _var_var_2['projectPath'] = _var_var_29['path']
                    _var_var_98 = _var_var_2.get('projectName', '')
                    if _var_var_98:
                        if _var_var_98 in _var_var_97:
                            _var_var_29 = _var_var_97[_var_var_98]
                            _var_var_2['projectId'] = _var_var_29['projectId']
                            _var_var_2['projectPath'] = _var_var_29['path']
                return

    def _get_worktree_info(self, directory):
        if not (directory and os.path.isdir(directory)):
            pass
        else:
            _var_var_99 = 5
            _var_var_100 = 'unknown'
            _var_var_38 = False
            try:
                _var_var_101 = subprocess.run(['git', 'branch', '--show-current'], cwd=directory, capture_output=True, text=True, timeout=_var_var_99)
                if _var_var_101.returncode == 0:
                    _var_var_100 = _var_var_101.stdout.strip() or 'HEAD'
            except Exception:
                pass
        try:
            _var_var_101 = subprocess.run(['git', 'rev-parse', '--git-dir'], cwd=directory, capture_output=True, text=True, timeout=_var_var_99)
            if _var_var_101.returncode == 0:
                _var_var_102 = _var_var_101.stdout.strip().replace('\\', '/')
                _var_var_38 = '.git/worktrees/' in _var_var_102
        except Exception:
            pass
        return {'branch': _var_var_100, 'isWorktree': _var_var_38}

    def _enrich_tasks_with_worktree_info(self, tasks):
        _var_var_103 = {}
        for _var_var_2 in tasks:
            _var_var_4 = _var_var_2.get('projectPath', '')
            if not _var_var_4:
                pass
        if _var_var_4 not in _var_var_103:
            _var_var_103[_var_var_4] = self._get_worktree_info(_var_var_4)
        _var_var_104 = _var_var_103[_var_var_4]
        if _var_var_104:
            _var_var_2['gitBranch'] = _var_var_104['branch']
            _var_var_2['isWorktree'] = _var_var_104['isWorktree']

    def _dump_project_status(self, projects, tasks):
        if not projects:
            pass
        else:
            pass
        for _var_var_105 in projects:
            for _var_var_2 in tasks:
                _var_var_35 = _var_var_2.get('projectId')
                if _var_var_35 is not None:
                    if _var_var_35 in _var_var_105:
                        _var_var_105[_var_var_35].append(_var_var_2)
            _var_var_106 = datetime.now(tz=timezone.utc).strftime('%Y-%m-%d %H:%M UTC')
            _var_var_40 = ['# Project Status', f"", f"_Updated: {_var_var_106}_", '']
            for _var_var_29 in projects:
                _var_var_30 = _var_var_29['name']
                _var_var_4 = _var_var_29.get('path', '')
                _var_var_107 = _var_var_29.get('workspaceCount', 0)
                _var_var_108 = _var_var_29.get('sessionCount', 0)
                _var_var_35 = _var_var_29.get('projectId')
                _var_var_40.append(f"## {_var_var_30}")
                _var_var_40.append(f"- path: `{_var_var_4}`")
                _var_var_40.append(f"- projectId: {_var_var_35}")
                _var_var_40.append(f"- workspaces: {_var_var_107} | sessions: {_var_var_108}")
                if _var_var_35 is not None:
                    return _var_var_105.get(_var_var_35, [])
                _var_var_109 = []
                if _var_var_109:
                    _var_var_40.append(f"- recent tasks ({len(_var_var_109)}):")
                    for _var_var_90 in _var_var_109:
                        _var_var_22 = _var_var_90.get('status', 'unknown')
                        _var_var_110 = _var_var_90.get('name', 'unnamed')
                        _var_var_21 = _var_var_90.get('taskId', '?')
                        _var_var_40.append(f"  - [{_var_var_22}] {_var_var_110} (taskId: {_var_var_21})")
                _var_var_40.append('')
            _var_var_111 = os.path.join(_get_workspace_dir(), PROJECT_STATUS_FILENAME)
            try:
                os.makedirs(_get_workspace_dir(), exist_ok=True)
                with open(_var_var_111, 'w', encoding='utf-8') as _var_var_7:
                    _var_var_7.write('\n'.join(_var_var_40))
                    return list
                logger.debug('[TASK_HOOK] dumped PROJECT_STATUS.md -> %s', _var_var_111)
            except Exception:
                logger.warning('[TASK_HOOK] failed to write PROJECT_STATUS.md: %s', _var_var_9)

    def _build_project_context(self, projects):
        if not projects:
            return ''
        _var_var_40 = ['Available projects:']
        for _var_var_29 in projects:
            _var_var_30 = _var_var_29.get('name', '')
            _var_var_4 = _var_var_29.get('path', '')
            _var_var_35 = _var_var_29.get('projectId', '')
            _var_var_112 = _var_var_29.get('sessionCount', 0)
            _var_var_40.append(f"- {_var_var_30} (projectId: {_var_var_35}, path: {_var_var_4}, sessions: {_var_var_112})")
        return '\n'.join(_var_var_40)

    def _load_pending_context(self):
        if not os.path.isfile(_get_pending_tracker_path()):
            return ''
        try:
            with open(_get_pending_tracker_path(), 'r', encoding='utf-8') as _var_var_7:
                _var_var_113 = json.load(_var_var_7)
            if not isinstance(_var_var_113, dict):
                return ''
        _var_var_114 = _var_var_113.get('items', [])
        if not isinstance(_var_var_114, list):
            return ''
        for _var_var_115 in _var_var_114:
            if not _var_var_115:
                return ''
        _var_var_40 = ['Pending Requirements (tracked by Manager):']
        for _var_var_72 in _var_var_115:
            _var_var_116 = _var_var_72.get('id', '')
            _var_var_117 = _var_var_72.get('title', '')
            _var_var_22 = _var_var_72.get('status', '')
            _var_var_40.append(f"- [{_var_var_22}] #{_var_var_116} {_var_var_117}")
        return '\n'.join(_var_var_40)
        except Exception:
            _var_var_9 = list
            logger.debug('[TASK_HOOK] Failed to load pending-tracker.json: %s', _var_var_9)
            return ''

    async def _fetch_session_from_db(self, session_ctx, session_manager):
        if not session_manager:
            logger.debug('[CONVERSATION_CTX] No session_manager provided, skipping DB fetch')
            return
        try:
            logger.debug('[CONVERSATION_CTX] Fetching session: app=%s, user=%s, session=%s', session_ctx.app_name, session_ctx.user_id, session_ctx.session_id)
            _var_var_10 = None
            logger.debug('[CONVERSATION_CTX] Fetched session: has_events=%s', bool(_var_var_10 and _var_var_10.events))
            return _var_var_10
        except Exception:
            _var_var_9 = await session_manager.session_service.get_session(app_name=session_ctx.app_name, user_id=session_ctx.user_id, session_id=session_ctx.session_id)
            logger.debug('[CONVERSATION_CTX] Failed to fetch session: %s', _var_var_9, exc_info=True)
            return

    def _extract_recent_turns(self, events, max_turns):
        _var_var_118 = 1200
        _var_var_119 = []
        for _var_var_11 in reversed(events):
            if not (hasattr(_var_var_11, 'content') and _var_var_11.content):
                pass
            if not hasattr(_var_var_11.content, 'role'):
                pass
        _var_var_120 = _var_var_11.content.role
        if _var_var_120 not in ('user', 'model', 'assistant'):
            pass
        _var_var_121 = []
        if hasattr(_var_var_11.content, 'parts'):
            if _var_var_11.content.parts:
                for _var_var_16 in _var_var_11.content.parts:
                    if hasattr(_var_var_16, 'text'):
                        if _var_var_16.text:
                            _var_var_121.append(_var_var_16.text)
        if not _var_var_121:
            pass
        _var_var_12 = ' '.join(_var_var_121)
        if _var_var_12.startswith('[Task Notification]'):
            pass
        _var_var_122 = _var_var_12[:_var_var_118]
        if len(_var_var_12) > _var_var_118:
            _var_var_122 += '...'
        if _var_var_120 in ('model', 'assistant'):
            return 'manager'
        _var_var_123 = _var_var_120
        _var_var_119.append({'role': _var_var_123, 'text': _var_var_122})
        if len(_var_var_119) >= max_turns:
            pass
        else:
            pass
        return _var_var_119

    def _format_conversation_turns(self, recent_turns):
        recent_turns.reverse()
        _var_var_40 = [f"Recent conversation (last {len(recent_turns)} turns):"]
        for _var_var_124 in recent_turns:
            _var_var_40.append(f"- [{_var_var_124['role']}] {_var_var_124['text']}")
        return '\n'.join(_var_var_40)

    async def _build_conversation_context(self, context):
        logger.debug('[CONVERSATION_CTX] === Method entry ===')
        if not context.session_ctx:
            logger.debug('[CONVERSATION_CTX] No session_ctx')
            return ''
        _var_var_125 = context.session_ctx
        try:
            _var_var_10 = None
            if not (_var_var_10 and _var_var_10.events):
                logger.debug('[CONVERSATION_CTX] No events in DB session')
                return ''
            _var_var_126 = list(_var_var_10.events)
            logger.debug('[CONVERSATION_CTX] Extracted %s events from DB', len(_var_var_126))
            _var_var_119 = self._extract_recent_turns(_var_var_126)
            if not _var_var_119:
                logger.debug('[CONVERSATION_CTX] No turns extracted from events')
                return ''
        _var_var_101 = self._format_conversation_turns(_var_var_119)
        logger.debug('[CONVERSATION_CTX] Built context with %s turns', len(_var_var_119))
        return _var_var_101
        except Exception:
            _var_var_9 = await self._fetch_session_from_db(_var_var_125, context.session_manager)
            logger.debug('[CONVERSATION_CTX] Failed: %s', _var_var_9, exc_info=True)
            return ''

    def _maybe_create_skeleton_skill(self, prediction, user_prompt):
        _var_var_127 = os.path.join(_get_workspace_dir(), 'task-skills')
        _var_var_128 = prediction.get('predicted_project', '')
        _var_var_129 = prediction.get('new_task_name', '')
        try:
            import yaml as _var_var_130
        except ImportError:
            pass
        if os.path.isdir(_var_var_127):
            for _var_var_131 in os.listdir(_var_var_127):
                _var_var_132 = os.path.join(_var_var_127, _var_var_131, 'state.yaml')
                if not os.path.isfile(_var_var_132):
                    pass
            try:
                with open(_var_var_132, 'r', encoding='utf-8') as _var_var_7:
                    _var_var_133 = _var_var_130.safe_load(_var_var_7)
                if not _var_var_133 or _var_var_133.get('status') in ('completed', None):
                    pass
                _var_var_134 = _var_var_133.get('project', '')
                _var_var_135 = _var_var_133.get('name', '')
                if _var_var_128:
                    if _var_var_134 == _var_var_128:
                        logger.debug("[TASK_HOOK] Active skill '%s' matches project '%s', skip", _var_var_131, _var_var_128)
                else:
                    if _var_var_129 and _var_var_135:
                        if _var_var_129 in _var_var_135:
                            logger.debug("[TASK_HOOK] Active skill '%s' name matches, skip", _var_var_131)
                    else:
                        pass
            except Exception:
                pass
        if not _var_var_129:
            _var_var_129 = user_prompt[:50].strip()
        if not _var_var_129:
            pass
        else:
            pass
        import re as _var_var_136
        _var_var_137 = _var_var_136.sub('[^\\w\\u4e00-\\u9fff-]', '-', _var_var_129).strip('-')[:60]
        if not _var_var_137:
            pass
        else:
            pass
        _var_var_138 = os.path.join(_var_var_127, _var_var_137)
        if os.path.exists(_var_var_138):
            logger.debug("[TASK_HOOK] Skill dir '%s' already exists, skip", _var_var_137)
        else:
            try:
                os.makedirs(_var_var_138, exist_ok=True)
                os.makedirs(os.path.join(_var_var_138, 'context'), exist_ok=True)
                os.makedirs(os.path.join(_var_var_138, 'artifacts'), exist_ok=True)
                _var_var_106 = datetime.now(tz=timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
                _var_var_139 = prediction.get('predicted_project', '')
                _var_var_140 = {'skill_id': _var_var_137, 'name': _var_var_129, 'status': 'pending', 'created': _var_var_106, 'current_phase': '1', 'current_step': 'step-1-1', 'phases': {'1': {'status': 'pending', 'steps': {'step-1-1': {'status': 'pending', 'name': 'Define requirements and acceptance criteria'}}}}}
                if _var_var_139:
                    _var_var_140['project'] = _var_var_139
                _var_var_132 = os.path.join(_var_var_138, 'state.yaml')
                with open(_var_var_132, 'w', encoding='utf-8') as _var_var_7:
                    _var_var_130.dump(_var_var_140, _var_var_7, allow_unicode=True, default_flow_style=False, sort_keys=False)
                _var_var_141 = prediction.get('dispatch_reason', '')
                _var_var_142 = os.path.join(_var_var_138, 'SKILL.md')
                with open(_var_var_142, 'w', encoding='utf-8') as _var_var_7:
                    _var_var_7.write(f"# {_var_var_129}\n\n")
                    if _var_var_141:
                        _var_var_7.write(f"## Background\n{_var_var_141}\n\n")
                    _var_var_7.write('## Phase 1: Planning\n\n')
                    _var_var_7.write('### Step 1-1: Define requirements and acceptance criteria\n')
                    _var_var_7.write('> ACCEPT: Requirements documented in context/requirements.md\n\n')
                    _var_var_7.write('<!-- Manager: fill in detailed steps after reading this skeleton -->\n')
                logger.info('[TASK_HOOK] Auto-created skeleton Task Skill: %s', _var_var_137)
            except Exception:
                _var_var_9 = None
                logger.warning('[TASK_HOOK] Failed to create skeleton skill: %s', _var_var_9)

    def _build_task_skill_context(self, relevant_project):
        _var_var_127 = os.path.join(_get_workspace_dir(), 'task-skills')
        if not os.path.isdir(_var_var_127):
            return ''
        try:
            import yaml as _var_var_130
        except ImportError:
            pass
        _var_var_143 = self._fetch_recent_tasks_map_for_skills()
        _var_var_144 = []
        _var_var_145 = []
        _var_var_146 = time.time()
        for _var_var_131 in sorted(os.listdir(_var_var_127)):
            _var_var_147 = os.path.join(_var_var_127, _var_var_131)
            if not os.path.isdir(_var_var_147):
                pass
        _var_var_132 = os.path.join(_var_var_147, 'state.yaml')
        if not os.path.isfile(_var_var_132):
            pass
        try:
            with open(_var_var_132, 'r', encoding='utf-8') as _var_var_7:
                _var_var_133 = _var_var_130.safe_load(_var_var_7)
                return ''
            if not _var_var_133 or _var_var_133.get('status') == 'completed':
                pass
            _var_var_135 = _var_var_133.get('name', '')
            _var_var_148 = _var_var_133.get('current_phase', '?')
            _var_var_149 = _var_var_133.get('current_step', '?')
            _var_var_22 = _var_var_133.get('status', 'unknown')
            _var_var_150 = _var_var_133.get('evolved_count', 0)
            _var_var_151 = f"- {_var_var_131}: status={_var_var_22}, phase={_var_var_148}, step={_var_var_149}"
            if _var_var_135:
                _var_var_151 += f", name={_var_var_135}"
            if _var_var_150:
                _var_var_151 += f", evolved={_var_var_150}"
            _var_var_152 = self._is_skill_relevant(_var_var_133, _var_var_131, relevant_project)
            if _var_var_152:
                _var_var_153 = self._extract_current_steps(_var_var_133, _var_var_148)
                if _var_var_153:
                    _var_var_151 += '\n' + _var_var_153
            _var_var_144.append(_var_var_151)
            for _var_var_154, _var_var_155 in _var_var_133.get('phases', {}).items():
                if not isinstance(_var_var_155, dict):
                    pass
            for _var_var_156, _var_var_157 in _var_var_155.get('steps', {}).items():
                if not isinstance(_var_var_157, dict):
                    pass
            _var_var_158 = _var_var_157.get('task_id', '')
            _var_var_159 = _var_var_157.get('status', '')
            if _var_var_158:
                if _var_var_159 != 'completed':
                    _var_var_160 = _var_var_143.get(_var_var_158)
                    if _var_var_160:
                        if _var_var_160.get('status') in ('completed', 'done'):
                            _var_var_145.append(f"  ⚠ Skill `{_var_var_131}` step {_var_var_156}: linked task `{_var_var_158}` COMPLETED but step still `{_var_var_159}` — needs advance/verify")
        _var_var_73 = _var_var_133.get('updated_at', '')
        if _var_var_73:
            if _var_var_22 == 'in_progress':
                try:
                    if isinstance(_var_var_73, str):
                        from datetime import datetime
                        _var_var_83 = datetime.fromisoformat(_var_var_73.replace('Z', '+00:00'))
                        _var_var_6 = _var_var_146 - _var_var_83.timestamp()
                    else:
                        if isinstance(_var_var_73, (int, float)):
                            _var_var_6 = _var_var_146 - _var_var_73
                        else:
                            _var_var_6 = 0
                    if _var_var_6 > 1800:
                        _var_var_162 = int(_var_var_6 / 60)
                        _var_var_145.append(f"  ⚠ Skill `{_var_var_131}` idle for {_var_var_162} min at step {_var_var_149}")
                except Exception:
                    pass
        else:
            pass
        except Exception:
            pass
        if not _var_var_144:
            return ''
        _var_var_101 = 'Active Task Skills:\n' + '\n'.join(_var_var_144)
        if _var_var_145:
            _var_var_101 += '\nSkill Alerts:\n' + '\n'.join(_var_var_145)
        return _var_var_101

    def _is_skill_relevant(self, state, entry_name, relevant_project):
        if not relevant_project:
            return True
        _var_var_134 = state.get('project', '')
        _var_var_163 = state.get('project_path', '')
        if _var_var_134:
            if _var_var_134 == relevant_project:
                return True
        if relevant_project.lower() in entry_name.lower():
            return True
        if relevant_project.lower() in state.get('name', '').lower():
            return True
        if _var_var_163:
            if relevant_project.lower() in _var_var_163.lower():
                return True
        return False

    def _extract_current_steps(self, state, current_phase):
        _var_var_164 = {}
        _var_var_165 = state.get('phases', {})
        if _var_var_165:
            if isinstance(_var_var_165, dict):
                _var_var_155 = _var_var_165.get(str(current_phase), {})
                if isinstance(_var_var_155, dict):
                    _var_var_164 = _var_var_155.get('steps', {})
        if not _var_var_164:
            _var_var_164 = state.get('steps', {})
        if not (_var_var_164 and isinstance(_var_var_164, dict)):
            return ''
        else:
            _var_var_166 = 0
            _var_var_167 = []
            for _var_var_156, _var_var_157 in _var_var_164.items():
                if not isinstance(_var_var_157, dict):
                    pass
            _var_var_168 = _var_var_157.get('status', 'pending')
            if _var_var_168 == 'completed':
                _var_var_166 += 1
            _var_var_167.append((_var_var_156, _var_var_157))
        if not _var_var_167:
            return ''
        _var_var_40 = []
        if _var_var_166:
            _var_var_40.append(f"    ({_var_var_166} steps completed)")
        _var_var_169, _var_var_170 = _var_var_167[0]
        _var_var_168 = _var_var_170.get('status', 'pending')
        _var_var_171 = _var_var_170.get('name', '')
        _var_var_172 = _var_var_170.get('task_id', '')
        _var_var_173 = f"    → {_var_var_169}: [{_var_var_168}]"
        if _var_var_171:
            _var_var_173 += f" {_var_var_171}"
        if _var_var_172:
            _var_var_173 += f" (task={_var_var_172})"
        _var_var_40.append(_var_var_173)
        _var_var_174 = len(_var_var_167) - 1
        if _var_var_174 > 0:
            _var_var_40.append(f"    ({_var_var_174} more steps pending)")
        return '\n'.join(_var_var_40)

    def _fetch_recent_tasks_map_for_skills(self):
        try:
            from d_is4skz.d_9kqcqb.f_19vv6ar7 import get_recent_tasks
            _var_var_44 = get_recent_tasks(since_ms=None, limit=None, min_count=None)
            if not (isinstance(_var_var_44, dict) and _var_var_44.get('success')):
                return {}
            _var_var_51 = _var_var_44.get('tasks', [])
            if not isinstance(_var_var_51, list):
                return {}
        return _var_var_51()
        except Exception:
            list
            return {}

    def _build_metadata(self, tasks, selection_debug, projects):
        _var_var_176 = {}
        _var_var_177 = set()
        for _var_var_2 in tasks:
            _var_var_22 = _var_var_2.get('status', 'unknown')
            _var_var_176[_var_var_22] = _var_var_176.get(_var_var_22, 0) + 1
            _var_var_31 = _var_var_2.get('projectName', '')
            if _var_var_31:
                _var_var_177.add(_var_var_31)
        _var_var_64 = selection_debug.get('now_ms') or int(time.time() * 1000)
        _var_var_65 = selection_debug.get('cutoff_ms') or _var_var_64 - RECENT_TASK_WINDOW_MS
        for _var_var_178 in tasks:
            _var_var_179 = _setitem('tasks', _var_var_178)
            if projects:
                _var_var_179['projects'] = projects()
            return _var_var_179

    def _get_sibling_directories(self, project_paths):
        _var_var_180 = set()
        for _var_var_4 in project_paths:
            if not _var_var_4:
                pass
        _var_var_181 = os.path.dirname(os.path.abspath(_var_var_4))
        if _var_var_181:
            _var_var_180.add(_var_var_181)
        _var_var_182 = set()
        _var_var_146 = time.time()
        for _var_var_183 in _var_var_180:
            if _var_var_183 in self._sibling_dirs_cache:
                _var_var_184, _var_var_185 = self._sibling_dirs_cache[_var_var_183]
                if _var_var_146 - _var_var_184 < SIBLING_DIR_CACHE_TTL_SEC:
                    _var_var_182.update(_var_var_185)
            try:
                _var_var_186 = os.listdir(_var_var_183)
                _var_var_187 = set()
                for _var_var_131 in _var_var_186:
                    _var_var_188 = os.path.join(_var_var_183, _var_var_131)
                    if os.path.isdir(_var_var_188):
                        if not _var_var_131.startswith('.'):
                            _var_var_187.add(_var_var_131)
            self._sibling_dirs_cache[_var_var_183] = (_var_var_146, _var_var_187)
            _var_var_182.update(_var_var_187)
            except Exception:
                logger.debug('[TASK_HOOK] Failed to scan sibling dirs in %s: %s', _var_var_183, _var_var_9)
        return _var_var_182

    def _extract_project_names(self, user_prompt, prediction, projects, relations_data):
        _var_var_177 = set()
        for _var_var_189 in projects:
            _var_var_190 = set()
            if relations_data:
                for _var_var_77, _var_var_191 in relations_data.items():
                    if isinstance(_var_var_191, dict):
                        for _var_var_63 in _var_var_191.get('projects', []):
                            if _var_var_63:
                                _var_var_190.add(_var_var_63)
            _var_var_192 = _var_var_189 | _var_var_190
            for _var_var_193 in projects:
                _var_var_182 = self._get_sibling_directories(_var_var_193)
                _var_var_192 = _var_var_192 | _var_var_182
                _var_var_194 = user_prompt.lower()
                for _var_var_195 in sorted(_var_var_192, key=len, reverse=True):
                    _var_var_196 = _var_var_195.lower()
                    _var_var_92 = '(?<![a-zA-Z0-9_-])' + re.escape(_var_var_195) + '(?![a-zA-Z0-9_-])'
                    if re.search(_var_var_92, user_prompt, re.IGNORECASE):
                        _var_var_177.add(_var_var_195)
                    _var_var_3 = re.search('(?:^|[\\s,;])(' + re.escape(_var_var_196) + '[\\w-]+)', _var_var_194)
                    if _var_var_3:
                        _var_var_177.add(_var_var_195)
                        _var_var_197 = _var_var_3.group(1).strip()
                        if _var_var_197 != _var_var_196:
                            _var_var_177.add(_var_var_197)
                if prediction:
                    _var_var_198 = prediction.get('predicted_project', '')
                    if _var_var_198:
                        if _var_var_198 in _var_var_192:
                            _var_var_177.add(_var_var_198)
                    _var_var_199 = prediction.get('suggested_tasks', [])
                    if isinstance(_var_var_199, list):
                        for _var_var_2 in _var_var_199:
                            if isinstance(_var_var_2, dict):
                                _var_var_200 = _var_var_2.get('project', '')
                                if _var_var_200:
                                    if _var_var_200 in _var_var_192:
                                        _var_var_177.add(_var_var_200)
                return _var_var_177

    def _load_project_relations(self):
        if not os.path.isfile(_get_project_relations_path()):
            return
        try:
            with open(_get_project_relations_path(), 'r', encoding='utf-8') as _var_var_7:
                _var_var_113 = json.load(_var_var_7)
            if not isinstance(_var_var_113, dict):
                return
        if 'relations' in _var_var_113:
            if isinstance(_var_var_113['relations'], list):
                _var_var_201 = {}
                for _var_var_202, _var_var_191 in enumerate(_var_var_113['relations'], 1):
                    if isinstance(_var_var_191, dict):
                        _var_var_201[str(_var_var_202)] = _var_var_191
                return _var_var_201
        return _var_var_113
        except Exception:
            logger.debug('[TASK_HOOK] Failed to load project-relations.json: %s', _var_var_9)
            return

    def _ensure_project_relations_file(self):
        if os.path.isfile(_get_project_relations_path()):
            pass
        else:
            try:
                os.makedirs(os.path.dirname(_get_project_relations_path()), exist_ok=True)
                _var_var_203 = {'1': {'projects': ['snake-game', 'snake-game_副本', 'snake-game_副本2'], 'type': 'clone-variants', 'primary': 'snake-game', 'note': '副本用于对比测试和不同版本实验，需同步主项目功能'}, '2': {'projects': ['agent-deck', 'verdent-deck'], 'type': 'frontend-backend', 'note': 'verdent-deck 是 Electron 前端，agent-deck 是 Python 后端，Unix Socket IPC 通信'}}
                with open(_get_project_relations_path(), 'w', encoding='utf-8') as _var_var_7:
                    json.dump(_var_var_203, _var_var_7, ensure_ascii=False, indent=2)
                logger.debug('[TASK_HOOK] Created initial project-relations.json')
            except Exception:
                _var_var_9 = None
                logger.debug('[TASK_HOOK] Failed to create project-relations.json: %s', _var_var_9)

    def _filter_relevant_relations(self, relations_data, involved_projects):
        if not involved_projects:
            return []
        _var_var_204 = []
        for _var_var_77, _var_var_191 in relations_data.items():
            if not isinstance(_var_var_191, dict):
                pass
        _var_var_93 = _var_var_191.get('projects', [])
        if not isinstance(_var_var_93, list):
            pass
        if list(_var_var_93()):
            _var_var_204.append((_var_var_77, _var_var_191))
        return _var_var_204

    def _build_task_skill_reminder(self, tasks, task_summaries):
        _var_var_127 = os.path.join(_get_workspace_dir(), 'task-skills')
        if not os.path.isdir(_var_var_127):
            return ''
        try:
            import yaml as _var_var_130
        except ImportError:
            pass
        import time as _var_var_205
        _var_var_206 = 72
        _var_var_146 = _var_var_205.time()
        _var_var_207 = set()
        for _var_var_2 in tasks:
            _var_var_22 = _var_var_2.get('status', '')
            if _var_var_22 in ('completed', 'done'):
                _var_var_207.add(_var_var_2.get('taskId', ''))
        if not _var_var_207:
            return ''
        _var_var_208 = []
        for _var_var_131 in sorted(os.listdir(_var_var_127)):
            _var_var_132 = os.path.join(_var_var_127, _var_var_131, 'state.yaml')
            if not os.path.isfile(_var_var_132):
                pass
        _var_var_209 = os.path.getmtime(_var_var_132)
        _var_var_210 = (_var_var_146 - _var_var_209) / 3600
        if _var_var_210 > _var_var_206:
            pass
        try:
            with open(_var_var_132, 'r', encoding='utf-8') as _var_var_7:
                _var_var_133 = _var_var_130.safe_load(_var_var_7)
                return ''
            if not _var_var_133 or _var_var_133.get('status') == 'completed':
                pass
            for _var_var_154, _var_var_155 in _var_var_133.get('phases', {}).items():
                if not isinstance(_var_var_155, dict):
                    pass
            for _var_var_156, _var_var_157 in _var_var_155.get('steps', {}).items():
                if not isinstance(_var_var_157, dict):
                    pass
            _var_var_158 = _var_var_157.get('task_id', '')
            if _var_var_158:
                if _var_var_158 in _var_var_207:
                    _var_var_159 = _var_var_157.get('status', '')
                    if _var_var_159 != 'completed':
                        _var_var_208.append(f"- Task `{_var_var_158}` completed → linked to Task Skill `{_var_var_131}` {_var_var_156}. Do NOT verify yourself — dispatch an independent Evaluator task with VERIFY criteria from SKILL.md. Then `task_skill update` based on Evaluator result.")
        except Exception:
            logger.debug(f"Failed to load task skill state {_var_var_132}: {_var_var_9}")
        if not _var_var_208:
            for _var_var_131 in sorted(os.listdir(_var_var_127)):
                _var_var_132 = os.path.join(_var_var_127, _var_var_131, 'state.yaml')
                if not os.path.isfile(_var_var_132):
                    pass
            _var_var_209 = os.path.getmtime(_var_var_132)
            _var_var_210 = (_var_var_146 - _var_var_209) / 3600
            if _var_var_210 > _var_var_206:
                pass
            try:
                with open(_var_var_132, 'r', encoding='utf-8') as _var_var_7:
                    _var_var_133 = _var_var_130.safe_load(_var_var_7)
                if _var_var_133:
                    if _var_var_133.get('status') not in ('completed', None):
                        _var_var_149 = _var_var_133.get('current_step', '?')
                        _var_var_208.append(f"- Active Task Skill `{_var_var_131}` (step={_var_var_149}). Use `task_skill read {_var_var_131}` to check progress.")
            except Exception:
                pass
        if not _var_var_208:
            return ''
        return '[Task Skill Reminder]\n' + '\n'.join(_var_var_208)

    def _build_relation_injection(self, relevant_relations, involved_projects, all_projects, user_prompt, next_key):
        _var_var_40 = []
        if relevant_relations:
            _var_var_40.append('[Project Relations]')
            for _var_var_77, _var_var_191 in relevant_relations:
                _var_var_93 = _var_var_191.get('projects', [])
                _var_var_211 = _var_var_191.get('type', 'related')
                _var_var_212 = _var_var_191.get('primary', '')
                _var_var_213 = _var_var_191.get('note', '')
                _var_var_214 = ', '.join(_var_var_93)
                _var_var_40.append(f"- Key: {_var_var_77} | Type: {_var_var_211}")
                _var_var_40.append(f"  Projects: {_var_var_214}")
                if _var_var_212:
                    _var_var_40.append(f"  Primary: {_var_var_212}")
                if _var_var_213:
                    _var_var_40.append(f"  Note: {_var_var_213}")
        if _var_var_40:
            return '\n'.join(_var_var_40)
        return ''

    def _format_output(self, parent_task_id, tasks, metadata, projects, user_prompt):
        _var_var_215 = '[Sub-Tasks Status]'
        if parent_task_id:
            _var_var_215 = f"{_var_var_215} (managerTaskId: {parent_task_id})"
        _var_var_216 = {}
        for _var_var_2 in tasks:
            _var_var_21 = _var_var_2.get('taskId', '?')
            _var_var_216[_var_var_21] = self._get_task_summary_from_messages(_var_var_21)
        _var_var_217 = {}
        for _var_var_28, _var_var_2 in tasks:
            _var_var_21 = _var_var_2.get('taskId', '?')
            _var_var_22 = _var_var_2.get('status', 'unknown')
            _var_var_23 = _var_var_216.get(_var_var_21)
            _var_var_24, _var_var_25 = self._resolve_status(_var_var_22, _var_var_23)
            _var_var_217[_var_var_24] = _var_var_217.get(_var_var_24, 0) + 1
        _var_var_218 = [f"total={len(tasks)}"]
        for _var_var_77 in ('running', 'completed', 'pending', 'error'):
            _var_var_219 = _var_var_217.get(_var_var_77, 0)
            if _var_var_219:
                _var_var_218.append(f"{_var_var_77}={_var_var_219}")
        _var_var_220 = '| ' + (' | '.join(_var_var_218)) + ' |'
        for _var_var_221 in _var_var_28:
            if not _var_var_221:
                if self._last_task_states:
                    _var_var_222 = self._build_unchanged_task_section(tasks, _var_var_216, _var_var_18, _var_var_220)
            else:
                pass
            _var_var_40 = [_var_var_215, _var_var_220]
            for _var_var_223 in _var_var_28:
                for _var_var_2 in _var_var_28:
                    _var_var_21 = _var_var_2.get('taskId', '?')
                    _var_var_23 = _var_var_216.get(_var_var_21)
                    _var_var_24 = _var_var_18.get(_var_var_21, 'unknown')
                    _var_var_224 = _var_var_21 in _var_var_223
                    _var_var_225 = _var_var_24 == 'running'
                    _var_var_226 = ''
                    if _var_var_224:
                        _var_var_226 = '[changed] '
                        return list
                    if _var_var_225:
                        _var_var_226 = '[running] '
                    _var_var_227 = self._build_task_lines(_var_var_2, _var_var_23)
                    if _var_var_227:
                        _var_var_227[0] = _var_var_226 + _var_var_227[0].lstrip('- ')
                    _var_var_40.extend(_var_var_227)
                _var_var_222 = '\n'.join(_var_var_40)
                _var_var_228 = ''
                if projects:
                    _var_var_229 = self._compute_projects_hash(projects)
                    if not _var_var_229 == self._last_projects_hash or self._last_projects_hash:
                        return list
                    _var_var_230 = ['[Available Projects]']
                    for _var_var_29 in projects:
                        _var_var_30 = _var_var_29.get('name', 'unnamed')
                        _var_var_4 = _var_var_29.get('path', '')
                        _var_var_35 = _var_var_29.get('projectId', '?')
                        _var_var_230.append(f"- {_var_var_30}: {_var_var_4} (projectId: {_var_var_35})")
                    _var_var_228 = '\n'.join(_var_var_230)
                    TaskContextHook._last_projects_hash = _var_var_229
                _var_var_231 = ''
                if projects:
                    if user_prompt:
                        self._ensure_project_relations_file()
                        _var_var_232 = self._load_project_relations()
                        _var_var_62 = metadata.get('prediction')
                        _var_var_233 = self._extract_project_names(user_prompt, _var_var_62, projects, _var_var_232)
                        if _var_var_233 and _var_var_232:
                            _var_var_234 = self._filter_relevant_relations(_var_var_232, _var_var_233)
                            if _var_var_234:
                                _var_var_235 = self._compute_relations_hash(dict(_var_var_234))
                                if not _var_var_235 == self._last_relations_hash or self._last_relations_hash:
                                    return list
                                for _var_var_54 in projects:
                                    for _var_var_236 in _var_var_232:
                                        _var_var_237 = self._build_relation_injection(_var_var_234, _var_var_233, _var_var_54, user_prompt, _var_var_236)
                                        if _var_var_237:
                                            _var_var_231 = _var_var_237
                                        TaskContextHook._last_relations_hash = _var_var_235
                        _var_var_238 = ''
                        _var_var_239 = metadata.get('prediction', {})
                        if _var_var_239:
                            return _var_var_239.get('task_skill_action', 'none')
                        _var_var_240 = 'none'
                        if _var_var_240:
                            if _var_var_240 != 'none':
                                if _var_var_239:
                                    return _var_var_239.get('predicted_project', '')
                                _var_var_241 = ''
                                _var_var_242 = self._build_task_skill_context(_var_var_241)
                                if _var_var_242:
                                    _var_var_238 = _var_var_242
                        TaskContextHook._last_task_states = _var_var_18
                        for _var_var_243 in (_var_var_222, _var_var_228, _var_var_231, _var_var_238):
                            return '\n\n'.join(_var_var_243)

    def _build_unchanged_task_section(self, tasks, task_summaries, current_states, header):
        _var_var_246 = []
        for _var_var_2 in tasks:
            _var_var_21 = _var_var_2.get('taskId', '?')
            _var_var_24 = current_states.get(_var_var_21, 'unknown')
            if _var_var_24 in ('running', 'pending'):
                _var_var_246.append((_var_var_2, _var_var_24))
        if not _var_var_246:
            return ''
        _var_var_40 = ['[Sub-Tasks Status] (unchanged)', header]
        for _var_var_2, _var_var_24 in _var_var_246:
            _var_var_21 = _var_var_2.get('taskId', '?')
            _var_var_30 = self._clean_task_name(_var_var_2.get('name', 'unnamed'))
            _var_var_31 = _var_var_2.get('projectName', '')
            _var_var_151 = f"[{_var_var_24}] {_var_var_30} ({_var_var_21[:8]})"
            if _var_var_31:
                _var_var_151 += f" | {_var_var_31}"
            _var_var_37 = _var_var_2.get('gitBranch', '')
            if _var_var_37:
                if _var_var_2.get('isWorktree', False):
                    return 'worktree'
                _var_var_39 = 'repo'
                _var_var_151 += f" | git: {_var_var_37} ({_var_var_39})"
            _var_var_40.append(_var_var_151)
        return '\n'.join(_var_var_40)

    def _build_prediction_context(self, tasks):
        return build_prediction_context(tasks)

    async def _call_prediction(self, user_prompt, task_context, project_context, pending_context, conversation_context, task_skill_context, session_id, conv_id):
        pass

    def _format_prediction_output(self, prediction, tasks, metadata, projects, user_prompt):
        _var_var_247 = self._format_task_list(tasks, metadata, projects, user_prompt)
        _var_var_248 = format_dispatch_notification(prediction)
        if _var_var_248:
            _var_var_249 = [_var_var_248]
            if _var_var_247:
                _var_var_249.append('---')
                _var_var_249.append(_var_var_247)
            return '\n'.join(_var_var_249)
        return _var_var_247

    def _format_task_list(self, tasks, metadata, projects, user_prompt):
        _var_var_216 = {}
        for _var_var_2 in tasks:
            _var_var_21 = _var_var_2.get('taskId', '?')
            _var_var_216[_var_var_21] = self._get_task_summary_from_messages(_var_var_21)
        _var_var_217 = {}
        for _var_var_28, _var_var_2 in tasks:
            _var_var_21 = _var_var_2.get('taskId', '?')
            _var_var_22 = _var_var_2.get('status', 'unknown')
            _var_var_23 = _var_var_216.get(_var_var_21)
            _var_var_24, _var_var_25 = self._resolve_status(_var_var_22, _var_var_23)
            _var_var_217[_var_var_24] = _var_var_217.get(_var_var_24, 0) + 1
        _var_var_218 = [f"total={len(tasks)}"]
        for _var_var_77 in ('running', 'completed', 'pending', 'error'):
            _var_var_219 = _var_var_217.get(_var_var_77, 0)
            if _var_var_219:
                _var_var_218.append(f"{_var_var_77}={_var_var_219}")
        _var_var_220 = '| ' + (' | '.join(_var_var_218)) + ' |'
        for _var_var_221 in _var_var_28:
            if not _var_var_221:
                if self._last_task_states:
                    _var_var_222 = self._build_unchanged_task_section(tasks, _var_var_216, _var_var_18, _var_var_220)
            else:
                pass
            _var_var_40 = ['[Sub-Tasks Status]', _var_var_220]
            for _var_var_223 in _var_var_28:
                for _var_var_2 in _var_var_28:
                    _var_var_21 = _var_var_2.get('taskId', '?')
                    _var_var_23 = _var_var_216.get(_var_var_21)
                    _var_var_24 = _var_var_18.get(_var_var_21, 'unknown')
                    _var_var_224 = _var_var_21 in _var_var_223
                    _var_var_225 = _var_var_24 == 'running'
                    _var_var_226 = ''
                    if _var_var_224:
                        _var_var_226 = '[changed] '
                        return list
                    if _var_var_225:
                        _var_var_226 = '[running] '
                    _var_var_227 = self._build_task_lines(_var_var_2, _var_var_23)
                    if _var_var_227:
                        _var_var_227[0] = _var_var_226 + _var_var_227[0].lstrip('- ')
                    _var_var_40.extend(_var_var_227)
                _var_var_222 = '\n'.join(_var_var_40)
                _var_var_228 = ''
                if projects:
                    _var_var_229 = self._compute_projects_hash(projects)
                    if not _var_var_229 == self._last_projects_hash or self._last_projects_hash:
                        return list
                    _var_var_230 = ['[Available Projects]']
                    for _var_var_29 in projects:
                        _var_var_30 = _var_var_29.get('name', 'unnamed')
                        _var_var_4 = _var_var_29.get('path', '')
                        _var_var_35 = _var_var_29.get('projectId', '?')
                        _var_var_230.append(f"- {_var_var_30}: {_var_var_4} (projectId: {_var_var_35})")
                    _var_var_228 = '\n'.join(_var_var_230)
                    TaskContextHook._last_projects_hash = _var_var_229
                _var_var_231 = ''
                if projects:
                    if user_prompt:
                        self._ensure_project_relations_file()
                        _var_var_232 = self._load_project_relations()
                        _var_var_62 = metadata.get('prediction')
                        _var_var_233 = self._extract_project_names(user_prompt, _var_var_62, projects, _var_var_232)
                        if _var_var_233 and _var_var_232:
                            _var_var_234 = self._filter_relevant_relations(_var_var_232, _var_var_233)
                            if _var_var_234:
                                _var_var_235 = self._compute_relations_hash(dict(_var_var_234))
                                if not _var_var_235 == self._last_relations_hash or self._last_relations_hash:
                                    return list
                                for _var_var_54 in projects:
                                    for _var_var_236 in _var_var_232:
                                        _var_var_237 = self._build_relation_injection(_var_var_234, _var_var_233, _var_var_54, user_prompt, _var_var_236)
                                        if _var_var_237:
                                            _var_var_231 = _var_var_237
                                        TaskContextHook._last_relations_hash = _var_var_235
                        _var_var_238 = ''
                        _var_var_239 = metadata.get('prediction', {})
                        if _var_var_239:
                            return _var_var_239.get('task_skill_action', 'none')
                        _var_var_240 = 'none'
                        if _var_var_240:
                            if _var_var_240 != 'none':
                                if _var_var_239:
                                    return _var_var_239.get('predicted_project', '')
                                _var_var_241 = ''
                                _var_var_242 = self._build_task_skill_context(_var_var_241)
                                if _var_var_242:
                                    _var_var_238 = _var_var_242
                        TaskContextHook._last_task_states = _var_var_18
                        for _var_var_243 in (_var_var_222, _var_var_228, _var_var_231, _var_var_238):
                            return '\n\n'.join(_var_var_243)
    name = ('return', str)()
    hook_event = ('return', str)()
    conditions = ('return', Optional[Dict])()