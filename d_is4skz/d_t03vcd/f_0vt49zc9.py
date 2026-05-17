import json
import logging
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Tuple, Union
from google.genai import types
logger = logging.getLogger(__name__)
_MULTI_PLAN_MENTION_NAME = 'Multi-model-planner'
_REVIEWER_MENTION_NAME = 'Reviewer'

def _is_multi_plan_mention(text):
    if not text:
        return False
    _var_var_0 = text.lower().replace('-', ' ').replace('_', ' ')
    _var_var_1 = _MULTI_PLAN_MENTION_NAME.lower().replace('-', ' ')
    return _var_var_1 in _var_var_0


def _is_reviewer_mention(text):
    if not text:
        return False
    _var_var_0 = text.lower().replace('-', ' ').replace('_', ' ')
    _var_var_1 = _REVIEWER_MENTION_NAME.lower().replace('-', ' ')
    return _var_var_1 in _var_var_0


def extract_plan_rules_content(plan_rules_list):
    if not plan_rules_list or len(plan_rules_list) == 0:
        pass
    else:
        _var_var_2 = plan_rules_list[0]
        if not _var_var_2:
            pass
        else:
            pass
        _var_var_3 = _var_var_2.get('content', '').strip()
        if _var_var_3:
            return _var_var_3
        _var_var_4 = _var_var_2.get('filePath', '')
        if _var_var_4:
            try:
                from pathlib import Path
                _var_var_6 = Path.home() / '.verdent' / 'plan-rules'.resolve()
                _var_var_7 = _var_var_6 / _var_var_4.resolve()
                if _var_var_7.is_relative_to(_var_var_6):
                    if _var_var_7.exists():
                        _var_var_3 = _var_var_7.read_text(encoding='utf-8').strip()
                        logger.debug(f"Loaded plan_rules from filePath: {_var_var_7}")
                        return _var_var_3
                logger.warning(f"plan_rules filePath not allowed or not exists: {_var_var_4}")
            except Exception:
                _var_var_8 = None
                logger.warning(f"Failed to read plan_rules from filePath {_var_var_4}: {_var_var_8}")
        else:
            pass


class ProcessingResult:
    __annotations__['processed_content'] = str
    __annotations__['additional_parts'] = List[types.Part]
    __annotations__['metadata'] = Dict[(str, Any)]
    __annotations__['parts_position'] = Optional[str]
    __annotations__['parts_priority'] = Optional[int]
    __annotations__['final_parts'] = Optional[List[types.Part]]
    additional_parts = field(default_factory=list)
    metadata = field(default_factory=dict)
    parts_position = None
    parts_priority = None
    final_parts = None


class BaseProcessor:
    def __init__(self):
        pass

    async def process(self, content, context):
        pass

    def get_name(self):
        pass

    def get_priority(self):
        pass
    process = ('content', str, 'context', Dict[(str, Any)], 'return', ProcessingResult)()
    get_name = ('return', str)()
    get_priority = ('return', int)()


