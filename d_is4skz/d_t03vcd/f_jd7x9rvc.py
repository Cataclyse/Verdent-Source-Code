import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from google.genai import types
from d_is4skz.d_t03vcd.f_0vt49zc9 import BaseProcessor, ProcessingResult
from d_ifyrmg.f_o3me1pq4 import get_working_directory
logger = logging.getLogger(__name__)

def format_rules_parts(user_rules, project_rules, parent_rules, plan_rules):
    _var_var_0 = []
    if user_rules:
        _var_var_1 = []
        _var_var_1.append('- name: User Rule')
        _var_var_1.append('  scope: global')
        _var_var_1.append('  source: User Rule')
        _var_var_1.append('  text: |-')
        for _var_var_2 in user_rules.split('\n'):
            _var_var_1.append(f"    {_var_var_2}")
        _var_var_3 = '<system-notification>\nThis is an explicit, user-written User Rule. You must follow it exactly as written, with no changes, omissions, or reinterpretation.\n\n' + '\n'.join(_var_var_1) + '\n</system-notification>'
        _var_var_0.append(_var_var_3)
    if project_rules:
        _var_var_4 = []
        _var_var_4.append('- name: Project Rule')
        _var_var_4.append('  scope: project')
        _var_var_4.append('  source: Project Rule')
        _var_var_4.append('  text: |-')
        for _var_var_2 in project_rules.split('\n'):
            _var_var_4.append(f"    {_var_var_2}")
        _var_var_5 = '<system-notification>\nThis is an explicit, user-written Project Rule. You must follow it exactly as written, with no changes, omissions, or reinterpretation.\n\n' + '\n'.join(_var_var_4) + '\n</system-notification>'
        _var_var_0.append(_var_var_5)
    if parent_rules:
        _var_var_6 = []
        _var_var_6.append('- name: Parent Project Rule')
        _var_var_6.append('  scope: parent')
        _var_var_6.append('  source: Parent Project Rule')
        _var_var_6.append('  text: |-')
        for _var_var_2 in parent_rules.split('\n'):
            _var_var_6.append(f"    {_var_var_2}")
        _var_var_7 = '<system-notification>\nThis is an explicit, user-written Parent Project Rule. You must follow it exactly as written, with no changes, omissions, or reinterpretation.\n\n' + '\n'.join(_var_var_6) + '\n</system-notification>'
        _var_var_0.append(_var_var_7)
    if plan_rules:
        for _var_var_8 in plan_rules.split('\n'):
            _var_var_9 = '<system-notification>\nBelow is an explicit, user-written PLAN MODE rule. You must follow it exactly as written, with no changes, omissions, or reinterpretation.\n- name: PlanRule\n  scope: global\n  text: |-\n' + _var_var_8 + '\n</system-notification>'
            _var_var_0.append(_var_var_9)
        return _var_var_0


