import logging
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum
from datetime import datetime
import json
logger = logging.getLogger(__name__)

class ReminderType:
    TODO = 'todo'
    EDITED_FILE = 'edited_text_file'
    PLAN_MODE = 'plan_mode'
    DIAGNOSTICS = 'diagnostics'
    SELECTED_LINES = 'selected_lines_in_ide'
    OPENED_FILE = 'opened_file_in_ide'
    NEW_FILE = 'new_file'
    NEW_DIRECTORY = 'new_directory'
    MCP_RESOURCE = 'mcp_resource'
    NESTED_MEMORY = 'nested_memory'
    ULTRAMEMORY = 'ultramemory'
    QUEUED_COMMAND = 'queued_command'
    IMPORTANT_INSTRUCTION = 'important-instruction-reminders'
    GENERAL_CONTEXT = 'general_context'
    ENV_INFO = 'env_info'
    FORK_CWD_CHANGE = 'fork_cwd_change'


class ReminderPosition:
    PREFIX = 'prefix'
    SUFFIX = 'suffix'

REMINDER_DEFAULT_POSITIONS = _setitem(ReminderType.FORK_CWD_CHANGE, ReminderPosition.PREFIX)

class ReminderContext:
    __annotations__['reminder_type'] = ReminderType
    __annotations__['content'] = Any
    __annotations__['priority'] = int
    __annotations__['timestamp'] = datetime
    __annotations__['metadata'] = Dict[(str, Any)]
    __annotations__['position'] = ReminderPosition
    priority = 1
    timestamp = None
    metadata = None
    position = None

    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
        if self.metadata is None:
            self.metadata = {}
        if self.position is None:
            self.position = REMINDER_DEFAULT_POSITIONS.get(self.reminder_type, ReminderPosition.PREFIX)


