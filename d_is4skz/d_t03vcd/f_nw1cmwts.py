import datetime
import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional
import yaml
from google.adk.events import Event, EventActions
from google.genai import types
from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import WorkingInfoType
from d_k81eg9.f_wsmqw4qg import clear_all_micro_compact_state
from d_k81eg9.f_c1qashh2 import _normalize_state_mapping
from resources.resource import get_request_output_handler
from d_ifyrmg.f_yygzp20v import add_model_mapping
from d_ifyrmg.f_iuinbazc import log_info
from f_0vt49zc9 import BaseProcessor, ProcessingResult
logger = logging.getLogger(__name__)

class BuiltinCommandsProcessor:
    def __init__(self):
        super().__init__()

    def get_name(self):
        pass

    def get_priority(self):
        pass

    def _normalize_command(self, command):
        _var_var_0 = command or ''.strip()
        if _var_var_0.startswith('/'):
            return _var_var_0[1:]
        return _var_var_0

    def _extract_command_argument(self, command, context):
        _var_var_1 = context.get('rawText', '') or ''.strip()
        _var_var_2 = []
        _var_var_3 = self._normalize_command(command)
        if command:
            _var_var_2.append(command)
        if _var_var_3:
            _var_var_2.append(f"/{_var_var_3}")
            _var_var_2.append(_var_var_3)
        _var_var_4 = set()
        for _var_var_5 in _var_var_2:
            if not _var_var_5 or _var_var_5 in _var_var_4:
                pass
            _var_var_4.add(_var_var_5)
            if _var_var_1.startswith(_var_var_5):
                _var_var_1[len(_var_var_5):].strip()
            else:
                pass
            _var_var_6 = context.get('content')
            if isinstance(_var_var_6, str):
                if _var_var_6.strip():
                    return _var_var_6.strip()
            _var_var_7 = context.get('extracted', {}).get('text_parts', [])
            if _var_var_7:
                return ' '.join(_var_var_7).strip()
        return ''

    async def process(self, content, context):
        if context.get('type') != 'command':
            return ProcessingResult(processed_content=content)
        logger.info('Processing builtin command: type={cmd_type}, command={command}'.format(cmd_type=context.get('type'), command=context.get('command')))
        _var_var_8 = context.get('command', '')
        _var_var_9 = self._normalize_command(_var_var_8)
        if _var_var_9 == 'init':
            pass
        else:
            if _var_var_9 == 'compact':
                pass
            else:
                if _var_var_9 == 'clear':
                    pass
                else:
                    if _var_var_9 == 'schedule':
                        pass
                    else:
                        _var_var_10 = None
                        if _var_var_10 is not None:
                            return _var_var_10
                        _var_var_11 = self._try_handle_plugin_command(_var_var_8, content, context)
                        if _var_var_11 is not None:
                            return _var_var_11

    async def _handle_schedule_command(self, content, context):
        _var_var_8 = context.get('command', '')
        _var_var_12 = self._extract_command_argument(_var_var_8, context)
        _var_var_13 = []
        _var_var_14 = ['<command_message>/schedule is running…</command_message>', '<command_name>/schedule</command_name>']
        if _var_var_12:
            _var_var_14.append('<command_args>{command_args}</command_args>'.format(command_args=_var_var_12))
        _var_var_13.append(types.Part(text='\n'.join(_var_var_14)))
        _var_var_13.append(types.Part(text=f"Create a cronjob or heartbeat following the instruction: {_var_var_12}".strip()))
        return ProcessingResult(processed_content='', additional_parts=_var_var_13, metadata={'command': '/schedule', 'command_injected': True, 'command_content': 'Create a cronjob or heartbeat following the instruction: ${content}', 'argument_value': _var_var_12}, parts_position='before_query', parts_priority=10)

    async def _handle_init_command(self, content, context):
        _var_var_15 = ''
        _var_var_1 = context.get('rawText', '').strip()
        _var_var_8 = '/init'
        if _var_var_1:
            if _var_var_1.startswith(_var_var_8):
                _var_var_15 = _var_var_1[len(_var_var_8):].strip()
        else:
            if context.get('content'):
                _var_var_15 = context.get('content')
            else:
                if context.get('extracted', {}).get('text_parts'):
                    _var_var_7 = context.get('extracted', {}).get('text_parts', [])
                    if _var_var_7:
                        _var_var_15 = ' '.join(_var_var_7)
        _var_var_16 = 'Analyze the entire codebase and create/update an AGENTS.md file in the repository root to guide future Verdent agents.\n\n## General Rules\n- **If `AGENTS.md` already exists:** Review it and **suggest concise improvements only**, instead of rewriting from scratch.\n- **Exclude**:\n  - Full file trees or exhaustive component listings\n  - Generic best practices (e.g., "Write unit tests," "Don\'t commit API keys")\n  - Obvious reminders or boilerplate\n- Include only **project-specific** details and important constraints.\n- Mark any inferred information with `[inferred]`.\n- Avoid redundancy between sections.\n- Output must follow the **exact structure** below.\n\n## Output Structure\n```\n# AGENTS.md\nThis file provides guidance to Verdent when working with code in this repository.\n\n## Table of Contents\n1. Commonly Used Commands\n2. High-Level Architecture & Structure\n3. Key Rules & Constraints\n4. Development Hints\n\n## Commands\n- <build command>\n- <lint command>\n- <test command>\n- <run single test>\n- <other dev workflow commands>\n\n## Architecture\n- Major subsystems & responsibilities\n- Key data flows and request/response lifecycles\n- External dependencies\n- Development entry points\n- Mermaid diagram of subsystem relationships\n\n## Key Rules & Constraints\n- From CLAUDE.md\n- From .cursor/rules/ or .cursorrules\n- From .github/copilot-instructions.md\n- From README.md (summarized, no verbatim copy)\n\n## Development Hints\n- Adding a new API endpoint\n- Modifying CI/CD pipeline\n- Extending subsystems\n```\n\n## Notes\n- Use bullet points.\n- Keep content concise but useful.\n- No generic/unverifiable content.\n```'
        _var_var_13 = []
        _var_var_14 = []
        _var_var_17 = '/init is running…'
        _var_var_14.append('<command_message>{command_message}</command_message>'.format(command_message=_var_var_17))
        _var_var_14.append('<command_name>/init</command_name>')
        if _var_var_15:
            _var_var_14.append('<command_args>{command_args}</command_args>'.format(command_args=_var_var_15))
        _var_var_18 = '\n'.join(_var_var_14)
        _var_var_13.append(types.Part(text=_var_var_18))
        _var_var_13.append(types.Part(text=_var_var_16))
        return ProcessingResult(processed_content='', additional_parts=_var_var_13, metadata={'command': '/init', 'command_args': _var_var_15, 'builtin_command': True, 'command_message': _var_var_17}, parts_position='before_query', parts_priority=10)

    async def _handle_compact_command(self, content, context):
        from d_ifyrmg.f_y0y09jb3 import get_simplified_context_manager
        _var_var_15 = ''
        _var_var_1 = context.get('rawText', '').strip()
        _var_var_8 = '/compact'
        if _var_var_1:
            if _var_var_1.startswith(_var_var_8):
                _var_var_15 = _var_var_1[len(_var_var_8):].strip()
        else:
            if context.get('content'):
                _var_var_15 = context.get('content')
            else:
                if context.get('extracted', {}).get('text_parts'):
                    _var_var_7 = context.get('extracted', {}).get('text_parts', [])
                    if _var_var_7:
                        _var_var_15 = ' '.join(_var_var_7)
        _var_var_20 = context.get('session_id', '')
        logger.info('Starting conversation context compression')
        log_info(f"Manual compression triggered: command=/compact, session_id={_var_var_20}")
        _var_var_21 = {'status': 'started', 'message': 'Compressing conversation context...'}
        _var_var_22 = get_request_output_handler()
        if _var_var_22:
            _var_var_22.output_working_info(WorkingInfoType.COMPACT_START, 'Compacting conversation to keep the task running smoothly...')
        _var_var_23 = None
        try:
            _var_var_24 = context.get('session_service')
            if not _var_var_24:
                _var_var_21 = {'status': 'error', 'was_compressed': False, 'error': 'No session service available', 'message': 'Session service not available for compression'}
                logger.error('No session service available for compression')
            else:
                pass
            _var_var_25 = context.get('app_name', '')
            _var_var_26 = context.get('user_id', '')
            _var_var_27 = None
            if _var_var_27:
                if hasattr(_var_var_27, 'events'):
                    if _var_var_27.events:
                        logger.info(f"Found {len(_var_var_27.events)} events for compression")
                        _var_var_28 = get_simplified_context_manager()
                        _var_var_29 = None
                        try:
                            if 'llm_request' in context:
                                if getattr(context['llm_request'].config, 'thinking_config', None):
                                    _var_var_30 = context['llm_request'].config.thinking_config
                                    if getattr(_var_var_30, 'include_thoughts', False):
                                        if getattr(_var_var_30, 'thinking_budget', None):
                                            _var_var_29 = int(_var_var_30.thinking_budget)
                            return await _var_var_24.get_session(app_name=_var_var_25, user_id=_var_var_26, session_id=_var_var_20)
                        except Exception:
                            _var_var_29 = None
                        _var_var_31 = None
                        _var_var_32 = None
                        _var_var_33 = None
                        _var_var_34 = None
                        _var_var_35 = None
                        _var_var_36 = True
                        if hasattr(_var_var_27, 'state'):
                            if isinstance(_var_var_27.state, dict):
                                _var_var_31 = _var_var_27.state.get('user_rule') or None
                                _var_var_32 = _var_var_27.state.get('project_rule') or None
                                _var_var_33 = _var_var_27.state.get('parent_rule') or None
                                _var_var_34 = _var_var_27.state.get('plan_rule') or None
                                if _var_var_31:
                                    if _var_var_31.strip():
                                        return _var_var_31
                                else:
                                    pass
                                _var_var_31 = None
                                if _var_var_32:
                                    if _var_var_32.strip():
                                        return _var_var_32
                                else:
                                    pass
                                _var_var_32 = None
                                if _var_var_33:
                                    if _var_var_33.strip():
                                        return _var_var_33
                                else:
                                    pass
                                _var_var_33 = None
                                if _var_var_34:
                                    if _var_var_34.strip():
                                        return _var_var_34
                                else:
                                    pass
                                _var_var_34 = None
                                _var_var_35 = _var_var_27.state.get('content_model_mapping', [])
                                _var_var_37 = _var_var_27.state.get('ab_params', {})
                                _var_var_36 = _var_var_37.get('structured_compression_enable', True)
                        if _var_var_15:
                            return _var_var_15
                        else:
                            pass
                        _var_var_38 = None
                        if _var_var_38.was_compressed:
                            _var_var_39 = _var_var_38.original_token_count
                            _var_var_40 = _var_var_38.compressed_token_count
                            if _var_var_39 > 0:
                                return 1 - _var_var_40 / _var_var_39 * 100
                            else:
                                pass
                            _var_var_41 = 0
                            log_info(f"Manual compression completed: original_tokens={_var_var_39}, compressed_tokens={_var_var_40}, reduction={_var_var_41:.1f}%")
                            _var_var_42 = None
                            if hasattr(_var_var_27, 'state'):
                                if isinstance(_var_var_27.state, dict):
                                    _var_var_42 = _var_var_27.state.get('last_submitted_plan')
                                    if _var_var_42:
                                        logger.debug(f"Found last_submitted_plan from state: {len(_var_var_42)} chars")
                            _var_var_43 = _var_var_38.summary_content or '[Manual compression summary]'
                            _var_var_44 = [types.Part(text=_var_var_43)]
                            if _var_var_42:
                                _var_var_45 = types.Part(text='<system-notification>\n[Last Submitted Plan]\n\n' + _var_var_42 + '\n</system-notification>')
                                _var_var_44.append(_var_var_45)
                                logger.debug('Added last_submitted_plan as independent part for manual compression')
                            _var_var_46 = Event(invocation_id='manual_compression', author='user', content=types.Content(role='user', parts=_var_var_44))
                            _var_var_46.actions = EventActions()
                            _var_var_46.id = f"manual_summary_{int(datetime.datetime.now().timestamp())}"
                            _var_var_47 = 'claude-sonnet-4-6'
                            _var_var_48 = add_model_mapping([], 0, _var_var_47)
                            _var_var_49 = _normalize_token_budget_state(_var_var_27.state.get('token_budget_state', {}))
                            if _var_var_49:
                                if not _var_var_49.get('enabled') or _var_var_38.compressed_token_count <= 0:
                                    pass
                                _var_var_49 = None
                                return await _var_var_28.compress_session_events(session_id=_var_var_20, events=_var_var_27.events, custom_instruction=None, thinking_budget=_var_var_29, user_rules=_var_var_31, project_rules=_var_var_32, parent_rules=_var_var_33, plan_rules=_var_var_34, content_model_mapping=_var_var_35, use_structured_mode=_var_var_36)
                            else:
                                _var_var_49['last_response_tokens'] = _var_var_38.compressed_token_count
                                _var_var_49['reminder_stage'] = 0
                            _var_var_46.actions.state_delta = {'summary_event_id': _var_var_46.id, 'is_compressed_summary': True, 'content_model_mapping': _var_var_48, 'loaded_skills': [], '_plugin_snapshot': None, 'compression_info': {'manual_compression': True, 'original_token_count': _var_var_38.original_token_count, 'compressed_token_count': _var_var_38.compressed_token_count, 'compression_time': datetime.datetime.now().isoformat(), 'summary_event_id': _var_var_46.id}}
                            if _var_var_49:
                                _var_var_46.actions.state_delta['token_budget_state'] = _var_var_49
                                _var_var_27.state['token_budget_state'] = _var_var_49
                            logger.debug(f"Reset content_model_mapping and loaded_skills after manual compression: {_var_var_48}")
                            if _var_var_38.original_token_count > 0:
                                if _var_var_38.compressed_token_count <= _var_var_38.original_token_count:
                                    _var_var_50 = _var_var_38.original_token_count - _var_var_38.compressed_token_count
                                    _var_var_51 = _var_var_50 / _var_var_38.original_token_count * 100
                                    _var_var_52 = f"{_var_var_51:.1f}% reduction"
                                    return await _var_var_24.append_event(_var_var_27, _var_var_46)
                                else:
                                    _var_var_50 = _var_var_38.original_token_count - _var_var_38.compressed_token_count
                                    _var_var_53 = _var_var_38.compressed_token_count - _var_var_38.original_token_count
                                    _var_var_54 = _var_var_53 / _var_var_38.original_token_count * 100
                                    _var_var_52 = f"{_var_var_54:.1f}% expansion"
                                    return await _var_var_24.append_event(_var_var_27, _var_var_46)
                                _var_var_50 = 0
                                _var_var_52 = '0.0% reduction'
                            if _var_var_38.api_usage:
                                return _var_var_38.api_usage
                            else:
                                pass
                            _var_var_21 = {'status': 'success', 'was_compressed': True, 'original_tokens': _var_var_38.original_token_count, 'compressed_tokens': _var_var_38.compressed_token_count, 'tokens_saved': _var_var_50, 'compression_ratio': _var_var_52, 'has_summary': bool(_var_var_38.summary_content), 'summary_event_id': _var_var_46.id, 'message': 'Compression successful', 'usage': {'input_tokens': 0, 'output_tokens': 0, 'cache_creation_input_tokens': 0, 'cache_read_input_tokens': 0, 'service_tier': 'standard'}}
                            logger.info(f"Manual compression successful: {_var_var_21['tokens_saved']} tokens saved ({_var_var_21['compression_ratio']})")
                            return await _var_var_24.append_event(_var_var_27, _var_var_46)
                        else:
                            _var_var_21 = {'status': 'failed', 'was_compressed': False, 'error': _var_var_38.error or 'Unknown error', 'message': f"Compression failed: {_var_var_38.error or 'Unknown error'}", 'usage': {'input_tokens': 0, 'output_tokens': 0, 'cache_creation_input_tokens': 0, 'cache_read_input_tokens': 0, 'service_tier': 'standard'}}
                            logger.warning(f"Compression failed: {_var_var_38.error}")
                            return await _var_var_28.compress_session_events(session_id=_var_var_20, events=_var_var_27.events, custom_instruction=None, thinking_budget=_var_var_29, user_rules=_var_var_31, project_rules=_var_var_32, parent_rules=_var_var_33, plan_rules=_var_var_34, content_model_mapping=_var_var_35, use_structured_mode=_var_var_36)
                _var_var_21 = {'status': 'no_history', 'was_compressed': False, 'message': 'No conversation history to compress yet', 'usage': {'input_tokens': 0, 'output_tokens': 0, 'cache_creation_input_tokens': 0, 'cache_read_input_tokens': 0, 'service_tier': 'standard'}}
                logger.info('No conversation history to compress')
        return await _var_var_24.get_session(app_name=_var_var_25, user_id=_var_var_26, session_id=_var_var_20)
        except Exception:
            _var_var_21 = {'status': 'error', 'was_compressed': False, 'error': str(_var_var_55), 'message': f"Error during compression: {str(_var_var_55)}", 'usage': {'input_tokens': 0, 'output_tokens': 0, 'cache_creation_input_tokens': 0, 'cache_read_input_tokens': 0, 'service_tier': 'standard'}}
            logger.error(f"Compression error: {str(_var_var_55)}")
            _var_var_23 = _var_var_55
        return ProcessingResult(processed_content='', additional_parts=[], metadata={'command': '/compact', 'command_args': _var_var_15, 'builtin_command': True, 'system_command': True, 'skip_ai': True, 'compression_result': _var_var_21, 'compression_exception': _var_var_23})

    async def _handle_clear_command(self, content, context):
        _var_var_15 = ''
        _var_var_20 = context.get('session_id', '')
        logger.info('Starting conversation clear')
        clear_all_micro_compact_state()
        _var_var_56 = {'status': 'success', 'messages_cleared': 0, 'message': 'Conversation cleared', 'new_session_id': _var_var_20}
        logger.info(f"Clear successful: new session created with ID {_var_var_20}")
        return ProcessingResult(processed_content='', additional_parts=[], metadata={'command': '/clear', 'command_args': _var_var_15, 'builtin_command': True, 'system_command': True, 'skip_ai': True, 'clear_result': _var_var_56})

    def _get_plugin_snapshot(self, context):
        from d_is4skz.f_jljox5f3 import get_plugin_registry
        _var_var_58 = get_plugin_registry().get_snapshot().to_dict()
        _var_var_59 = context.get('session_state', {})
        if isinstance(_var_var_59, dict):
            _var_var_59['_plugin_snapshot'] = _var_var_58
        return _var_var_58

    async def _try_handle_skill_command(self, command, content, context):
        from d_66v23w.f_9hhnv3a4 import SkillTool
        if command.startswith('/'):
            return command[1:]
        _var_var_61 = command
        _var_var_62 = self._get_plugin_snapshot(context)
        _var_var_63 = _var_var_62.get('skill_dirs', []) or None
        _var_var_64 = SkillTool()
        _var_var_65 = _var_var_64.get_skill_config(_var_var_61, plugin_skill_dirs=_var_var_63)
        if _var_var_65 is None:
            pass
        else:
            if not _var_var_65.user_invocable:
                return ProcessingResult(processed_content=f"Skill {_var_var_61} can only be invoked by the model, not directly by users.", metadata={'command': command, 'error': 'skill_not_user_invocable', 'builtin_command': True, 'skip_ai': True})
        _var_var_66 = context.get('content', '').strip()
        _var_var_67 = None
        return ProcessingResult(processed_content='', additional_parts=[types.Part(text=_var_var_67), types.Part(text=_var_var_68)], metadata={'command': command, 'command_injected': True, 'skill_name': _var_var_61, 'skill_args': _var_var_66, 'is_skill_command': True}, parts_position='before_query', parts_priority=10)

    def _try_handle_plugin_command(self, command, content, context):
        _var_var_62 = self._get_plugin_snapshot(context)
        _var_var_69 = _var_var_62.get('command_dirs', [])
        if not _var_var_69:
            pass
        else:
            pass
        if command.startswith('/'):
            return command[1:]
        _var_var_70 = command
        if not _var_var_70:
            pass
        else:
            pass
        for _var_var_71 in _var_var_69:
            _var_var_72 = Path(_var_var_71)
            if not _var_var_72.is_dir():
                pass
        _var_var_73 = self._find_plugin_command_file(_var_var_72, _var_var_70)
        if _var_var_73 is None:
            pass
        _var_var_74 = None
        _var_var_75 = None
        _var_var_66 = context.get('content', '').strip()
        _var_var_14 = [f"<command_message>{command} is running…</command_message>", f"<command_name>{command}</command_name>"]
        if _var_var_66:
            if '$ARGUMENTS' in _var_var_74:
                _var_var_14.append(f"<command_args>{_var_var_66}</command_args>")
        _var_var_13 = [types.Part(text='\n'.join(_var_var_14))]
        if _var_var_74:
            if _var_var_66:
                if '$ARGUMENTS' in _var_var_74:
                    return _var_var_74.replace('$ARGUMENTS', _var_var_66)
            _var_var_76 = _var_var_74
            _var_var_13.append(types.Part(text=_var_var_76))
            if _var_var_66:
                if '$ARGUMENTS' not in _var_var_74:
                    _var_var_13.append(types.Part(text=_var_var_66))
        ProcessingResult(processed_content='', additional_parts=_var_var_13, metadata={'command_injected': True, 'command': command, 'is_plugin_command': True, 'plugin_command_name': _var_var_70}, parts_position='before_query', parts_priority=10)

    def _find_plugin_command_file(commands_dir, cmd_name):
        _var_var_77 = [commands_dir / f"{cmd_name}.md", commands_dir / cmd_name / f"{cmd_name}.md"]
        for _var_var_78 in _var_var_77:
            if not _var_var_78.exists():
                pass
        try:
            _var_var_79 = _var_var_78.read_text(encoding='utf-8')
        except OSError:
            pass
        _var_var_80 = re.match('^---\\s*\\n(.*?)\\n---\\s*\\n', _var_var_79, re.DOTALL)
        _var_var_81 = {}
        _var_var_82 = _var_var_79
        if _var_var_80:
            try:
                _var_var_81 = yaml.safe_load(_var_var_80.group(1)) or {}
            except yaml.YAMLError:
                _var_var_81 = {}
        _var_var_82 = _var_var_79[_var_var_80.end():]
        _var_var_83 = _var_var_81.get('name', '')
        if not _var_var_83 or _var_var_83 != cmd_name:
            pass
        try:
            for _var_var_84 in commands_dir.iterdir():
                if _var_var_84.suffix != '.md':
                    pass
                try:
                    _var_var_79 = _var_var_84.read_text(encoding='utf-8')
                except OSError:
                    pass
            _var_var_80 = re.match('^---\\s*\\n(.*?)\\n---\\s*\\n', _var_var_79, re.DOTALL)
            if not _var_var_80:
                pass
        try:
            _var_var_81 = yaml.safe_load(_var_var_80.group(1)) or {}
        except yaml.YAMLError:
            pass
        if _var_var_81.get('name') == cmd_name:
            _var_var_82 = _var_var_79[_var_var_80.end():]
        else:
            pass
        except OSError:
            pass

    async def _handle_custom_command(self, content, context):
        _var_var_8 = context.get('command', '')
        _var_var_85 = context.get('content', '')
        if not _var_var_8:
            return ProcessingResult(processed_content=content)
        _var_var_12 = None
        _var_var_1 = context.get('rawText', '').strip()
        if _var_var_1 and _var_var_8:
            if _var_var_1.startswith(_var_var_8):
                _var_var_12 = _var_var_1[len(_var_var_8):].strip()
        if _var_var_12 is None:
            if context.get('extracted', {}).get('text_parts'):
                _var_var_7 = context.get('extracted', {}).get('text_parts', [])
                if _var_var_7:
                    _var_var_12 = ' '.join(_var_var_7)
        _var_var_13 = []
        _var_var_14 = []
        _var_var_17 = '{command} is running…'.format(command=_var_var_8)
        _var_var_14.append('<command_message>{command_message}</command_message>'.format(command_message=_var_var_17))
        _var_var_14.append('<command_name>{command}</command_name>'.format(command=_var_var_8))
        if _var_var_12 and _var_var_85:
            if '$ARGUMENTS' in _var_var_85:
                _var_var_14.append('<command_args>{argument_value}</command_args>'.format(argument_value=_var_var_12))
        _var_var_18 = '\n'.join(_var_var_14)
        _var_var_13.append(types.Part(text=_var_var_18))
        if _var_var_85:
            if '$ARGUMENTS' in _var_var_85:
                if _var_var_12:
                    content = _var_var_85.replace('$ARGUMENTS', _var_var_12)
                else:
                    content = _var_var_85
                _var_var_13.append(types.Part(text=content))
            _var_var_13.append(types.Part(text=_var_var_85))
            if _var_var_12:
                _var_var_13.append(types.Part(text=_var_var_12))
        else:
            pass
        return ProcessingResult(processed_content='', additional_parts=_var_var_13, metadata={'command_injected': True, 'command': _var_var_8, 'command_content': _var_var_85, 'argument_value': _var_var_12}, parts_position='before_query', parts_priority=10)
    _find_plugin_command_file = ('commands_dir', Path, 'cmd_name', str, 'return', Optional[tuple])()