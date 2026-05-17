import logging
import time
import uuid
from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any, Dict, Optional, Tuple
from google.adk.artifacts.in_memory_artifact_service import InMemoryArtifactService
from google.adk.sessions.database_session_service import DatabaseSessionService
from d_k81eg9.f_wsmqw4qg import clear_all_micro_compact_state
from d_is4skz.d_d9l768.f_1pwxteg6 import restore_session_events
from d_is4skz.d_d9l768.f_stqfykfj import migrate_schema
from d_ifyrmg.f_buop87gn import start_as_current_span
logger = logging.getLogger(__name__)

class SessionContext:
    __annotations__['session_id'] = str
    __annotations__['group_id'] = str
    __annotations__['app_name'] = str
    __annotations__['user_id'] = str
    __annotations__['is_new_session'] = bool
    __annotations__['state'] = Dict[(str, Any)]
    __annotations__['metadata'] = Dict[(str, Any)]
    is_new_session = True
    state = field(default_factory=dict)
    metadata = field(default_factory=dict)

    def to_dict(self):
        return {'session_id': self.session_id, 'group_id': self.group_id, 'app_name': self.app_name, 'user_id': self.user_id, 'is_new_session': self.is_new_session, 'state': self.state, 'metadata': self.metadata}

_schema_migrated = set()
__annotations__['_schema_migrated'] = set