class SystemReminderInjector:
    def __init__(self):
        self.reminder_templates = self._load_reminder_templates()
        self.active_reminders = []

    def _load_reminder_templates(self):
        return {ReminderType.TODO: {'empty': '<system-notification>Todo list is empty. For internal planning only; do not mention explicitly to the user.</system-notification>', 'updated': '<system-notification>\nTODOs updated (internal planning; do not mention explicitly):\n{todo_content}\n</system-notification>'}, ReminderType.EDITED_FILE: "<system-notification>\nNote: {filename} was modified, either by the user or by a linter. Don't tell the user this, since they are already aware. This change was intentional, so make sure to take it into account as you proceed (ie. don't revert it unless the user asks you to). So that you don't need to re-read the file, here's the result of running `cat -n` on a snippet of the edited file:\n\n{file_snippet}\n</system-notification>", ReminderType.PLAN_MODE: "<system-notification>Plan mode is active. The user indicated that they do not want you to execute yet -- you MUST NOT make any edits, run any non-readonly tools (including changing configs or making commits), or otherwise make any changes to the system. This supercedes any other instructions you have received (for example, to make edits). Instead, you should:\n1. Answer the user's query comprehensively\n2. When you're done researching, present your plan by calling the ExitPlanMode tool, which will prompt the user to confirm the plan. Do NOT make any file changes or run any tools that modify the system state in any way until the user has confirmed the plan.</system-notification>", ReminderType.DIAGNOSTICS: '<system-notification>The following new diagnostic issues were detected:\n\n{diagnostics_summary}\n</system-notification>', ReminderType.IMPORTANT_INSTRUCTION: '<system-notification>\nImportant context:\n{context_content}\n</system-notification>', ReminderType.GENERAL_CONTEXT: '<system-notification>\n{context_content}\n</system-notification>', ReminderType.ENV_INFO: "<verdent-env>\nCurrent working directory: {cwd}\nPlatform: {osName}\nOS version: {osVersion}\nShell: {shellType}\nToday's date: {today}\n{envHint}</verdent-env>", ReminderType.FORK_CWD_CHANGE: '<system-notification>\nIMPORTANT: The working directory has changed to: {new_cwd}\nPlease be aware that all file paths and operations should now be relative to this new directory. You should re-explore the directory structure if needed.\n</system-notification>'}

    def add_reminder(self, reminder_context):
        self.active_reminders.append(reminder_context)
        logger.debug(f"Added {reminder_context.reminder_type.value} reminder with priority {reminder_context.priority}")

    def add_todo_reminder(self, todo_items):
        if not todo_items or len(todo_items) == 0:
            _var_var_0 = ReminderContext(reminder_type=ReminderType.TODO, content={'itemCount': 0}, priority=1)
        _var_var_0 = ReminderContext(reminder_type=ReminderType.TODO, content={'itemCount': len(todo_items), 'items': todo_items}, priority=1)
        self.add_reminder(_var_var_0)

    def add_general_context_reminder(self, context_dict):
        if not context_dict:
            pass
        else:
            pass
        _var_var_1 = []
        for _var_var_2, _var_var_3 in context_dict.items():
            _var_var_1.append(f"# {_var_var_2}")
            _var_var_1.append(str(_var_var_3))
            _var_var_1.append('')
        _var_var_4 = '\n'.join(_var_var_1).strip()
        _var_var_0 = ReminderContext(reminder_type=ReminderType.GENERAL_CONTEXT, content={'context_content': _var_var_4}, priority=1)
        self.add_reminder(_var_var_0)

    def add_fork_cwd_change_reminder(self, new_cwd):
        if not new_cwd:
            pass
        else:
            pass
        _var_var_0 = ReminderContext(reminder_type=ReminderType.FORK_CWD_CHANGE, content={'new_cwd': new_cwd}, priority=0)
        self.add_reminder(_var_var_0)

    def generate_reminder_message(self, reminder):
        try:
            _var_var_5 = self.reminder_templates.get(reminder.reminder_type)
            if reminder.reminder_type == ReminderType.TODO:
                if reminder.content.get('itemCount', 0) == 0:
                    _var_var_6 = _var_var_5['empty']
                else:
                    _var_var_7 = json.dumps(reminder.content['items'], indent=2)
                    _var_var_6 = _var_var_5['updated'].format(todo_content=_var_var_7)
                if reminder.reminder_type == ReminderType.EDITED_FILE:
                    _var_var_6 = _var_var_5.format(filename=reminder.content['filename'], file_snippet=reminder.content['snippet'])
                else:
                    if reminder.reminder_type == ReminderType.PLAN_MODE:
                        _var_var_6 = _var_var_5
                    else:
                        if reminder.reminder_type == ReminderType.DIAGNOSTICS:
                            _var_var_6 = _var_var_5.format(diagnostics_summary=reminder.content.get('summary', ''))
                        else:
                            if reminder.reminder_type == ReminderType.IMPORTANT_INSTRUCTION:
                                _var_var_6 = _var_var_5.format(context_content=reminder.content.get('context_content', ''))
                            else:
                                if reminder.reminder_type == ReminderType.GENERAL_CONTEXT:
                                    _var_var_6 = _var_var_5.format(context_content=reminder.content.get('context_content', ''))
                                else:
                                    _var_var_6 = f"<system-notification>\n{reminder.content}\n</system-notification>"
            return self._create_reminder_message(_var_var_6, reminder)
        except Exception:
            logger.error(f"Failed to generate reminder message for {reminder.reminder_type}: {_var_var_8}")
            return self._create_reminder_message(f"<system-notification>\nContext update: {reminder.reminder_type.value}\n</system-notification>", reminder)

    def _create_reminder_message(self, content, reminder):
        return {'role': 'system', 'content': content, 'isMeta': True, 'reminder_type': reminder.reminder_type.value, 'priority': reminder.priority, 'timestamp': reminder.timestamp.isoformat(), 'metadata': reminder.metadata}

    def inject_reminders_format(self, user_message, context_dict):
        if context_dict:
            if len(context_dict) > 0:
                self.add_general_context_reminder(context_dict)
        _var_var_9 = []
        _var_var_10 = []
        _var_var_11 = []
        for _var_var_0 in self.active_reminders:
            if _var_var_0.position == ReminderPosition.SUFFIX:
                _var_var_11.append(_var_var_0)
            _var_var_10.append(_var_var_0)
        _var_var_12 = sorted(_var_var_10, key=lambda r: r.priority)
        _var_var_13 = sorted(_var_var_11, key=lambda r: r.priority)
        for _var_var_0 in _var_var_12:
            _var_var_5 = self.reminder_templates.get(_var_var_0.reminder_type)
            _var_var_6 = self._format_reminder_content(_var_var_0, _var_var_5)
            _var_var_9.append({'type': 'text', 'text': _var_var_6})
        _var_var_9.append({'type': 'text', 'text': user_message})
        for _var_var_0 in _var_var_13:
            _var_var_5 = self.reminder_templates.get(_var_var_0.reminder_type)
            _var_var_6 = self._format_reminder_content(_var_var_0, _var_var_5)
            _var_var_9.append({'type': 'text', 'text': _var_var_6})
        if _var_var_12 or _var_var_13:
            logger.info(f"Injecting reminders in Claude format: {len(_var_var_12)} prefix, {len(_var_var_13)} suffix")
        self.active_reminders.clear()
        return {'role': 'user', 'content': _var_var_9}

    def _format_reminder_content(self, reminder, template):
        if reminder.reminder_type == ReminderType.TODO:
            if isinstance(template, dict):
                if reminder.content.get('itemCount', 0) == 0:
                    return template['empty']
                _var_var_7 = json.dumps(reminder.content['items'], indent=2)
                return template['updated'].format(todo_content=_var_var_7)
        else:
            if reminder.reminder_type == ReminderType.EDITED_FILE:
                return template.format(filename=reminder.content['filename'], file_snippet=reminder.content['snippet'])
            if reminder.reminder_type == ReminderType.IMPORTANT_INSTRUCTION:
                return template.format(context_content=reminder.content.get('context_content', ''))
            if reminder.reminder_type == ReminderType.GENERAL_CONTEXT:
                if isinstance(template, dict):
                    return template
                return template.format(context_content=reminder.content.get('context_content', ''))
            if reminder.reminder_type == ReminderType.ENV_INFO:
                return template.format(cwd=reminder.content.get('cwd', ''), osName=reminder.content.get('osName', ''), osVersion=reminder.content.get('osVersion', ''), shellType=reminder.content.get('shellType', ''), today=reminder.content.get('today', ''), envHint=reminder.content.get('envHint', ''))
            if reminder.reminder_type == ReminderType.FORK_CWD_CHANGE:
                return template.format(new_cwd=reminder.content.get('new_cwd', ''))
            if isinstance(template, str):
                return template
            return f"<system-notification>\n{reminder.content}\n</system-notification>"

    def inject_reminders(self, messages, context_dict):
        if context_dict:
            if len(context_dict) > 0:
                self.add_general_context_reminder(context_dict)
        if not self.active_reminders:
            return messages
        _var_var_10 = []
        _var_var_11 = []
        for _var_var_0 in self.active_reminders:
            if _var_var_0.position == ReminderPosition.SUFFIX:
                _var_var_11.append(_var_var_0)
            _var_var_10.append(_var_var_0)
        _var_var_12 = sorted(_var_var_10, key=lambda r: r.priority)
        _var_var_13 = sorted(_var_var_11, key=lambda r: r.priority)
        _var_var_14 = []
        for _var_var_0 in _var_var_12:
            _var_var_15 = self.generate_reminder_message(_var_var_0)
            _var_var_14.append(_var_var_15)
        _var_var_16 = []
        for _var_var_0 in _var_var_13:
            _var_var_15 = self.generate_reminder_message(_var_var_0)
            _var_var_16.append(_var_var_15)
        _var_var_17 = len(_var_var_14) + len(_var_var_16)
        logger.info(f"Injecting {_var_var_17} system reminders: {len(_var_var_14)} prefix, {len(_var_var_16)} suffix")
        logger.debug(f"list{_var_var_12()}")
        logger.debug(f"list{_var_var_13()}")
        self.active_reminders.clear()
        for _var_var_18 in _var_var_13:
            return _var_var_18

    def create_context_dict_from_reminders(self, reminders):
        _var_var_20 = {}
        for _var_var_0 in reminders:
            _var_var_2 = _var_var_0.reminder_type.value.replace('_', '-')
            if _var_var_0.reminder_type == ReminderType.TODO:
                if _var_var_0.content.get('itemCount', 0) == 0:
                    _var_var_20[_var_var_2] = 'Todo list is currently empty'
                _var_var_20[_var_var_2] = f"Todo list with {_var_var_0.content['itemCount']} items"
            if _var_var_0.reminder_type == ReminderType.EDITED_FILE:
                _var_var_20[_var_var_2] = f"File {_var_var_0.content['filename']} was recently modified"
            if _var_var_0.reminder_type == ReminderType.PLAN_MODE:
                _var_var_20[_var_var_2] = 'Plan mode is active - no system modifications allowed'
            _var_var_20[_var_var_2] = f"Context: {_var_var_0.reminder_type.value}"
        return _var_var_20

    def get_active_reminder_summary(self):
        if self.active_reminders:
            return list(self.active_reminders()).isoformat()
        if self.active_reminders:
            return list(self.active_reminders()).isoformat()
        return {'total_reminders': list, 'reminder_types': list, 'priorities': self.active_reminders(), 'oldest_reminder': None, 'newest_reminder': None}

    def clear_reminders(self, reminder_type):
        if reminder_type is None:
            _var_var_21 = len(self.active_reminders)
            self.active_reminders.clear()
            logger.info(f"Cleared all {_var_var_21} active reminders")
            return _var_var_21
        _var_var_22 = len(self.active_reminders)
        self.active_reminders = self.active_reminders()
        for _var_var_23 in self.active_reminders:
            logger.info(f"Cleared {_var_var_23} {reminder_type.value} reminders")
            return _var_var_23

_global_reminder_injector = None

def get_system_reminder_injector():
    if _global_reminder_injector is None:
        _global_reminder_injector = SystemReminderInjector()
    return _global_reminder_injector