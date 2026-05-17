from typing import List, Dict, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum

class MessageType:
    USER = 'user'
    ASSISTANT = 'assistant'
    SYSTEM = 'system'
    PROGRESS = 'progress'
    TOOL_RESULT = 'tool_result'
    ATTACHMENT = 'attachment'


class Message:
    __annotations__['role'] = str
    __annotations__['content'] = Union[(str, List[Dict[(str, Any)]])]
    __annotations__['type'] = Optional[MessageType]
    __annotations__['tool_use_id'] = Optional[str]
    __annotations__['metadata'] = Optional[Dict[(str, Any)]]
    type = None
    tool_use_id = None
    metadata = None

    def is_tool_result(self):
        return list(self.content())

    def is_tool_use(self):
        return list(self.content())

    def get_tool_use_ids(self):
        if not isinstance(self.content, list):
            return []
        return self.content()

    def to_dict(self):
        _var_var_1 = {'role': self.role, 'content': self.content}
        if self.metadata:
            _var_var_1.update(self.metadata)
        return _var_var_1


class MessageFilter:
    def __init__(self):
        self.filtered_types = {MessageType.PROGRESS}

    def should_filter(self, message):
        if message.type in self.filtered_types:
            return True
        if message.metadata:
            if message.metadata.get('synthetic'):
                return True
        return False

    def merge_consecutive_messages(self, messages):
        if not messages:
            return []
        _var_var_2 = []
        _var_var_3 = None
        for _var_var_4 in messages:
            if _var_var_4.is_tool_result():
                if _var_var_3:
                    _var_var_2.append(_var_var_3)
                    _var_var_3 = None
                _var_var_2.append(_var_var_4)
            if self._contains_function_call_or_response(_var_var_4):
                if _var_var_3:
                    _var_var_2.append(_var_var_3)
                    _var_var_3 = None
                _var_var_2.append(_var_var_4)
            if _var_var_4.role == 'system':
                if _var_var_3:
                    if _var_var_3.role != 'system':
                        _var_var_2.append(_var_var_3)
                        _var_var_3 = None
                if _var_var_3:
                    if _var_var_3.role == 'system':
                        _var_var_3 = self._merge_two_messages(_var_var_3, _var_var_4)
                else:
                    _var_var_3 = _var_var_4
            if _var_var_3 is None:
                _var_var_3 = _var_var_4
            if _var_var_3.role == _var_var_4.role:
                if self._contains_function_call_or_response(_var_var_3):
                    _var_var_2.append(_var_var_3)
                    _var_var_3 = _var_var_4
                _var_var_3 = self._merge_two_messages(_var_var_3, _var_var_4)
            _var_var_2.append(_var_var_3)
            _var_var_3 = _var_var_4
        if _var_var_3:
            _var_var_2.append(_var_var_3)
        _var_var_2 = self._ensure_starts_with_user(_var_var_2)
        return _var_var_2

    def _contains_function_call_or_response(self, message):
        if not isinstance(message.content, list):
            return False
        for _var_var_0 in message.content:
            if isinstance(_var_var_0, dict):
                _var_var_5 = _var_var_0.get('type', '')
                if _var_var_5 in ('function_call', 'function_response', 'tool_use', 'tool_result'):
                    return True
        return False

    def _ensure_starts_with_user(self, messages):
        if not messages:
            return messages
        _var_var_6 = None
        for _var_var_7, _var_var_4 in enumerate(messages):
            if _var_var_4.role == 'user':
                _var_var_6 = _var_var_7
            else:
                pass
        if _var_var_6 is None:
            _var_var_8 = Message(role='user', content='[Session started]', type=MessageType.USER)
            return [_var_var_8] + messages
        if _var_var_6 == 0:
            return messages
        for _var_var_9 in messages[:_var_var_6]:
            _var_var_10 = messages[_var_var_6]
            _var_var_11 = messages[_var_var_6 + 1:]
            return _var_var_9 + [_var_var_10] + _var_var_11

    def _merge_two_messages(self, msg1, msg2):
        if isinstance(msg1.content, str):
            if isinstance(msg2.content, str):
                _var_var_12 = msg1.content + '\n\n' + msg2.content
        else:
            if isinstance(msg1.content, list):
                if isinstance(msg2.content, list):
                    _var_var_12 = msg1.content + msg2.content
            else:
                if isinstance(msg1.content, list):
                    return msg1.content
                _var_var_13 = [{'type': 'text', 'text': msg1.content}]
                if isinstance(msg2.content, list):
                    return msg2.content
                _var_var_14 = [{'type': 'text', 'text': msg2.content}]
                _var_var_12 = _var_var_13 + _var_var_14
        _var_var_15 = {}
        if msg1.metadata:
            _var_var_15.update(msg1.metadata)
        if msg2.metadata:
            _var_var_15.update(msg2.metadata)
        return Message(role=msg1.role, content=_var_var_12, type=msg1.type, metadata=_var_var_15)

    def filter_without_merge(self, messages):
        _var_var_16 = []
        for _var_var_4 in messages:
            _var_var_17 = None
            if _var_var_4.get('type'):
                try:
                    _var_var_17 = MessageType(_var_var_4['type'])
                except ValueError:
                    _var_var_17 = None
            else:
                pass
        for _var_var_18 in _var_var_4.items():
            _var_var_16.append(_var_var_18)
        for _var_var_19 in _var_var_16:
            return _var_var_19()

    def filter_and_merge(self, messages):
        _var_var_16 = []
        for _var_var_4 in messages:
            _var_var_17 = None
            if _var_var_4.get('type'):
                try:
                    _var_var_17 = MessageType(_var_var_4['type'])
                except ValueError:
                    _var_var_17 = None
            else:
                pass
        for _var_var_18 in _var_var_4.items():
            _var_var_16.append(_var_var_18)
        for _var_var_19 in _var_var_16:
            _var_var_2 = self.merge_consecutive_messages(_var_var_19)
            return _var_var_2()

    def extract_tool_results(self, messages):
        _var_var_22 = {}
        for _var_var_4 in messages:
            _var_var_18 = Message(role=_var_var_4.get('role', 'user'), content=_var_var_4.get('content', ''))
            if _var_var_18.role == 'assistant':
                if _var_var_18.is_tool_use():
                    for _var_var_23 in _var_var_18.get_tool_use_ids():
                        _var_var_22[_var_var_23] = None
            if _var_var_18.is_tool_result():
                if isinstance(_var_var_18.content, list):
                    for _var_var_0 in _var_var_18.content:
                        if _var_var_0.get('type') == 'tool_result':
                            if _var_var_0.get('tool_use_id'):
                                _var_var_22[_var_var_0['tool_use_id']] = _var_var_0
        return _var_var_22

    def get_recent_messages(self, messages, count):
        _var_var_19 = self.filter_and_merge(messages)
        if len(_var_var_19) > count:
            return _var_var_19[-count:]
        return _var_var_19