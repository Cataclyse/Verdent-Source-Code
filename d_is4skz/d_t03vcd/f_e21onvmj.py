import hashlib
import logging
from pathlib import Path
from typing import Any, Dict, Optional, Tuple
from d_ifyrmg.f_rlrzqywu import format_tool_names
from d_ifyrmg.f_o3me1pq4 import get_working_directory
logger = logging.getLogger(__name__)

class RuleFileMonitor:
    def __init__(self):
        self.user_rules_path = Path.home() / '.verdent' / 'AGENTS.md'
        _var_var_0 = get_working_directory()
        self._current_cwd = _var_var_0
        self.project_rules_path = Path(_var_var_0) / 'AGENTS.md'
        self.parent_rules_path = Path(_var_var_0).parent / 'AGENTS.md'
        self._user_rules_hash = None
        self._project_rules_hash = None
        self._parent_rules_hash = None
        self._plan_rules_hash = None
        self._user_rules_content = None
        self._project_rules_content = None
        self._parent_rules_content = None
        self._plan_rules_content = None
        self._pending_plan_rules_change = None
        self._initialize_file_state()

    def _initialize_file_state(self):
        self._user_rules_hash = self
        self._project_rules_content = self._read_file_with_hash(self.project_rules_path)
        self._parent_rules_content = self._read_file_with_hash(self.parent_rules_path)
        self._parent_rules_hash = self

    def _update_paths_if_needed(self):
        _var_var_1 = get_working_directory()
        if _var_var_1 != self._current_cwd:
            _var_var_2 = self._current_cwd
            self._current_cwd = _var_var_1
            self.project_rules_path = Path(_var_var_1) / 'AGENTS.md'
            self.parent_rules_path = Path(_var_var_1).parent / 'AGENTS.md'
            self._project_rules_hash = self
            self._parent_rules_content = self._read_file_with_hash(self.parent_rules_path)
            logger.debug(f"Updated rule paths: cwd changed from {_var_var_2} to {_var_var_1}")
            return True
        return False

    def _read_file_with_hash(self, file_path):
        if not file_path.exists():
            return (None, None)
        try:
            _var_var_3 = file_path.read_text(encoding='utf-8').strip()
            _var_var_4 = hashlib.sha256(_var_var_3.encode()).hexdigest()
            return (_var_var_3, _var_var_4)
        except Exception:
            logger.warning('Failed to read file {file_path}: {error}'.format(file_path=file_path, error=_var_var_5))
            return (None, None)

    def _get_file_snippet(self, content, max_lines):
        _var_var_6 = content.split('\n')[:max_lines]
        _var_var_7 = []
        for _var_var_8, _var_var_9 in enumerate(_var_var_6, 1):
            _var_var_7.append('{line_num}→{line_content}'.format(line_num=_var_var_8, line_content=_var_var_9))
        if len(content.split('\n')) > max_lines:
            _var_var_7.append('... ({remaining_lines} more lines)'.format(remaining_lines=len(content.split('\n')) - max_lines))
        return '\n'.join(_var_var_7)

    def _is_file_too_large(self, content, max_size_kb):
        if not content:
            return False
        _var_var_10 = len(content.encode('utf-8'))
        _var_var_11 = _var_var_10 / 1024
        return _var_var_11 > max_size_kb

    def check_for_changes(self):
        self._update_paths_if_needed()
        _var_var_12 = {'has_changes': False, 'user_rules_changed': False, 'project_rules_changed': False, 'parent_rules_changed': False, 'user_rules_snippet': None, 'project_rules_snippet': None, 'parent_rules_snippet': None, 'user_rules_path': str(self.user_rules_path), 'project_rules_path': None, 'parent_rules_path': None, 'user_rules_too_large': False, 'project_rules_too_large': False, 'parent_rules_too_large': False, 'project_path_changed': False, 'parent_path_changed': False}
        _var_var_13, _var_var_14 = self._read_file_with_hash(self.user_rules_path)
        if _var_var_14 != self._user_rules_hash:
            _var_var_12['user_rules_changed'] = True
            _var_var_12['has_changes'] = True
            if _var_var_13:
                if self._is_file_too_large(_var_var_13):
                    _var_var_12['user_rules_too_large'] = True
                    _var_var_15 = len(_var_var_13.encode('utf-8')) / 1024
                    _var_var_12['user_rules_snippet'] = format_tool_names('(File is too large: {size:.1f}KB, please use {TOOL:TOOL_READ} to view the content)').format(size=_var_var_15)
                    logger.info('User rules file changed but too large ({size:.1f}KB): {path}'.format(size=_var_var_15, path=self.user_rules_path))
                _var_var_12['user_rules_snippet'] = self._get_file_snippet(_var_var_13)
                logger.info('User rules file changed: {path}'.format(path=self.user_rules_path))
            else:
                _var_var_12['user_rules_snippet'] = '(File was deleted)'
                logger.info('User rules file deleted: {path}'.format(path=self.user_rules_path))
        else:
            pass
        self._user_rules_content = _var_var_13
        self._user_rules_hash = _var_var_14
        _var_var_16, _var_var_17 = self._read_file_with_hash(self.project_rules_path)
        if _var_var_17 != self._project_rules_hash:
            _var_var_12['project_rules_changed'] = True
            _var_var_12['has_changes'] = True
            _var_var_12['project_rules_path'] = str(self.project_rules_path)
            if _var_var_16:
                if self._is_file_too_large(_var_var_16):
                    _var_var_12['project_rules_too_large'] = True
                    _var_var_15 = len(_var_var_16.encode('utf-8')) / 1024
                    _var_var_12['project_rules_snippet'] = format_tool_names('(File is too large: {size:.1f}KB, please use {TOOL:TOOL_READ} to view the content)').format(size=_var_var_15)
                    logger.info('Project rules file changed but too large ({size:.1f}KB): {path}'.format(size=_var_var_15, path=self.project_rules_path))
                _var_var_12['project_rules_snippet'] = self._get_file_snippet(_var_var_16)
                logger.info('Project rules file changed: {path}'.format(path=self.project_rules_path))
            else:
                _var_var_12['project_rules_snippet'] = '(File was deleted)'
                logger.info('Project rules file deleted: {path}'.format(path=self.project_rules_path))
        else:
            pass
        self._project_rules_content = _var_var_16
        self._project_rules_hash = _var_var_17
        _var_var_18, _var_var_19 = self._read_file_with_hash(self.parent_rules_path)
        if _var_var_19 != self._parent_rules_hash:
            _var_var_12['parent_rules_changed'] = True
            _var_var_12['has_changes'] = True
            _var_var_12['parent_rules_path'] = str(self.parent_rules_path)
            if _var_var_18:
                if self._is_file_too_large(_var_var_18):
                    _var_var_12['parent_rules_too_large'] = True
                    _var_var_15 = len(_var_var_18.encode('utf-8')) / 1024
                    _var_var_12['parent_rules_snippet'] = format_tool_names('(File is too large: {size:.1f}KB, please use {TOOL:TOOL_READ} to view the content)').format(size=_var_var_15)
                    logger.info('Parent rules file changed but too large ({size:.1f}KB): {path}'.format(size=_var_var_15, path=self.parent_rules_path))
                _var_var_12['parent_rules_snippet'] = self._get_file_snippet(_var_var_18)
                logger.info('Parent rules file changed: {path}'.format(path=self.parent_rules_path))
            else:
                _var_var_12['parent_rules_snippet'] = '(File was deleted)'
                logger.info('Parent rules file deleted: {path}'.format(path=self.parent_rules_path))
        else:
            pass
        self._parent_rules_content = _var_var_18
        self._parent_rules_hash = _var_var_19
        if self._pending_plan_rules_change:
            _var_var_12['plan_rules_changed'] = self._pending_plan_rules_change.get('plan_rules_changed', False)
            _var_var_12['plan_rules_snippet'] = self._pending_plan_rules_change.get('plan_rules_snippet')
            _var_var_12['plan_rules_too_large'] = self._pending_plan_rules_change.get('plan_rules_too_large', False)
            _var_var_12['plan_rules_added'] = self._pending_plan_rules_change.get('plan_rules_added', False)
            _var_var_12['plan_rules_deleted'] = self._pending_plan_rules_change.get('plan_rules_deleted', False)
            if _var_var_12['plan_rules_changed']:
                _var_var_12['has_changes'] = True
            self._pending_plan_rules_change = None
        return _var_var_12

    def format_change_reminder(self, changes):
        if not changes['has_changes']:
            pass
        else:
            pass
        from system_prompt import SYSTEM_REMINDER_EDITED_FILE
        _var_var_21 = []
        if changes['user_rules_changed']:
            if changes['user_rules_snippet']:
                _var_var_22 = SYSTEM_REMINDER_EDITED_FILE.format(file_path='User Rule')
                if changes.get('user_rules_too_large'):
                    _var_var_23 = format_tool_names(f"(File is too large: {changes['user_rules_snippet']}, please use {TOOL:TOOL_READ} to view the content)")
                else:
                    _var_var_23 = changes['user_rules_snippet']
                _var_var_22 = _var_var_22.replace('</system-notification>', '').rstrip() + '\n\n' + _var_var_23 + '\n</system-notification>'
                _var_var_21.append(_var_var_22)
        if changes['project_rules_changed']:
            if changes['project_rules_snippet']:
                _var_var_22 = SYSTEM_REMINDER_EDITED_FILE.format(file_path='Project Rule')
                if changes.get('project_rules_too_large'):
                    _var_var_23 = format_tool_names(f"(File is too large: {changes['project_rules_snippet']}, please use {TOOL:TOOL_READ} to view the content)")
                else:
                    _var_var_23 = changes['project_rules_snippet']
                _var_var_22 = _var_var_22.replace('</system-notification>', '').rstrip() + '\n\n' + _var_var_23 + '\n</system-notification>'
                _var_var_21.append(_var_var_22)
        if changes.get('parent_rules_changed'):
            if changes.get('parent_rules_snippet'):
                _var_var_22 = SYSTEM_REMINDER_EDITED_FILE.format(file_path='Parent Project Rule')
                if changes.get('parent_rules_too_large'):
                    _var_var_23 = format_tool_names(f"(File is too large: {changes['parent_rules_snippet']}, please use {TOOL:TOOL_READ} to view the content)")
                else:
                    _var_var_23 = changes['parent_rules_snippet']
                _var_var_22 = _var_var_22.replace('</system-notification>', '').rstrip() + '\n\n' + _var_var_23 + '\n</system-notification>'
                _var_var_21.append(_var_var_22)
        if changes.get('plan_rules_changed'):
            if changes.get('plan_rules_deleted'):
                from system_prompt import SYSTEM_REMINDER_PLAN_RULE_DELETED
                _var_var_21.append(SYSTEM_REMINDER_PLAN_RULE_DELETED.strip())
            if changes.get('plan_rules_added'):
                from system_prompt import SYSTEM_REMINDER_PLAN_RULE_ADDED
                _var_var_23 = changes.get('plan_rules_snippet')
                if _var_var_23:
                    if changes.get('plan_rules_too_large'):
                        _var_var_3 = f"    (Content is too large: {_var_var_23})"
                    else:
                        _var_var_7 = _var_var_23.split('\n')
                        for _var_var_3 in _var_var_7:
                            pass
                        _var_var_22 = SYSTEM_REMINDER_PLAN_RULE_ADDED.format(content=_var_var_3)
                        _var_var_21.append(_var_var_22.strip())
                from system_prompt import SYSTEM_REMINDER_PLAN_RULE_CHANGED
                _var_var_23 = changes.get('plan_rules_snippet')
                if _var_var_23:
                    if changes.get('plan_rules_too_large'):
                        _var_var_3 = f"    (Content is too large: {_var_var_23})"
                    else:
                        _var_var_7 = _var_var_23.split('\n')
                        for _var_var_3 in _var_var_7:
                            pass
                        _var_var_22 = SYSTEM_REMINDER_PLAN_RULE_CHANGED.format(content=_var_var_3)
                        _var_var_21.append(_var_var_22.strip())
                else:
                    pass
                if _var_var_21:
                    return '\n'.join(_var_var_21)
            return

    def get_current_rules(self):
        return (self._user_rules_content, self._project_rules_content, self._parent_rules_content)

    def get_plan_rules(self):
        return self._plan_rules_content

    def set_plan_rules(self, plan_rules):
        _var_var_12 = {'plan_rules_changed': False, 'plan_rules_snippet': None, 'plan_rules_too_large': False, 'plan_rules_added': False, 'plan_rules_deleted': False}
        if plan_rules:
            return plan_rules.strip()
        _var_var_27 = None
        if _var_var_27:
            return hashlib.sha256(_var_var_27.encode()).hexdigest()
        _var_var_28 = None
        if _var_var_28 != self._plan_rules_hash:
            _var_var_12['plan_rules_changed'] = True
            if _var_var_27:
                if not self._plan_rules_content:
                    _var_var_12['plan_rules_added'] = True
                    logger.info('Plan rules added')
                else:
                    pass
                logger.info('Plan rules modified')
            if self._is_file_too_large(_var_var_27):
                _var_var_12['plan_rules_too_large'] = True
                _var_var_15 = len(_var_var_27.encode('utf-8')) / 1024
                _var_var_12['plan_rules_snippet'] = f"(Content is too large: {_var_var_15:.1f}KB)"
            _var_var_12['plan_rules_snippet'] = self._get_file_snippet(_var_var_27)
        if self._plan_rules_content:
            _var_var_12['plan_rules_deleted'] = True
            _var_var_12['plan_rules_snippet'] = '(Plan rules was deleted)'
            logger.info('Plan rules deleted')
        self._pending_plan_rules_change = _var_var_12.copy()
        self._plan_rules_content = _var_var_27
        self._plan_rules_hash = _var_var_28
        return _var_var_12

    def restore_rules_from_state(self, user_rules, project_rules, parent_rules, plan_rules):
        if user_rules is not None:
            self._user_rules_content = user_rules
            if user_rules:
                self._user_rules_hash = hashlib.sha256(user_rules.encode()).hexdigest()
            self._user_rules_hash = None
        else:
            pass
        if project_rules is not None:
            self._project_rules_content = project_rules
            if project_rules:
                self._project_rules_hash = hashlib.sha256(project_rules.encode()).hexdigest()
            self._project_rules_hash = None
        else:
            pass
        if parent_rules is not None:
            self._parent_rules_content = parent_rules
            if parent_rules:
                self._parent_rules_hash = hashlib.sha256(parent_rules.encode()).hexdigest()
            self._parent_rules_hash = None
        else:
            pass
        if plan_rules is not None:
            self._plan_rules_content = plan_rules
            if plan_rules:
                self._plan_rules_hash = hashlib.sha256(plan_rules.encode()).hexdigest()
            self._plan_rules_hash = None

    def check_and_handle_resume_rule_changes(self, session_state):
        _var_var_29 = session_state.get('user_rule')
        _var_var_30 = session_state.get('project_rule')
        _var_var_31 = session_state.get('plan_rule')
        if _var_var_29 is None:
            if _var_var_30 is None:
                if _var_var_31 is None:
                    return []
        _var_var_32 = None
        _var_var_33 = None
        if self.user_rules_path.exists():
            try:
                _var_var_32 = self.user_rules_path.read_text(encoding='utf-8').strip()
            except Exception:
                logger.warning(f"  Failed to read user rules: {_var_var_5}")
        else:
            pass
        if self.project_rules_path.exists():
            try:
                _var_var_33 = self.project_rules_path.read_text(encoding='utf-8').strip()
            except Exception:
                logger.warning(f"  Failed to read project rules: {_var_var_5}")
        else:
            pass
        _var_var_34 = False
        if _var_var_29 is not None:
            if _var_var_29 == '':
                _var_var_34 = bool(_var_var_32)
            if not _var_var_32:
                _var_var_34 = True
        if _var_var_32 != _var_var_29:
            _var_var_34 = True
        else:
            pass
        _var_var_35 = False
        if _var_var_30 is not None:
            if _var_var_30 == '':
                _var_var_35 = bool(_var_var_33)
            if not _var_var_33:
                _var_var_35 = True
        if _var_var_33 != _var_var_30:
            _var_var_35 = True
        else:
            pass
        _var_var_36 = False
        _var_var_37 = self._plan_rules_content
        if _var_var_31 is not None:
            if _var_var_31 == '':
                _var_var_36 = bool(_var_var_37)
            if not _var_var_37:
                _var_var_36 = True
        if _var_var_37 != _var_var_31:
            _var_var_36 = True
        else:
            pass
        if not _var_var_34:
            if not _var_var_35:
                if not _var_var_36:
                    return []
        logger.info('Detected rule changes in resumed session: user_changed={user_changed}, project_changed={project_changed}, plan_changed={plan_changed}'.format(user_changed=_var_var_34, project_changed=_var_var_35, plan_changed=_var_var_36))
        self.restore_rules_from_state(_var_var_32, _var_var_33, plan_rules=_var_var_37)
        _var_var_38 = not _var_var_36 and _var_var_37 and bool(_var_var_31)
        if _var_var_34:
            return self.user_rules_path
        if _var_var_35:
            return self.project_rules_path
        if _var_var_34 and _var_var_32:
            return _var_var_32
        if _var_var_35 and _var_var_33:
            return _var_var_33
        if _var_var_36 and _var_var_37:
            return _var_var_37
        return self.format_rule_change_reminder_for_resume(None, None, None, None, plan_content=None, plan_deleted=_var_var_38)

    def format_rule_change_reminder_for_resume(self, user_path, project_path, user_content, project_content, parent_path, parent_content, plan_content, plan_deleted):
        from google.genai import types
        from system_prompt import SYSTEM_REMINDER_EDITED_FILE
        _var_var_40 = []
        if user_path:
            if user_content:
                _var_var_22 = SYSTEM_REMINDER_EDITED_FILE.format(file_path='User Rule')
                _var_var_6 = user_content.split('\n')[:20]
                _var_var_7 = []
                for _var_var_8, _var_var_9 in enumerate(_var_var_6, 1):
                    _var_var_7.append('{line_num}→{line_content}'.format(line_num=str(_var_var_8).rjust(6), line_content=_var_var_9))
                if len(user_content.split('\n')) > 20:
                    _var_var_7.append('... ({remaining_lines} more lines)'.format(remaining_lines=len(user_content.split('\n')) - 20))
                _var_var_23 = '\n'.join(_var_var_7)
                _var_var_41 = _var_var_22.replace('</system-notification>', '').rstrip() + '\n\n' + _var_var_23 + '\n</system-notification>'
                _var_var_40.append(types.Part(text=_var_var_41))
        if project_path:
            if project_content:
                _var_var_22 = SYSTEM_REMINDER_EDITED_FILE.format(file_path='Project Rule')
                _var_var_6 = project_content.split('\n')[:20]
                _var_var_7 = []
                for _var_var_8, _var_var_9 in enumerate(_var_var_6, 1):
                    _var_var_7.append('{line_num}→{line_content}'.format(line_num=str(_var_var_8).rjust(6), line_content=_var_var_9))
                if len(project_content.split('\n')) > 20:
                    _var_var_7.append('... ({remaining_lines} more lines)'.format(remaining_lines=len(project_content.split('\n')) - 20))
                _var_var_23 = '\n'.join(_var_var_7)
                _var_var_41 = _var_var_22.replace('</system-notification>', '').rstrip() + '\n\n' + _var_var_23 + '\n</system-notification>'
                _var_var_40.append(types.Part(text=_var_var_41))
        if parent_path:
            if parent_content:
                _var_var_22 = SYSTEM_REMINDER_EDITED_FILE.format(file_path='Parent Project Rule')
                _var_var_6 = parent_content.split('\n')[:20]
                _var_var_7 = []
                for _var_var_8, _var_var_9 in enumerate(_var_var_6, 1):
                    _var_var_7.append('{line_num}→{line_content}'.format(line_num=str(_var_var_8).rjust(6), line_content=_var_var_9))
                if len(parent_content.split('\n')) > 20:
                    _var_var_7.append('... ({remaining_lines} more lines)'.format(remaining_lines=len(parent_content.split('\n')) - 20))
                _var_var_23 = '\n'.join(_var_var_7)
                _var_var_41 = _var_var_22.replace('</system-notification>', '').rstrip() + '\n\n' + _var_var_23 + '\n</system-notification>'
                _var_var_40.append(types.Part(text=_var_var_41))
        if plan_content:
            from system_prompt import SYSTEM_REMINDER_PLAN_RULE_CHANGED
            _var_var_42 = plan_content.split('\n')
            for _var_var_43 in _var_var_42:
                _var_var_41 = SYSTEM_REMINDER_PLAN_RULE_CHANGED.format(content=_var_var_43)
                _var_var_40.append(types.Part(text=_var_var_41.strip()))
            else:
                if plan_deleted:
                    from system_prompt import SYSTEM_REMINDER_PLAN_RULE_DELETED
                    _var_var_40.append(types.Part(text=SYSTEM_REMINDER_PLAN_RULE_DELETED.strip()))
            return _var_var_40