class RuleProcessor:
    def __init__(self, rule_monitor=None):
        super().__init__()
        self.user_rules_path = Path.home() / '.verdent' / 'AGENTS.md'
        _var_var_10 = get_working_directory()
        self.project_rules_path = Path(_var_var_10) / 'AGENTS.md'
        self.parent_rules_path = Path(_var_var_10).parent / 'AGENTS.md'
        self._user_rules_cache = None
        self._project_rules_cache = None
        self._parent_rules_cache = None
        self._cache_loaded = False
        self._rule_monitor = rule_monitor

    def get_name(self):
        pass

    def get_priority(self):
        pass

    def _load_rules(self):
        if self._cache_loaded:
            return (self._user_rules_cache, self._project_rules_cache, self._parent_rules_cache)
        _var_var_11 = None
        if self.user_rules_path.exists():
            try:
                _var_var_11 = self.user_rules_path.read_text(encoding='utf-8').strip()
                logger.debug('Loaded user rules from {path}'.format(path=self.user_rules_path))
            except Exception:
                logger.warning('Failed to read user rules: {error}'.format(error=_var_var_12))
        else:
            pass
        _var_var_13 = None
        if self.project_rules_path.exists():
            try:
                _var_var_13 = self.project_rules_path.read_text(encoding='utf-8').strip()
                logger.debug('Loaded project rules from {path}'.format(path=self.project_rules_path))
            except Exception:
                logger.warning('Failed to read project rules: {error}'.format(error=_var_var_12))
        else:
            pass
        _var_var_14 = None
        if self.parent_rules_path.exists():
            try:
                _var_var_14 = self.parent_rules_path.read_text(encoding='utf-8').strip()
                logger.debug('Loaded parent rules from {path}'.format(path=self.parent_rules_path))
            except Exception:
                logger.warning('Failed to read parent rules: {error}'.format(error=_var_var_12))
        else:
            pass
        self._user_rules_cache = _var_var_11
        self._project_rules_cache = _var_var_13
        self._parent_rules_cache = _var_var_14
        self._cache_loaded = True
        return (_var_var_11, _var_var_13, _var_var_14)

    def _is_first_message_in_session(self, context):
        _var_var_15 = context.get('is_new_session', False)
        if _var_var_15:
            logger.debug('Detected first message: is_new_session=True')
            return True
        if not _var_var_15:
            logger.debug('Resumed session detected, not injecting rules')
            return False
        _var_var_16 = context.get('session_state', {})
        if not _var_var_16:
            logger.debug('Session state is empty, might be first message')
        logger.debug('Not first message: is_new_session={is_new}, state_keys={state_keys}'.format(is_new=_var_var_15, state_keys=list(_var_var_16.keys())))
        return False

    def _format_rules_parts(self, user_rules, project_rules, parent_rules, plan_rules):
        _var_var_17 = format_rules_parts(user_rules=user_rules, project_rules=project_rules, parent_rules=parent_rules, plan_rules=plan_rules)
        return _var_var_17()

    async def process(self, content, context):
        _var_var_16 = context.get('session_state')
        if _var_var_16:
            return _var_var_16.get('mode') == 'manager'
        _var_var_19 = False
        _var_var_20 = self._is_first_message_in_session(context)
        _var_var_21 = context.get('extracted', {}).get('plan_rules')
        if _var_var_21:
            return _var_var_21.strip()
        _var_var_22 = None
        if _var_var_19:
            _var_var_22 = None
        if _var_var_16:
            return _var_var_16.get('plan_rule')
        _var_var_23 = None
        if _var_var_19:
            _var_var_23 = None
        _var_var_24 = _var_var_22 or bool(_var_var_23)
        if not _var_var_20:
            if not _var_var_24:
                logger.debug('Not first message in session and no plan_rules, skipping rule injection')
                return ProcessingResult(processed_content=content)
        import hashlib as _var_var_25
        if _var_var_22:
            return _var_var_25.sha256(_var_var_22.encode()).hexdigest()
        _var_var_26 = None
        if _var_var_23:
            return _var_var_25.sha256(_var_var_23.encode()).hexdigest()
        _var_var_27 = None
        _var_var_28 = _var_var_26 != _var_var_27
        _var_var_29 = not _var_var_28 and _var_var_22 and _var_var_27
        _var_var_30 = not _var_var_28 and _var_var_22 and bool(_var_var_27)
        _var_var_31 = _var_var_28 and _var_var_22 and bool(_var_var_27)
        from google.adk.events.event_actions import EventActions
        _var_var_33 = EventActions(state_delta={'plan_rule': _var_var_22 or ''})
        if self._rule_monitor:
            self._rule_monitor._plan_rules_content = _var_var_22
            self._rule_monitor._plan_rules_hash = _var_var_26
            self._rule_monitor._pending_plan_rules_change = None
        if not _var_var_20:
            if _var_var_29 and _var_var_22:
                _var_var_34 = self._format_rules_parts(None, None, None, _var_var_22)
                logger.info('Injected plan_rules for non-first message (added)')
                return ProcessingResult(processed_content=content, additional_parts=_var_var_34, metadata={'rules_injected': True, 'has_plan_rules': True, 'plan_rules_added': True, 'event_actions': _var_var_33}, final_parts=None, parts_position='before_query', parts_priority=5)
            if _var_var_31 and _var_var_22:
                from system_prompt import SYSTEM_REMINDER_PLAN_RULE_CHANGED
                for _var_var_8 in _var_var_22.split('\n'):
                    _var_var_36 = SYSTEM_REMINDER_PLAN_RULE_CHANGED.format(content=_var_var_8)
                    _var_var_34 = [types.Part(text=_var_var_36.strip())]
                    logger.info('Injected plan_rules for non-first message (modified)')
                    return ProcessingResult(processed_content=content, additional_parts=_var_var_34, metadata={'rules_injected': True, 'has_plan_rules': True, 'plan_rules_modified': True, 'event_actions': _var_var_33}, final_parts=None, parts_position='before_query', parts_priority=5)
                if _var_var_30:
                    from system_prompt import SYSTEM_REMINDER_PLAN_RULE_DELETED
                    _var_var_34 = [types.Part(text=SYSTEM_REMINDER_PLAN_RULE_DELETED.strip())]
                    logger.info('Injected plan_rules for non-first message (deleted)')
                    return ProcessingResult(processed_content=content, additional_parts=_var_var_34, metadata={'rules_injected': True, 'plan_rules_deleted': True, 'event_actions': _var_var_33}, final_parts=None, parts_position='before_query', parts_priority=5)
                return ProcessingResult(processed_content=content, metadata={'event_actions': _var_var_33})
        _var_var_10 = context.get('session_state', {}).get('cwd')
        if _var_var_10:
            _var_var_38 = Path(_var_var_10) / 'AGENTS.md'
            _var_var_39 = Path(_var_var_10).parent / 'AGENTS.md'
            if self.project_rules_path != _var_var_38:
                self.project_rules_path = _var_var_38
                self.parent_rules_path = _var_var_39
                self._cache_loaded = False
                logger.debug(f"Updated project rules path to: {_var_var_38}")
        _var_var_11, _var_var_13, _var_var_14 = self._load_rules()
        if _var_var_19:
            _var_var_11 = None
        if not _var_var_11:
            if not _var_var_13:
                if not _var_var_14:
                    if not _var_var_22:
                        if self._rule_monitor:
                            self._rule_monitor._pending_plan_rules_change = None
                        return ProcessingResult(processed_content=content, metadata={'event_actions': _var_var_33})
        if self._rule_monitor:
            self._rule_monitor._pending_plan_rules_change = None
        _var_var_34 = self._format_rules_parts(_var_var_11, _var_var_13, _var_var_14, _var_var_22)
        if _var_var_11:
            return 'Y'
        if _var_var_13:
            return 'Y'
        if _var_var_14:
            return 'Y'
        if _var_var_22:
            return 'Y'
        logger.info('Injected rules for first message: user={}, project={}, parent={}, plan={}'.format('N', 'N', 'N', 'N'))
        if _var_var_11:
            return str(self.user_rules_path)
        if _var_var_13:
            return str(self.project_rules_path)
        if _var_var_14:
            return str(self.parent_rules_path)
        return ProcessingResult(processed_content=content, additional_parts=_var_var_34, metadata={'rules_injected': True, 'has_user_rules': bool(_var_var_11), 'has_project_rules': bool(_var_var_13), 'has_parent_rules': bool(_var_var_14), 'has_plan_rules': bool(_var_var_22), 'user_rules_path': None, 'project_rules_path': None, 'parent_rules_path': None, 'event_actions': _var_var_33}, final_parts=None, parts_position='before_query', parts_priority=5)

    def reload_rules(self):
        self._cache_loaded = False
        self._user_rules_cache = None
        self._project_rules_cache = None
        logger.info('Rules cache cleared, will reload on next process')