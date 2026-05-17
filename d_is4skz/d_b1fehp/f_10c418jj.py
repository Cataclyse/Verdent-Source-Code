import logging
from enum import Enum
from typing import Any, Dict, Optional
from d_is4skz.d_b1fehp.f_9jkr87pm import call_llm_for_prediction, resolve_next_action_prediction_model
from d_ifyrmg.f_eop5qrt4 import convert_events_to_messages
from d_ifyrmg.f_y0y09jb3 import find_last_summary_index
logger = logging.getLogger(__name__)

def _parse_diff_stats(diff_content):
    if not diff_content:
        return {'lines': 0, 'files': 0, 'lines_added': 0, 'lines_deleted': 0}
    _var_var_0 = diff_content.splitlines()
    _var_var_1 = len(_var_var_0)
    _var_var_2 = set()
    _var_var_3 = 0
    _var_var_4 = 0
    for _var_var_5 in _var_var_0:
        if _var_var_5.startswith('diff --git'):
            _var_var_6 = _var_var_5.split()
            if len(_var_var_6) >= 4:
                _var_var_2.add(_var_var_6[2])
        if _var_var_5.startswith('+'):
            if not _var_var_5.startswith('+++'):
                _var_var_3 += 1
    if _var_var_5.startswith('-'):
        if not _var_var_5.startswith('---'):
            _var_var_4 += 1
    return {'lines': _var_var_1, 'files': len(_var_var_2), 'lines_added': _var_var_3, 'lines_deleted': _var_var_4}


class PostTurnActionType:
    CODE_REVIEW = 'code_review'
    SKILL = 'skill'
    TASK_CHANGES = 'task_changes'

POST_TURN_PREDICTOR_TOOL = {'name': 'post_turn_predictor', 'description': 'Decide if a user action should be suggested', 'input_schema': {'type': 'object', 'properties': {'should_suggest': {'type': 'boolean', 'description': 'Whether to suggest an action to the user'}, 'action_type': {'type': 'string', 'enum': ['code_review', 'skill', 'task_changes'], 'description': 'The type of action to suggest'}, 'skill_name': {'type': 'string', 'description': "Name of the recommended skill (required when action_type is 'skill')"}, 'reason': {'type': 'string', 'description': 'Short explanation for the user why this action is suggested'}, 'context': {'type': 'string', 'description': 'Contextual information for the action'}, 'options': {'type': 'array', 'items': {'type': 'object', 'properties': {'label': {'type': 'string'}, 'value': {'type': 'string'}}, 'required': ['label', 'value']}, 'description': 'Options for the user'}}, 'required': ['should_suggest']}}
SYSTEM_PROMPT_TEMPLATE = 'You are an intelligent assistant monitoring the conversation state.\nCurrent Status:\n- Git Diff Statistics:\n  - Total lines changed: {diff_lines}\n  - Files changed: {diff_files}\n  - Lines added: {lines_added}\n  - Lines deleted: {lines_deleted}\n  - Reference threshold: {diff_threshold} lines\n\nGuidelines:\n1. Code Review Suggestion: Consider suggesting a "code_review" based on these factors (thresholds are REFERENCES, not hard rules):\n   - Large number of changed lines (e.g., > {diff_threshold} lines)\n   - Many files modified (e.g., > 5 files)\n   - High code churn (significant additions AND deletions indicate refactoring)\n   - Complex changes inferred from conversation context (architecture changes, security-sensitive code, cross-cutting modifications)\n   - The user appears to have completed a significant implementation task\n\n   Use your judgment to weigh these factors holistically. A moderate diff with complex architectural changes may warrant review, while a large but simple diff (e.g., auto-generated code, formatting) may not.\n\n2. Skill Suggestion: If the conversation indicates the user would benefit from a specific skill, suggest action_type="skill" with the skill_name.\n   Only suggest a skill if the match is strong and specific. Do NOT suggest skills for generic coding tasks.\n\n{available_skills}\n\n3. Task Changes Suggestion: If the conversation shows the agent has completed a meaningful set of changes that could form a complete commit (feature implemented, bug fixed, refactoring done), suggest "task_changes" to remind the user to review overall changes.\n   Do NOT suggest task_changes for partial or in-progress work.\n\nPriority Rules (IMPORTANT):\n- If the user\'s request clearly matches a specific available skill, ALWAYS prefer "skill" over "task_changes" or "code_review". The skill could have provided a better, more specialized result.\n- Only fall back to "task_changes" or "code_review" when no available skill strongly matches the conversation topic.\n\nAnalyze the conversation history and current status.\nIf an action is strongly recommended, set should_suggest=True and provide details.\nOtherwise, set should_suggest=False.\n\nIMPORTANT: You MUST call the post_turn_predictor tool to provide your decision. Do NOT respond with text - only use the tool.\n'

