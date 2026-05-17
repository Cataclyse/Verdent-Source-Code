import asyncio
import json
import logging
import os
import re
from typing import Dict, List, Optional
from google.genai import types
from d_is4skz.d_d9l768 import SessionManager
from d_jix6my.f_il1wj8w6 import get_model_config
from d_jix6my.f_7jwu1wg6 import calculate_parts_tokens_async, count_tokens_for_text
from system_prompt import SYSTEM_REMINDER_PREFIX
from d_66v23w.f_tfn3ev4l import TOOL_SUBMIT_PLAN
from d_ifyrmg.f_o3me1pq4 import get_working_directory
logger = logging.getLogger(__name__)

class DiffConfig:
    def __init__(self, subagent_model):
        self.subagent_model = subagent_model
        self.model_config = get_model_config(subagent_model)
        if self.model_config.max_input_tokens > 0:
            self.subagent_token_limit = int(self.model_config.max_input_tokens * 0.9)
        else:
            self.subagent_token_limit = int(self.model_config.context_window * 0.9)
        self.SUBAGENT_MAX_CHARS = int(self.subagent_token_limit * self.model_config.token_to_char_ratio)
        logger.debug(f"DiffConfig initialized for model {subagent_model}:")
        logger.debug(f"  context_window: {self.model_config.context_window}")
        logger.debug(f"  subagent_token_limit (90%): {self.subagent_token_limit}")
        logger.debug(f"  SUBAGENT_MAX_CHARS: {self.SUBAGENT_MAX_CHARS}")


def filter_system_notifications(text):
    if not text:
        pass
    else:
        pass
    text = text.strip()
    _var_var_0 = '^\\s*<system-notification>.*?</system-notification>\\s*$'
    if re.match(_var_var_0, text, re.DOTALL):
        pass
    else:
        _var_var_1 = '<system-notification>.*?</system-notification>'
        _var_var_2 = re.sub(_var_var_1, '', text, flags=re.DOTALL)
        _var_var_2 = _var_var_2.strip()
        if not _var_var_2:
            pass
        else:
            pass
    return _var_var_2


def _smart_truncate_preserve_head_tail(content, target_chars, truncation_message):
    if len(content) <= target_chars:
        return content
    _var_var_3 = target_chars - len(truncation_message) - 10
    if _var_var_3 < 100:
        return content[:target_chars - len(truncation_message)] + truncation_message
    _var_var_4 = int(_var_var_3 * 0.4)
    _var_var_5 = int(_var_var_3 * 0.6)
    _var_var_6 = content[:_var_var_4]
    _var_var_7 = len(content) - _var_var_5
    _var_var_8 = content[_var_var_7:]
    _var_var_9 = _var_var_6.split('\n')
    if len(_var_var_9) > 1:
        _var_var_6 = '\n'.join(_var_var_9[:-1])
    _var_var_10 = _var_var_8.split('\n')
    if len(_var_var_10) > 1:
        _var_var_8 = '\n'.join(_var_var_10[1:])
    return _var_var_6 + '\n\n' + truncation_message + '\n\n' + _var_var_8


def _safe_truncate_markdown(content, max_chars, truncation_message):
    if len(content) <= max_chars:
        return content
    _var_var_11 = max_chars - len(truncation_message) - 10
    if _var_var_11 < 0:
        _var_var_11 = max_chars // 2
    _var_var_12 = content[:_var_var_11].split('\n')
    if len(_var_var_12) > 1:
        _var_var_13 = '\n'.join(_var_var_12[:-1])
    else:
        _var_var_13 = content[:_var_var_11]
    _var_var_14 = _var_var_13.count('```')
    if _var_var_14 % 2 != 0:
        _var_var_13 += '\n```'
    return _var_var_13 + '\n' + truncation_message