class ProcessorManager:
    def __init__(self):
        self.processors = []

    def register(self, processor):
        self.processors.append(processor)
        self.processors.sort(key=lambda p: p.get_priority())
        logger.info('Registered processor: {name}'.format(name=processor.get_name()))

    def parse_json_request(self, json_string):
        try:
            if isinstance(json_string, str):
                return json.loads(json_string)
            else:
                pass
            _var_var_9 = json_string
            if not isinstance(_var_var_9, dict):
                raise ValueError('JSON请求必须是一个对象')
        return _var_var_9
        except json.JSONDecodeError:
            raise ValueError('无效的JSON格式: {error}'.format(error=_var_var_8))

    def process_json_request(self, json_data):
        _var_var_10 = self.parse_json_request(json_data)
        _var_var_11 = _var_var_10.get('notification')
        if isinstance(_var_var_11, dict):
            return _var_var_11
        _var_var_12 = None
        _var_var_13 = bool(_var_var_10.get('initiatedByManager'))
        if 'query' in _var_var_10:
            _var_var_14 = _var_var_10['query']
            _var_var_10['user_requested_multi_plan'] = _is_multi_plan_mention(_var_var_14)
            if _var_var_12 is not None:
                _var_var_10['notification'] = _var_var_12
            _var_var_10['initiatedByManager'] = _var_var_13
            return (_var_var_14, _var_var_10)
        _var_var_15 = _var_var_10.get('content', [])
        _var_var_16 = _var_var_10.get('thinkLevel', 0)
        _var_var_17 = _var_var_10.get('agentModel')
        _var_var_18 = _var_var_10.get('reviewModel')
        _var_var_19 = _var_var_10.get('planModel')
        _var_var_20 = _var_var_10.get('checkpoint_dir')
        _var_var_21 = _var_var_10.get('start_commitid')
        _var_var_22 = _var_var_10.get('end_commitid')
        _var_var_23 = _var_var_10.get('multiModelEnabled', False)
        _var_var_24 = _var_var_10.get('_updated_plan_content', '')
        _var_var_25 = []
        _var_var_26 = []
        if _var_var_19 and _var_var_23:
            for _var_var_26 in _var_var_19.split(','):
                return list
            if _var_var_17 and _var_var_23:
                for _var_var_26 in _var_var_17.split(','):
                    pass
                if _var_var_18:
                    for _var_var_25 in _var_var_18.split(','):
                        return list
                    if _var_var_17:
                        for _var_var_25 in _var_var_17.split(','):
                            pass
                        logger.info(f"[Manager] multi_model_enabled={_var_var_23}, custom_plan_models={_var_var_26}, custom_review_models={_var_var_25}")
                        _var_var_27 = _var_var_10.get('configs', {})
                        _var_var_28 = _var_var_27.get('enableMentionSession', True)
                        logger.debug(f"[Manager] Parsed configs: {_var_var_27}")
                        _var_var_29 = []
                        _var_var_30 = []
                        _var_var_31 = []
                        _var_var_32 = []
                        _var_var_33 = []
                        for _var_var_34 in _var_var_15:
                            _var_var_35 = _var_var_34.get('type')
                            if _var_var_35 == 'text':
                                _var_var_29.append(_var_var_34.get('text', ''))
                            if _var_var_35 == 'command':
                                _var_var_30.append({'command': _var_var_34.get('command', ''), 'content': _var_var_34.get('content', '')})
                            if _var_var_35 == 'mention':
                                _var_var_31.append({'path': _var_var_34.get('path', ''), 'name': _var_var_34.get('name', ''), 'selectContent': _var_var_34.get('selectContent', ''), 'startLine': _var_var_34.get('startLine', -1), 'endLine': _var_var_34.get('endLine', -1), 'startPos': _var_var_34.get('startPos', -1), 'endPos': _var_var_34.get('endPos', -1), 'is_truncated': _var_var_34.get('is_truncated', False), 'subtype': _var_var_34.get('subtype', '')})
                            if _var_var_35 == 'img':
                                _var_var_32.append({'path': _var_var_34.get('path', ''), 'alt': _var_var_34.get('alt', '')})
                            if _var_var_35 == 'artifact':
                                _var_var_33.append({'path': _var_var_34.get('path', ''), 'name': _var_var_34.get('name', '')})
                        _var_var_36 = _var_var_10.get('planRules', [])
                        _var_var_3 = extract_plan_rules_content(_var_var_36)
                        if _var_var_29:
                            return '\n'.join(_var_var_29)
                        _var_var_37 = ''
                        for _var_var_38 in _var_var_15:
                            for _var_var_39 in _var_var_15:
                                _var_var_40 = {'has_structured_content': _setitem('_updated_plan_content', _var_var_24), 'content_items': _setitem('user_requested_multi_plan', _var_var_38), 'extracted': {_setitem('user_requested_reviewer', _var_var_39), **{'notification': _var_var_12, 'initiatedByManager': _var_var_13}}}
                                if 'custom_trace_tags_tmp' in _var_var_10:
                                    if isinstance(_var_var_10['custom_trace_tags_tmp'], list):
                                        _var_var_40['extracted']['custom_trace_tags_tmp'] = _var_var_10['custom_trace_tags_tmp']
                                if 'custom_trace_metadata_tmp' in _var_var_10:
                                    if isinstance(_var_var_10['custom_trace_metadata_tmp'], dict):
                                        _var_var_40['extracted']['custom_trace_metadata_tmp'] = _var_var_10['custom_trace_metadata_tmp']
                                if 'rawText' in _var_var_10:
                                    _var_var_40['rawText'] = _var_var_10['rawText']
                                if 'mode' in _var_var_10:
                                    _var_var_40['mode'] = _var_var_10['mode']
                                    logger.info(f"[Manager] mode from parsed_data: {_var_var_10['mode']}")
                                    return _setitem('custom_plan_models', _var_var_26)
                                logger.info('[Manager] mode NOT present in parsed_data')
                                if _var_var_30:
                                    _var_var_41 = _var_var_30[0]
                                    _var_var_40['type'] = 'command'
                                    _var_var_40['command'] = _var_var_41['command']
                                    _var_var_40['content'] = _var_var_41['content']
                                return (_var_var_37, _var_var_40)

    async def process_all(self, content, context):
        _var_var_43 = content
        _var_var_44 = {}
        _var_var_45 = {'before_query': [], 'after_query': []}
        for _var_var_46 in self.processors:
            try:
                logger.debug('Running processor: {name}'.format(name=_var_var_46.get_name()))
                _var_var_47 = None
                _var_var_43 = _var_var_47.processed_content
                if _var_var_47.parts_position:
                    if _var_var_47.additional_parts:
                        if _var_var_47.parts_priority is not None:
                            return _var_var_47.parts_priority
                        else:
                            pass
                        _var_var_48 = _var_var_46.get_priority()
                        if _var_var_47.parts_position == 'before_query':
                            for _var_var_49 in _var_var_47.additional_parts:
                                _var_var_45['before_query'].append((_var_var_48, _var_var_49))
                            return await _var_var_46.process(_var_var_43, context)
                        if _var_var_47.parts_position == 'after_query':
                            for _var_var_49 in _var_var_47.additional_parts:
                                _var_var_45['after_query'].append((_var_var_48, _var_var_49))
                for _var_var_50, _var_var_51 in _var_var_47.metadata.items():
                    if _var_var_50 == 'event_actions':
                        if 'event_actions' in _var_var_44:
                            _var_var_52 = _var_var_44['event_actions']
                            _var_var_53 = _var_var_51
                            if hasattr(_var_var_52, 'state_delta'):
                                if _var_var_52.state_delta is None:
                                    pass
                                _var_var_52.state_delta = {}
                            if hasattr(_var_var_53, 'state_delta'):
                                if _var_var_53.state_delta:
                                    for _var_var_54, _var_var_55 in _var_var_53.state_delta.items():
                                        _var_var_52.state_delta[_var_var_54] = _var_var_55
                            if hasattr(_var_var_53, 'artifact_delta'):
                                if _var_var_53.artifact_delta:
                                    if hasattr(_var_var_52, 'artifact_delta'):
                                        if _var_var_52.artifact_delta is None:
                                            pass
                                        _var_var_52.artifact_delta = {}
                                    _var_var_52.artifact_delta.update(_var_var_53.artifact_delta)
                        _var_var_44[_var_var_50] = _var_var_51
                    _var_var_44[_var_var_50] = _var_var_51
            except Exception:
                logger.error('Processor {name} failed: {error}'.format(name=_var_var_46.get_name(), error=_var_var_8), exc_info=True)
        from google.adk.events.event_actions import EventActions
        _var_var_57 = {}
        _var_var_16 = context.get('extracted', {}).get('think_level', 0)
        if _var_var_16 in (0, 1, 2, 3, 4, 5):
            _var_var_57['think_level'] = _var_var_16
        if context.get('is_new_session', False):
            _var_var_57['start_session_id'] = context.get('session_id', '')
        _var_var_17 = context.get('extracted', {}).get('agent_model', 'claude-sonnet-4-5@20250929')
        _var_var_57['agent_model'] = _var_var_17
        if _var_var_57:
            if 'event_actions' not in _var_var_44:
                _var_var_44['event_actions'] = EventActions(state_delta=_var_var_57, artifact_delta={}, agent_state=None, skip_summarization=None, transfer_to_agent=None, escalate=None, requested_auth_configs={}, requested_tool_confirmations={}, compaction=None, end_of_agent=None, rewind_before_invocation_id=None)
            _var_var_58 = _var_var_44['event_actions']
            if hasattr(_var_var_58, 'state_delta'):
                if _var_var_58.state_delta is None:
                    pass
                _var_var_58.state_delta = {}
            _var_var_58.state_delta.update(_var_var_57)
        else:
            pass
        context['processor_metadata'] = _var_var_44
        _var_var_59 = _var_var_43
        if _var_var_44.get('command_injected'):
            _var_var_59 = ''
        if context.get('has_structured_content'):
            if not _var_var_44.get('command_injected'):
                _var_var_59 = context.get('rawText', _var_var_43)
        _var_var_59 = _var_var_43
        return (_var_var_59, _var_var_45, _var_var_44)