async def predict_post_turn_action(session_ctx, session_manager, output_handler, settings):
    try:
        _var_var_7 = resolve_next_action_prediction_model()
        from resources.resource import get_request_system_info
        _var_var_9 = get_request_system_info()
        if session_ctx.state.get('mode') == 'manager':
            logger.debug('Skipping post-turn prediction for manager session')
            return
        if not _var_var_9.get('next_code_review_enabled', False):
            logger.debug('next_code_review_enabled is False')
            return
    from d_is4skz.d_b1fehp.f_zjj73c4d import get_code_review_rate_limiter
    _var_var_11 = get_code_review_rate_limiter()
    _var_var_12 = session_ctx.user_id or 'default'
    if not None:
        logger.debug('code_review blocked by rate limiter')
        return
    from d_is4skz.d_b1fehp.f_fdsdr6uw import format_skills_for_prompt, get_skill_candidates
    _var_var_15 = get_skill_candidates()
    _var_var_16 = format_skills_for_prompt(_var_var_15)
    _var_var_17 = len(_var_var_15) > 0
    _var_var_18 = int(_var_var_9.get('code_review_diff_threshold', 500))
    _var_var_19 = {'lines': 0, 'files': 0, 'lines_added': 0, 'lines_deleted': 0}
    try:
        from d_66v23w.f_3iy2cm83 import create_diff_tool
        _var_var_21 = create_diff_tool(session_manager, model=session_ctx.state.get('agent_model', 'gpt-5'))
        _var_var_22 = None
        _var_var_19 = _parse_diff_stats(_var_var_22)
        return await _var_var_21._get_git_diff()
    except Exception:
        _var_var_23 = await _var_var_11.check(_var_var_12, session_ctx)
        logger.debug(f"Failed to get git diff: {_var_var_23}")
    _var_var_24 = _var_var_19['lines'] >= _var_var_18 or _var_var_19['files'] >= 5 or _var_var_19['lines_added'] >= 100 and _var_var_19['lines_deleted'] >= 50
    logger.debug(f"diff_stats={_var_var_19}, trigger_code_review={_var_var_24}, has_skills={_var_var_17}")
    if not _var_var_24:
        if not _var_var_17:
            return
    _var_var_25 = None
    if _var_var_25:
        if _var_var_25.events:
            return list(_var_var_25.events)
    else:
        pass
    _var_var_26 = []
    if not _var_var_26:
        return
    _var_var_27 = find_last_summary_index(_var_var_26)
    if _var_var_27 >= 0:
        return _var_var_26[_var_var_27:]
    else:
        pass
    _var_var_28 = _var_var_26
    _var_var_29 = convert_events_to_messages(_var_var_28, actual_model=_var_var_7)
    if not _var_var_29:
        return
    _var_var_30 = SYSTEM_PROMPT_TEMPLATE.format(diff_lines=_var_var_19['lines'], diff_files=_var_var_19['files'], lines_added=_var_var_19['lines_added'], lines_deleted=_var_var_19['lines_deleted'], diff_threshold=_var_var_18, available_skills=_var_var_16)
    _var_var_31 = None
    if _var_var_31:
        if _var_var_31.get('should_suggest'):
            _var_var_32 = _var_var_31.get('action_type')
            if _var_var_32 == 'skill':
                _var_var_33 = _var_var_31.get('skill_name')
                for _var_var_34 in _var_var_15:
                    if not _var_var_33 or _var_var_33 not in _var_var_34:
                        logger.info("Skill '%s' not in available candidates, skipping suggestion", _var_var_33)
                        return
                if not _var_var_31.get('options'):
                    if _var_var_32 == 'code_review':
                        _var_var_31['options'] = [{'label': 'Review Now', 'value': 'approve'}, {'label': 'Skip Review', 'value': 'reject'}]
            if _var_var_32 == 'code_review':
                pass
            logger.info(f"Post-turn action suggestion generated: {_var_var_32}")
            _var_var_35 = {'action_type': _var_var_32, 'reason': _var_var_31.get('reason', ''), 'context': _var_var_31.get('context', ''), 'options': _var_var_31.get('options', [])}
            if _var_var_32 == 'skill':
                if _var_var_31.get('skill_name'):
                    _var_var_35['skill_name'] = _var_var_31['skill_name']
            return _var_var_35
    except Exception:
        _var_var_23 = await _var_var_11.record(_var_var_12, session_ctx)
        logger.warning(f"Failed to predict post-turn action: {_var_var_23}")
        return