class DiffTool:
    def __init__(self, session_manager, subagent_model):
        self.session_manager = session_manager
        self.default_subagent_model = subagent_model
        self.config = DiffConfig(subagent_model)
        logger.debug(f"DiffTool initialized with default subagent model: {subagent_model}")

    async def _calculate_parts_tokens(self, parts):
        pass

    async def generate_instruction(self, session_ctx, checkpoint_dir, start_commitid, end_commitid, query):
        try:
            _var_var_15 = None
            _var_var_16 = None
            _var_var_17 = []
            if _var_var_15:
                _var_var_17.append('## Conversation Timeline')
                _var_var_18 = self._format_timeline(_var_var_15)
                _var_var_17.append(_var_var_18)
                _var_var_17.append('')
            if _var_var_16:
                _var_var_17.append('## Git Diff:')
                _var_var_17.append('```diff')
                _var_var_17.append(_var_var_16)
                _var_var_17.append('```')
                _var_var_17.append('')
            if not _var_var_17:
                return ''
        if query:
            if query.strip():
                _var_var_19 = '\n'.join(_var_var_17) + '\n## User instruction:' + query
                return await self._get_git_diff(checkpoint_dir, start_commitid, end_commitid)
        else:
            _var_var_19 = '\n'.join(_var_var_17)
        _var_var_19 = None
        return _var_var_19
        except Exception:
            _var_var_20 = await self._ensure_token_limit_compliance(_var_var_19)
            logger.error(f"Failed to generate instruction: {_var_var_20}")
            return ''

    async def build_llm_content(self, session_ctx, checkpoint_dir, start_commitid, end_commitid, query, role, include_system_reminder):
        try:
            _var_var_21 = []
            if include_system_reminder:
                if SYSTEM_REMINDER_PREFIX:
                    _var_var_21.append(types.Part.from_text(text=SYSTEM_REMINDER_PREFIX))
            _var_var_22 = None
            _var_var_21.extend(_var_var_22)
            _var_var_16 = None
            if _var_var_16:
                _var_var_21.append(types.Part.from_text(text=f"## Git Diff:\n```diff\n{_var_var_16}\n```"))
            if query:
                if query.strip():
                    _var_var_21.append(types.Part.from_text(text=f"## User instruction: {query}"))
            if not _var_var_21:
                return
        try:
            _var_var_23 = None
            if _var_var_23 > self.config.subagent_token_limit:
                logger.info(f"Token limit exceeded: {_var_var_23} > {self.config.subagent_token_limit}, truncating content")
                if query:
                    if query.strip():
                        logger.info('Keeping only user query due to token limit')
                        _var_var_24 = []
                        if include_system_reminder:
                            if SYSTEM_REMINDER_PREFIX:
                                _var_var_24.append(types.Part.from_text(text=SYSTEM_REMINDER_PREFIX))
                        _var_var_24.append(types.Part.from_text(text=f"{query}"))
                        _var_var_21 = _var_var_24
                        return await self._calculate_parts_tokens(_var_var_21)
                else:
                    logger.info('Truncating text content and discarding non-text parts')
                    _var_var_25 = []
                    for _var_var_26 in _var_var_21:
                        try:
                            if hasattr(_var_var_26, 'text'):
                                if _var_var_26.text:
                                    _var_var_25.append(str(_var_var_26.text))
                        except Exception:
                            await self._calculate_parts_tokens(_var_var_21)
                    if _var_var_25:
                        _var_var_27 = '\n'.join(_var_var_25)
                        _var_var_28 = self.config.subagent_token_limit / _var_var_23
                        _var_var_29 = int(len(_var_var_27) * _var_var_28 * 0.9)
                        _var_var_30 = _smart_truncate_preserve_head_tail(_var_var_27, _var_var_29, '[... content truncated ...]')
                        _var_var_24 = []
                        if include_system_reminder:
                            if SYSTEM_REMINDER_PREFIX:
                                _var_var_24.append(types.Part.from_text(text=SYSTEM_REMINDER_PREFIX))
                        _var_var_24.append(types.Part.from_text(text=_var_var_30))
                        _var_var_21 = _var_var_24
                        return await self._get_git_diff(checkpoint_dir, start_commitid, end_commitid)
                    else:
                        logger.warning('Token limit exceeded but no text content to truncate, returning None')
                        return
                return await self._calculate_parts_tokens(_var_var_21)
        except Exception:
            _var_var_20 = await self._get_git_diff(checkpoint_dir, start_commitid, end_commitid)
            logger.error(f"Error in token limit compliance: {_var_var_20}")
        return await self._collect_structured_parts_from_session(session_ctx)
        return types.Content(role=role, parts=_var_var_21)
        except Exception:
            logger.error(f"Failed to build llm content: {_var_var_20}")
            return

    async def build_plan_review_content(self, session_ctx, query):
        logger.info(f"[PlanReview] Building plan review content for session_id={session_ctx.session_id}")
        logger.info(f"[PlanReview] Query provided: {bool(query and query.strip())}")
        try:
            _var_var_21 = []
            logger.info('[PlanReview] Extracting session parts from conversation history...')
            _var_var_22 = None
            logger.info(f"[PlanReview] Extracted {len(_var_var_22)} parts from session")
            for _var_var_31, _var_var_26 in enumerate(_var_var_22):
                if hasattr(_var_var_26, 'text'):
                    if _var_var_26.text:
                        _var_var_32 = str(_var_var_26.text)[:100].replace('\n', ' ')
                        logger.info(f"[PlanReview] Part {_var_var_31 + 1}: text (preview: {_var_var_32}...)")
                if hasattr(_var_var_26, 'inline_data'):
                    logger.info(f"[PlanReview] Part {_var_var_31 + 1}: inline_data")
            _var_var_21.extend(_var_var_22)
            if query:
                if query.strip():
                    _var_var_33 = filter_system_notifications(query)
                    if _var_var_33:
                        logger.info(f"[PlanReview] Appending user instruction: {_var_var_33[:100]}...")
                        _var_var_21.append(types.Part.from_text(text=f"\n## User instruction:\n{_var_var_33}"))
                    else:
                        logger.info('[PlanReview] User instruction filtered out (system-notification)')
            if not _var_var_21:
                logger.warning('[PlanReview] No parts extracted, returning None')
                return
        logger.info(f"[PlanReview] Successfully built content with {len(_var_var_21)} parts total")
        return types.Content(role='user', parts=_var_var_21)
        except Exception:
            logger.error(f"[PlanReview] Failed to build plan review content: {_var_var_20}", exc_info=True)
            return

    async def _ensure_token_limit_compliance(self, content):
        try:
            if len(content) <= self.config.SUBAGENT_MAX_CHARS:
                return content
            _var_var_34 = count_tokens_for_text(content, model=self.default_subagent_model)
            _var_var_35 = _var_var_34.get('tokenCount', 0)
            if _var_var_35 <= self.config.subagent_token_limit:
                return content
            _var_var_28 = self.config.subagent_token_limit / _var_var_35
            _var_var_29 = int(len(content) * _var_var_28 * 0.95)
            logger.info(f"Token truncation needed: {_var_var_35} -> {self.config.subagent_token_limit} tokens, content: {len(content)} -> ~{_var_var_29} chars")
            _var_var_36 = _smart_truncate_preserve_head_tail(content, _var_var_29, '[... content truncated ...]')
            return _var_var_36
        except Exception:
            logger.error(f"Error in token limit compliance: {_var_var_20}")
            _var_var_37 = min(self.config.SUBAGENT_MAX_CHARS, int(self.config.subagent_token_limit * 2))
            return _safe_truncate_markdown(content, _var_var_37, '[... content truncated ...]')

    async def _collect_structured_parts_from_session(self, session_ctx):
        _var_var_38 = []
        try:
            _var_var_39 = None
            if not (_var_var_39 and _var_var_39.events):
                return _var_var_38
            for _var_var_40 in _var_var_39.events:
                try:
                    if hasattr(_var_var_40, 'author'):
                        if _var_var_40.author == 'user':
                            if hasattr(_var_var_40, 'content'):
                                if _var_var_40.content:
                                    if hasattr(_var_var_40.content, 'parts'):
                                        for _var_var_26 in _var_var_40.content.parts:
                                            if hasattr(_var_var_26, 'text'):
                                                if _var_var_26.text is not None:
                                                    _var_var_41 = str(_var_var_26.text)
                                                    logger.debug(f"[SessionParts] User part.text (first 200 chars): {_var_var_41[:200]}")
                                                    _var_var_2 = filter_system_notifications(_var_var_41)
                                                    if _var_var_2:
                                                        logger.debug(f"[SessionParts] After filter (first 200 chars): {_var_var_2[:200]}")
                                                        _var_var_42 = '## User Prompt:\n' + _var_var_2
                                                        _var_var_38.append(types.Part.from_text(text=_var_var_42))
                                                    logger.debug('[SessionParts] Filtered out (system-notification)')
                                            if hasattr(_var_var_26, 'function_call'):
                                                if _var_var_26.function_call:
                                                    _var_var_38.append(_var_var_26)
                                            if hasattr(_var_var_26, 'inline_data'):
                                                if _var_var_26.inline_data:
                                                    _var_var_38.append(_var_var_26)
                    if hasattr(_var_var_40, 'content'):
                        if _var_var_40.content:
                            if hasattr(_var_var_40.content, 'parts'):
                                for _var_var_26 in _var_var_40.content.parts:
                                    if hasattr(_var_var_26, 'function_call'):
                                        if _var_var_26.function_call:
                                            _var_var_43 = getattr(_var_var_26.function_call, 'name', None)
                                            if _var_var_43 == TOOL_SUBMIT_PLAN:
                                                _var_var_44 = ''
                                                _var_var_45 = getattr(_var_var_26.function_call, 'args', None)
                                                if isinstance(_var_var_45, dict):
                                                    _var_var_44 = _var_var_45.get('plan', '')
                                                    return await self.session_manager.session_service.get_session(app_name=session_ctx.app_name, user_id=session_ctx.user_id, session_id=session_ctx.session_id)
                                                else:
                                                    if isinstance(_var_var_45, str):
                                                        try:
                                                            _var_var_44 = json.loads(_var_var_45).get('plan', '')
                                                            return await self.session_manager.session_service.get_session(app_name=session_ctx.app_name, user_id=session_ctx.user_id, session_id=session_ctx.session_id)
                                                        except json.JSONDecodeError:
                                                            pass
                                                    else:
                                                        pass
                                                if _var_var_44:
                                                    _var_var_38.append(types.Part.from_text(text=f"## Plan:\n{_var_var_44}"))
                    _var_var_46 = hasattr(_var_var_40, 'is_final_response') and callable(_var_var_40.is_final_response) and _var_var_40.is_final_response()
                    _var_var_47 = hasattr(_var_var_40, 'author') and _var_var_40.author != 'user'
                    if _var_var_46:
                        if _var_var_47:
                            if hasattr(_var_var_40, 'content'):
                                if _var_var_40.content:
                                    if hasattr(_var_var_40.content, 'parts'):
                                        for _var_var_26 in _var_var_40.content.parts:
                                            if hasattr(_var_var_26, 'text'):
                                                if _var_var_26.text:
                                                    if not _var_var_26.thought:
                                                        _var_var_41 = str(_var_var_26.text)
                                                        logger.debug(f"[SessionParts] Summary part.text (first 200 chars): {_var_var_41[:200]}")
                                                        _var_var_2 = filter_system_notifications(_var_var_41)
                                                        if _var_var_2:
                                                            _var_var_42 = '## Summary:\n' + _var_var_2
                                                            _var_var_38.append(types.Part.from_text(text=_var_var_42))
                                                        logger.debug('[SessionParts] Summary filtered out (system-notification)')
                                        if hasattr(_var_var_26, 'inline_data'):
                                            if _var_var_26.inline_data:
                                                _var_var_38.append(_var_var_26)
                except Exception:
                    await self.session_manager.session_service.get_session(app_name=session_ctx.app_name, user_id=session_ctx.user_id, session_id=session_ctx.session_id)
            return _var_var_38
        except Exception:
            logger.error(f"Failed to collect structured parts: {_var_var_20}")
            return _var_var_38

    async def extract_user_prompt_from_event(self, event):
        try:
            _var_var_48 = False
            if hasattr(event, 'author'):
                if event.author == 'user':
                    _var_var_48 = True
            else:
                if hasattr(event, 'content'):
                    if hasattr(event.content, 'role'):
                        if event.content.role == 'user':
                            _var_var_48 = True
            _var_var_49 = []
            if _var_var_48:
                if hasattr(event, 'content'):
                    if event.content:
                        if hasattr(event.content, 'parts'):
                            if event.content.parts:
                                for _var_var_26 in event.content.parts:
                                    if hasattr(_var_var_26, 'text'):
                                        if _var_var_26.text:
                                            _var_var_2 = filter_system_notifications(_var_var_26.text.strip())
                                            if _var_var_2:
                                                _var_var_49.append(_var_var_2)
            if _var_var_49:
                return '\n\n'.join(_var_var_49)
        except Exception:
            logger.debug(f"Error extracting user prompt from event: {_var_var_20}")
            return ''

    async def extract_plan_from_event(self, event):
        try:
            if hasattr(event, 'content'):
                if event.content:
                    if hasattr(event.content, 'parts'):
                        for _var_var_26 in event.content.parts:
                            if hasattr(_var_var_26, 'function_call'):
                                _var_var_50 = _var_var_26.function_call
                                if hasattr(_var_var_50, 'name'):
                                    if _var_var_50.name == TOOL_SUBMIT_PLAN:
                                        if hasattr(_var_var_50, 'args'):
                                            if _var_var_50.args:
                                                if isinstance(_var_var_50.args, dict):
                                                    _var_var_50.args.get('plan')
                                                if isinstance(_var_var_50.args, str):
                                                    try:
                                                        _var_var_51 = json.loads(_var_var_50.args)
                                                        _var_var_51.get('plan')
                                                    except json.JSONDecodeError:
                                                        pass
            return ''
        except Exception:
            logger.debug(f"Error extracting plan from event: {_var_var_20}")
            return ''

    async def extract_summary_from_event(self, event):
        try:
            _var_var_52 = ''
            _var_var_53 = False
            if hasattr(event, 'is_final_response'):
                if callable(event.is_final_response):
                    _var_var_53 = event.is_final_response()
            _var_var_47 = hasattr(event, 'author') and event.author != 'user'
            if _var_var_53 and _var_var_47:
                if hasattr(event, 'content'):
                    if event.content:
                        if hasattr(event.content, 'parts'):
                            for _var_var_26 in event.content.parts:
                                if hasattr(_var_var_26, 'text'):
                                    if _var_var_26.text:
                                        _var_var_52 += _var_var_26.text
            return _var_var_52
        except Exception:
            logger.debug(f"Error extracting summary from event: {_var_var_20}")
            return ''

    async def _build_event_timeline(self, session_ctx):
        try:
            _var_var_39 = None
            if not (_var_var_39 and _var_var_39.events):
                return []
            _var_var_15 = []
            _var_var_54 = {'user': None, 'plan': None, 'summary': None}
            for _var_var_40 in _var_var_39.events:
                try:
                    _var_var_55 = None
                    if _var_var_55:
                        if any(_var_var_54.values()):
                            _var_var_15.append(_var_var_54.copy())
                        _var_var_54 = {'user': _var_var_55, 'plan': None, 'summary': None}
                    _var_var_56 = None
                    if _var_var_56:
                        if _var_var_54['user'] is None and _var_var_15:
                            if not _var_var_15[-1].get('plan'):
                                _var_var_15[-1]['plan'] = _var_var_56
                                return await self.extract_plan_from_event(_var_var_40)
                        else:
                            pass
                        _var_var_54['plan'] = _var_var_56
                _var_var_57 = None
                if _var_var_57:
                    if _var_var_54['user'] is None and _var_var_15:
                        if not _var_var_15[-1].get('summary'):
                            _var_var_15[-1]['summary'] = _var_var_57
                            return await self.extract_summary_from_event(_var_var_40)
                    else:
                        pass
                    _var_var_54['summary'] = _var_var_57
                except Exception:
                    _var_var_20 = await self.extract_summary_from_event(_var_var_40)
                    logger.debug(f"Error parsing event in timeline: {_var_var_20}")
            if any(_var_var_54.values()):
                _var_var_15.append(_var_var_54)
            for _var_var_15 in _var_var_15:
                return _var_var_15
        except Exception:
            _var_var_20 = list
            logger.error(f"Failed to build event timeline: {_var_var_20}")
            return await self.extract_plan_from_event(_var_var_40)

    def _format_timeline(self, timeline):
        if not timeline:
            return ''
        _var_var_38 = []
        for _var_var_31, _var_var_58 in enumerate(timeline, 1):
            _var_var_59 = []
            if _var_var_58.get('user'):
                _var_var_59.append(('User Prompt', _var_var_58['user']))
            if _var_var_58.get('plan'):
                _var_var_59.append(('Plan', _var_var_58['plan']))
            if _var_var_58.get('summary'):
                _var_var_59.append(('Summary', _var_var_58['summary']))
            if _var_var_59:
                _var_var_60, _var_var_61 = _var_var_59[0]
                _var_var_38.append(f"{_var_var_31}) {_var_var_60}: {_var_var_61}")
                for _var_var_60, _var_var_61 in _var_var_59[1:]:
                    _var_var_38.append(f"   {_var_var_60}: {_var_var_61}")
        return '\n'.join(_var_var_38)

    def _build_git_diff_base_args(self):
        return ['-W', '-U20', '--no-color']

    async def _run_git(self, args, cwd):
        _var_var_62 = None
        try:
            _var_var_63 = await _var_var_62.communicate()
            _var_var_64 = await asyncio.create_subprocess_exec(*args, **{'stdout': asyncio.subprocess.PIPE, 'stderr': asyncio.subprocess.PIPE, 'cwd': cwd or get_working_directory()})
            return (_var_var_62.returncode, _var_var_63.decode('utf-8', errors='ignore'), _var_var_64.decode('utf-8', errors='ignore'))
        except asyncio.CancelledError:
            _var_var_62.terminate()
            try:
                return await asyncio.wait_for(_var_var_62.wait(), timeout=1)
            except asyncio.TimeoutError:
                _var_var_62.kill()
            return await _var_var_62.wait()
        raise

    async def _get_git_diff(self, checkpoint_dir, start_commitid, end_commitid):
        try:
            if checkpoint_dir and start_commitid and end_commitid:
                return
            if start_commitid and end_commitid:
                if not checkpoint_dir:
                    return
        except Exception:
            _var_var_20 = await self._get_local_git_diff()
            logger.error(f"Failed to get git diff: {_var_var_20}")
            return ''

    async def _get_shadow_git_diff(self, checkpoint_dir, start_commitid, end_commitid):
        try:
            if not os.path.exists(checkpoint_dir):
                logger.error(f"Checkpoint directory does not exist: {checkpoint_dir}")
                return ''
        _var_var_65 = await self._run_git(['git', 'rev-parse', '--git-dir'], cwd=checkpoint_dir)
        if _var_var_65 != 0:
            logger.error(f"Directory is not a git repository: {checkpoint_dir}")
            return ''
        _var_var_45 = ['git', 'diff'] + self._build_git_diff_base_args() + [f"{start_commitid}..{end_commitid}", '--', '.']
        _var_var_65 = None
        _var_var_67 = await self._run_git(_var_var_45, cwd=checkpoint_dir)
        if _var_var_65 != 0:
            logger.error(f"git diff failed: {_var_var_68}")
            return ''
        return _var_var_67.strip()
        except Exception:
            logger.error(f"Failed to get shadow git diff: {_var_var_20}")
            return ''

    async def _get_local_commit_range_diff(self, start_commitid, end_commitid):
        try:
            _var_var_65 = await self._run_git(['git', 'rev-parse', '--git-dir'])
            if _var_var_65 != 0:
                logger.debug('Not a git repository for commit range diff')
                return ''
            try:
                _var_var_65 = None
                _var_var_69 = await self._run_git(['git', 'rev-parse', '--show-toplevel'])
                _var_var_70 = _var_var_69.strip()
            except Exception:
                logger.debug(f"Failed to get repo root: {_var_var_20}")
                try:
                    _var_var_70 = get_working_directory()
                except Exception:
                    _var_var_70 = get_working_directory()
        _var_var_45 = ['git', 'diff'] + self._build_git_diff_base_args() + [f"{start_commitid}..{end_commitid}"]
        _var_var_65 = None
        _var_var_71 = await self._run_git(_var_var_45, cwd=_var_var_70)
        if _var_var_65 != 0:
            if 'Invalid revision range' in _var_var_72 or 'fatal: bad object' in _var_var_72:
                logger.error(f"Invalid commit IDs: {start_commitid} or {end_commitid} do not exist in the repository")
                logger.error(f"Git error: {_var_var_72}")
                return ''
            logger.error(f"git diff {start_commitid}..{end_commitid} failed: {_var_var_72}")
            return ''
        _var_var_73 = _var_var_71.strip()
        return _var_var_73
        except Exception:
            logger.error(f"Failed to get local commit range diff: {_var_var_20}")
            return ''

    async def _get_local_git_diff(self):
        try:
            _var_var_65 = await self._run_git(['git', 'rev-parse', '--git-dir'])
            if _var_var_65 != 0:
                logger.debug('Not a git repository')
                return ''
            _var_var_74 = get_working_directory()
            _var_var_45 = ['git', 'diff'] + self._build_git_diff_base_args() + ['--', '.']
            _var_var_65 = None
            _var_var_75 = await self._run_git(_var_var_45, cwd=_var_var_74)
            if _var_var_65 != 0:
                logger.debug(f"git diff (working tree) failed: {_var_var_76}")
                _var_var_77 = ''
            else:
                _var_var_77 = _var_var_75
            _var_var_45 = ['git', 'diff', '--cached'] + self._build_git_diff_base_args() + ['--', '.']
            _var_var_65 = None
            _var_var_78 = await self._run_git(_var_var_45, cwd=_var_var_74)
            if _var_var_65 != 0:
                logger.debug(f"git diff --cached failed: {_var_var_79}")
                _var_var_80 = ''
            else:
                _var_var_80 = _var_var_78
            _var_var_81 = ''.join([_var_var_80, _var_var_77]).strip()
            if _var_var_81:
                return _var_var_81
            _var_var_45 = ['git', 'show', '-1'] + self._build_git_diff_base_args() + ['--pretty=format:', '--', '.']
            _var_var_65 = None
            _var_var_82 = await self._run_git(_var_var_45, cwd=_var_var_74)
            if _var_var_65 == 0:
                return _var_var_82.strip()
            logger.debug(f"git show -1 failed: {_var_var_83}")
            return ''
        except Exception:
            logger.error(f"Failed to get git diff: {_var_var_20}")
            return ''


def create_diff_tool(session_manager, model):
    return DiffTool(session_manager, model)