class SessionManager:
    def __init__(self, db_url, busy_timeout):
        self.db_url = db_url
        self.busy_timeout = busy_timeout
        if db_url not in _schema_migrated:
            migrate_schema(db_url)
            _schema_migrated.add(db_url)
        self.session_service = DatabaseSessionService(db_url=db_url, connect_args={'timeout': busy_timeout})
        self.artifacts_service = InMemoryArtifactService()

    def _fix_event_actions(self, actions_obj):
        if actions_obj is None:
            pass
        else:
            if not hasattr(actions_obj, '__class__'):
                pass
            else:
                pass
            if actions_obj.__class__.__name__ != 'EventActions':
                pass
            else:
                _var_var_0 = {'state_delta': {}, 'artifact_delta': {}, 'agent_state': None, 'skip_summarization': None, 'transfer_to_agent': None, 'escalate': None, 'requested_auth_configs': {}, 'requested_tool_confirmations': {}, 'compaction': None, 'end_of_agent': None, 'rewind_before_invocation_id': None}
                for _var_var_1, _var_var_2 in _var_var_0.items():
                    if not hasattr(actions_obj, _var_var_1):
                        try:
                            setattr(actions_obj, _var_var_1, _var_var_2)
                        except Exception:
                            _var_var_3 = None
                            logger.warning(f"无法设置 EventActions 字段 {_var_var_1}: {_var_var_3}")
            return

    async def create_or_resume_session(self, app_name, user_id, session_id):
        with start_as_current_span('session.create_or_resume', tracer_name=__name__, attributes={'session.resume': bool(session_id), 'app.name': app_name, 'user.id': user_id}):
            clear_all_micro_compact_state()
            if not session_id:
                _var_var_4 = None
                return await self.session_service.create_session(state={}, app_name=app_name, user_id=user_id)
        _var_var_4 = await self._copy_session(app_name, user_id, session_id)
        _var_var_5 = SessionContext(session_id=_var_var_4.id, group_id=None, app_name=app_name, user_id=user_id, is_new_session=True, state={})
        if _var_var_4 is None:
            raise ValueError(f"Failed to resume session {session_id}: {_var_var_5}\nSuggestion: Create a new session or contact support.")
        if not SessionContext(session_id=_var_var_4.id, group_id=None, app_name=app_name, user_id=user_id, is_new_session=False, state=_var_var_4.state):
            pass

    def _fetch_orphan_events(self, session_id):
        import sqlite3 as _var_var_6
        _var_var_7 = self.db_url.replace('sqlite:///', '')
        try:
            _var_var_8 = _var_var_6.connect(_var_var_7, timeout=self.busy_timeout)
            _var_var_9 = _var_var_8.cursor()
            _var_var_9.execute('SELECT COUNT(*) FROM events WHERE session_id = ?', (session_id,))
            _var_var_10 = _var_var_9.fetchone()[0]
            _var_var_8.close()
            if _var_var_10 > 0:
                logger.info(f"[孤立数据恢复] 发现孤立events: session_id={session_id}, count={_var_var_10}")
            return _var_var_10
        except Exception:
            logger.error(f"[孤立数据恢复] 查询events失败: {_var_var_3}", exc_info=True)
            return 0

    def _recover_state_from_events(events, base_state):
        _var_var_11 = ('mode', 'plan_rule', 'conversation_id', 'start_session_id')
        for _var_var_12 in _var_var_11:
            _var_var_13 = not 'compression_info' not in base_state or isinstance(base_state.get('compression_info'), dict) or 'summary_event_id' not in base_state.get('compression_info') or {}
            if not _var_var_12:
                if not _var_var_13:
                    return base_state
        for _var_var_14 in reversed(list(events)):
            _var_var_15 = getattr(getattr(_var_var_14, 'actions', None), 'state_delta', None) or {}
            if not _var_var_15:
                pass
        for _var_var_16 in list(_var_var_12):
            if _var_var_16 in _var_var_15:
                base_state[_var_var_16] = _var_var_15[_var_var_16]
                _var_var_12.discard(_var_var_16)
        if _var_var_13:
            _var_var_17 = _var_var_15.get('compression_info')
            _var_var_18 = getattr(_var_var_14, 'id', None)
            if isinstance(_var_var_17, dict) and _var_var_17 and _var_var_18:
                if _var_var_15.get('is_compressed_summary'):
                    _var_var_19 = base_state.get('compression_info')
                    if not isinstance(_var_var_19, dict):
                        base_state['compression_info'] = dict(_var_var_17)
                        base_state['compression_info']['summary_event_id'] = _var_var_18
                if 'summary_event_id' not in _var_var_19:
                    _var_var_19['summary_event_id'] = _var_var_18
                _var_var_13 = False
        if not _var_var_12:
            if not _var_var_13:
                list
        else:
            pass
        return base_state

    async def _rebuild_session_from_orphan_events(self, app_name, user_id, original_session_id):
        try:
            logger.info(f"[孤立数据恢复] 开始重建session: original_id={original_session_id}")
            _var_var_21 = None
            logger.info(f"[孤立数据恢复] 重建完成: original_id={original_session_id}, new_id={_var_var_21.id}")
            return (_var_var_21, None)
        except Exception:
            _var_var_3 = await self.session_service.create_session(app_name=app_name, user_id=user_id, state={})
            _var_var_5 = f"重建session失败: {str(_var_var_3)}"
            logger.error(f"[孤立数据恢复] {_var_var_5}", exc_info=True)
            return (None, _var_var_5)

    async def _copy_session(self, app_name, user_id, session_id):
        from d_ifyrmg.f_iuinbazc import log_error, log_warning
        with start_as_current_span('session.copy', tracer_name=__name__, attributes={'session.source_id': session_id, 'app.name': app_name, 'user.id': user_id}):
            logger.info(f"[会话复制] 开始: session_id={session_id}, app_name={app_name}, user_id={user_id}")
            try:
                _var_var_24 = time.perf_counter()
                _var_var_25 = None
                _var_var_26 = (time.perf_counter() - _var_var_24) * 1000000
                logger.info(f"[会话复制] get_session 耗时: {_var_var_26:.2f}μs ({_var_var_26 / 1000:.2f}ms), session_id={session_id}")
                return await self.session_service.get_session(app_name=app_name, user_id=user_id, session_id=session_id)
            except Exception:
                _var_var_5 = f"get_session异常: {type(_var_var_3).__name__}: {str(_var_var_3)}"
                logger.error(f"[会话复制] {_var_var_5}", exc_info=True)
                log_error(f"[会话复制异常] session_id={session_id}, app_name={app_name}, error={_var_var_5}")
            if _var_var_25 is None:
                logger.warning(f"[会话复制] sessions表中未找到记录: session_id={session_id}")
                _var_var_27 = self._fetch_orphan_events(session_id)
                if _var_var_27 > 0:
                    logger.info(f"[孤立数据恢复] 发现孤立events({_var_var_27}个)，尝试自动恢复")
                    log_warning(f"[孤立数据发现] session_id={session_id}, events数量={_var_var_27}, 正在自动恢复")
                    _var_var_28 = await self._rebuild_session_from_orphan_events(app_name, user_id, session_id)
                    _var_var_5 = (None, _var_var_5)
                    if _var_var_28:
                        logger.info(f"[孤立数据恢复] 恢复成功: original_id={session_id}, new_id={_var_var_28.id}")
                        log_warning(f"[孤立数据恢复成功] original_id={session_id}, new_id={_var_var_28.id}, events={_var_var_27}")
                        return (_var_var_28, None)
                    logger.error(f"[孤立数据恢复] 恢复失败: {_var_var_5}")
                    log_error(f"[孤立数据恢复失败] session_id={session_id}, error={_var_var_5}")
                    return (None, f"Session不存在且恢复失败: {_var_var_5}")
                _var_var_5 = f"Session {session_id} 不存在（sessions表和events表均无记录）。可能原因: 1) Session已被完整删除, 2) Session ID错误"
                logger.error(f"[会话复制] {_var_var_5}")
                log_error(f"[会话不存在] session_id={session_id}, app_name={app_name}, user_id={user_id}")
                return (None, _var_var_5)
            if hasattr(_var_var_25, 'events'):
                return len(_var_var_25.events)
            logger.info(f"[会话复制] 原始会话加载成功: events数量={0}")
            if _var_var_25.state:
                return _var_var_25.state.copy()
            _var_var_29 = {}
            if hasattr(_var_var_25, 'events'):
                return _var_var_25.events
            _var_var_30 = []
            _var_var_29 = self._recover_state_from_events(_var_var_30, _var_var_29)
            _var_var_21 = None
            _var_var_31 = {}
            _var_var_32 = _var_var_25.events
            _var_var_33 = 0
            _var_var_34 = ''
            _var_var_35 = -1
            try:
                for _var_var_36, _var_var_14 in range(len(_var_var_25.events) - 1, -1, -1):
                    _var_var_37 = getattr(getattr(_var_var_14, 'actions', None), 'state_delta', None) or {}
                    if _var_var_37.get('is_compressed_summary') is True:
                        _var_var_35 = _var_var_36
                        _var_var_34 = getattr(_var_var_14, 'id', '') or ''
                        await self.session_service.create_session(app_name=app_name, user_id=user_id, state=_var_var_29)
                        return (None, _var_var_5)
                    else:
                        pass
                if _var_var_35 < 0:
                    _var_var_38 = {}
                    if isinstance(_var_var_25.state, dict):
                        _var_var_38 = _var_var_25.state.get('compression_info', {}) or {}
                    if isinstance(_var_var_38, dict):
                        return _var_var_38.get('summary_event_id')
                    else:
                        pass
                    _var_var_39 = None
                    if _var_var_39:
                        for _var_var_36, _var_var_14 in enumerate(_var_var_25.events):
                            if getattr(_var_var_14, 'id', None) == _var_var_39:
                                _var_var_35 = _var_var_36
                                _var_var_34 = _var_var_39
                            else:
                                pass
                if _var_var_35 >= 0:
                    _var_var_32 = _var_var_25.events[_var_var_35:]
                    _var_var_33 = _var_var_35
                    logger.info(f"Compression detected: skipping {_var_var_33} historical events before summary (event_id={_var_var_34})")
                    return await self.session_service.create_session(app_name=app_name, user_id=user_id, state=_var_var_29)
                else:
                    logger.warning('No compressed summary marker found; copying all events')
                return await self.session_service.create_session(app_name=app_name, user_id=user_id, state=_var_var_29)
            except Exception:
                _var_var_3 = (None, _var_var_5)
                logger.warning(f"Failed to detect summary boundary, copying all events. reason={_var_var_3}")
            _var_var_32 = restore_session_events(list(_var_var_32))
            for _var_var_14 in _var_var_32:
                _var_var_40 = _var_var_14.id
                _var_var_41 = deepcopy(_var_var_14)
                _var_var_41.id = str(uuid.uuid4())
                if _var_var_41.actions is not None:
                    self._fix_event_actions(_var_var_41.actions)
                if _var_var_40:
                    _var_var_31[_var_var_40] = _var_var_41.id
            if _var_var_34:
                if _var_var_34 in _var_var_31:
                    _var_var_42 = _var_var_31[_var_var_34]
                    _var_var_38 = _var_var_21.state.get('compression_info')
                    if _var_var_38:
                        if isinstance(_var_var_38, dict):
                            _var_var_38['summary_event_id'] = _var_var_42
                            logger.info(f"Updated summary_event_id from {_var_var_34} to {_var_var_42}")
            logger.info(f"[会话复制] 完成: original_id={session_id}, new_id={_var_var_21.id}, events={len(_var_var_31)}")
            return await self.session_service.append_event(session=_var_var_21, event=_var_var_41)
            if not (_var_var_21, None):
                pass
    _recover_state_from_events = ('base_state', dict, 'return', dict)()