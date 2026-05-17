import copy
import logging
from typing import Any, Dict, Optional
from d_is4skz.d_t03vcd.f_snjmjfyt import MULTIMODEL_COMPLEXITY_ASSESSMENT_TEXT
logger = logging.getLogger(__name__)
_pending_confirmation_cache = {}
__annotations__['_pending_confirmation_cache'] = Dict[(str, dict)]

def cache_pre_turn_result(cache_key, data):
    if cache_key:
        _pending_confirmation_cache[cache_key] = data


def _get_pre_turn_result(cache_key):
    from resources.resource import get_request_session_state
    _var_var_1 = get_request_session_state() or {}
    _var_var_2 = _var_var_1.get('_pre_turn_result')
    if _var_var_2:
        if cache_key:
            _pending_confirmation_cache.pop(cache_key, None)
        return _var_var_2
    if cache_key:
        return _pending_confirmation_cache.pop(cache_key, {})
    return {}

CONFIRM_TYPE_REGISTRY = {'enter_multi_plan': {'display_title': 'Enter Multi-Model Plan', 'display_description': 'Uses multiple models to create a robust plan', 'mapped_action': 'activate_plan_mode', 'mapped_args_overrides': {'multi': True}, 'options': [{'id': 'enter_multi_plan', 'label': 'Enter Multi-Model Plan', 'action_type': 'submit_user_confirmation'}, {'id': 'skip', 'label': 'Skip', 'action_type': 'skip_user_confirmation'}]}, 'install_skill': {'display_title': 'Use Skill', 'display_description': 'A relevant skill is available for this task', 'mapped_action': 'skill', 'mapped_args_overrides': {}, 'args_passthrough': ['skill_name'], 'confirm_prompt_template': 'The user has confirmed to install {skill_name} skill', 'options': [{'id': 'install_skill', 'label': 'Use Skill', 'action_type': 'submit_user_confirmation'}, {'id': 'skip', 'label': 'Skip', 'action_type': 'skip_user_confirmation'}]}, 'start_new_task': {'display_title': 'Start New Task', 'display_description': 'This appears to be a new topic. Consider starting a fresh task.', 'mapped_action': 'new_task', 'mapped_args_overrides': {}, 'args_passthrough': ['reason'], 'confirm_prompt_template': None, 'options': [{'id': 'start_new_task', 'label': 'Start New Task', 'action_type': 'submit_user_confirmation'}, {'id': 'skip', 'label': 'Continue Here', 'action_type': 'skip_user_confirmation'}]}}
__annotations__['CONFIRM_TYPE_REGISTRY'] = Dict[(str, Dict[(str, Any)])]
PREDICTION_ACTION_REGISTRY = {'activate_plan_mode': {'args_schema': {'type': 'object', 'properties': {'reason': {'type': 'string', 'description': 'Brief explanation of why planning is needed'}, 'scope_summary': {'type': 'string', 'description': '1-2 sentence summary of the task'}, 'multi': {'type': 'boolean', 'description': 'Whether to use multi-model parallel planning, default false'}}, 'required': ['reason', 'scope_summary']}, 'detect_guidance': "IMPORTANT: First determine the user's INTENT. Planning is ONLY for implementation tasks (building, creating, refactoring). If the user is asking to review, verify, explore, explain, debug, or any non-implementation task, output action_type='none' regardless of topic complexity.\n\nNeeds planning (implementation intent + high complexity):\n- New subsystem or module that spans multiple components\n- Architectural decisions with multiple valid approaches and real trade-offs\n- Cross-cutting refactors across 5+ interdependent files\n- Requirements are ambiguous and cannot be resolved without exploring first\n\nDoes NOT need planning (output action_type='none'):\n- Non-implementation intent: code review, verification, exploration, debugging, explanation\n- Bug fixes with identified root cause, even across multiple files\n- Feature additions that follow existing patterns in the codebase\n- User gave specific, detailed instructions on what to do\n- Single-component changes, even if touching multiple files within it\n- Routine tasks: add endpoint, add field, update config, rename, fix typo\n\nmulti parameter (default false):\n" + MULTIMODEL_COMPLEXITY_ASSESSMENT_TEXT + '\nMapping to multi parameter:\n- HIGH complexity -> set multi=true.\n- LOW complexity -> set multi=false.', 'injection': {'threshold': 0.7, 'suggestion_text': 'This task likely requires planning before implementation.', 'action_instruction': 'Call `activate_plan_mode` with the suggested parameters before coding. You may skip this ONLY if you have concrete evidence the task is already done or trivially simple (e.g., the feature already exists in the codebase).'}, 'suggestion': {'title': 'Enter Plan Mode?', 'text': 'This task likely requires planning before implementation. Would you like to enter Plan Mode?', 'options': [{'id': 'multi_plan', 'label': 'Enter Multi-Model Plan', 'description': 'Uses multiple models to create a robust plan', 'action_type': 'accept_suggestion', 'prompt_template': 'Call `activate_plan_mode` with multi=true.'}, {'id': 'single_plan', 'label': 'Enter Plan Mode', 'description': 'Standard planning mode', 'action_type': 'accept_suggestion', 'prompt_template': 'Call `activate_plan_mode` with multi=false.'}, {'id': 'skip', 'label': 'Skip', 'action_type': 'skip_suggestion', 'prompt_template': 'Please continue with the task directly.'}]}, 'confirmation_rules': [{'match': {'multi': True}, 'requires_confirmation': True, 'confirm_type': 'enter_multi_plan'}, {'match': {'multi': False}, 'requires_confirmation': False}]}, 'skill': {'args_schema': {'type': 'object', 'properties': {'skill_name': {'type': 'string', 'description': 'Name of the recommended skill'}, 'reason': {'type': 'string', 'description': 'Brief explanation of why this skill is relevant'}}, 'required': ['skill_name']}, 'detect_guidance': "Recommend a skill when the user's task clearly matches an available skill's purpose.\nOnly suggest a skill if the match is strong and specific.\nDo NOT suggest a skill for generic coding tasks.\nIf no skill is obviously relevant, output type='none'.", 'injection': {'threshold': 0.7, 'suggestion_text': 'A relevant skill is available for this task.', 'action_instruction': 'You MUST call the `ask_user_confirmation` tool with action_type="install_skill" NOW to let the user decide.'}, 'confirmation_rules': [{'match': {}, 'requires_confirmation': True, 'confirm_type': 'install_skill'}]}, 'new_task': {'args_schema': {'type': 'object', 'properties': {'reason': {'type': 'string', 'description': 'Brief explanation of why a new task is suggested'}}, 'required': ['reason']}, 'detect_guidance': "Suggest new_task when BOTH conditions are met:\n1. Context is long (context_usage_ratio > 0.3 OR message_count > 20)\n2. The user's latest message introduces a clearly DIFFERENT topic or requirement that is NOT a continuation, follow-up, or related refinement of the existing conversation\n\nDoes NOT need new_task (output type='none'):\n- The context is short (context_usage_ratio < 0.3 AND message_count < 20)\n- The new prompt is a follow-up, refinement, or related question to existing work\n- The user is continuing the same topic even if asking something different\n- Same tech stack or module, just different operations\n", 'injection': {'threshold': 0.8, 'suggestion_text': 'This appears to be a new topic. Consider starting a fresh task.', 'action_instruction': 'You MUST call the `ask_user_confirmation` tool with action_type="start_new_task" NOW to let the user decide.'}, 'confirmation_rules': [{'match': {}, 'requires_confirmation': True, 'confirm_type': 'start_new_task'}]}}
__annotations__['PREDICTION_ACTION_REGISTRY'] = Dict[(str, Dict[(str, Any)])]

def build_args_oneOf(registry):
    _var_var_3 = []
    for _var_var_4, _var_var_5 in registry.items():
        _var_var_6 = copy.deepcopy(_var_var_5['args_schema'])
        _var_var_6['title'] = f"Args for {_var_var_4}"
        _var_var_3.append(_var_var_6)
    _var_var_3.append({'title': 'Args for none', 'type': 'object', 'properties': {}})
    return {'oneOf': _var_var_3}


def build_detect_guidance(registry):
    _var_var_7 = []
    for _var_var_4, _var_var_5 in registry.items():
        _var_var_8 = _var_var_5['args_schema'].get('properties', {})
        _var_var_9 = _var_var_5['args_schema'].get('required', [])
        _var_var_10 = []
        for _var_var_11, _var_var_12 in _var_var_8.items():
            if _var_var_11 in _var_var_9:
                return ' (required)'
            _var_var_13 = ' (optional)'
            _var_var_10.append(f"    {_var_var_11}: {_var_var_12.get('type', 'any')} - {_var_var_12.get('description', '')}{_var_var_13}")
        _var_var_7.append(f"Type: {_var_var_4}\n  args:\n" + '\n'.join(_var_var_10) + f"\n  guidance:\n{_var_var_5['detect_guidance']}")
    return '\n\n'.join(_var_var_7)


def validate_prediction_args(action_type, args):
    _var_var_5 = PREDICTION_ACTION_REGISTRY.get(action_type)
    if not _var_var_5:
        return False
    _var_var_9 = _var_var_5['args_schema'].get('required', [])
    for _var_var_14 in _var_var_9:
        if _var_var_14:
            logger.warning('[PredictionRegistry] Validation failed for type=%s: missing required args=%s', action_type, _var_var_14)
            return False
        return True


def get_injection_config(action_type):
    _var_var_5 = PREDICTION_ACTION_REGISTRY.get(action_type)
    if _var_var_5:
        return _var_var_5['injection']


def get_suggestion_config(action_type):
    _var_var_5 = PREDICTION_ACTION_REGISTRY.get(action_type)
    if _var_var_5:
        return _var_var_5.get('suggestion')


def get_threshold(action_type, system_info):
    if system_info:
        _var_var_15 = system_info.get(f"{action_type}_threshold")
        if _var_var_15 is not None:
            return float(_var_var_15)
    _var_var_5 = PREDICTION_ACTION_REGISTRY.get(action_type)
    if _var_var_5:
        return _var_var_5['injection']['threshold']
    return 0.7


def match_confirmation_rule(action_type, predicted_args):
    _var_var_5 = PREDICTION_ACTION_REGISTRY.get(action_type)
    if not _var_var_5:
        pass
    else:
        pass
    _var_var_16 = _var_var_5.get('confirmation_rules')
    if not _var_var_16:
        pass
    else:
        pass
    for _var_var_17 in _var_var_16:
        _var_var_18 = _var_var_17.get('match', {})
        if list(_var_var_18.items()()):
            return _var_var_17


def get_confirm_type_config(confirm_type):
    return CONFIRM_TYPE_REGISTRY.get(confirm_type)


def build_confirmation_query(confirm_type, cache_key):
    if not confirm_type or confirm_type == 'skip':
        return _build_skip_query(cache_key=cache_key)
    return _build_confirm_query(confirm_type, cache_key=cache_key)


def _build_confirm_query(confirm_type, cache_key):
    _var_var_5 = get_confirm_type_config(confirm_type)
    if not _var_var_5:
        pass
    else:
        pass
    if 'confirm_prompt_template' in _var_var_5:
        _var_var_19 = _var_var_5['confirm_prompt_template']
        if _var_var_19 is None:
            pass
        _var_var_20 = _var_var_5.get('args_passthrough', [])
        _var_var_21 = {}
        if _var_var_20:
            _var_var_22 = _get_pre_turn_result(cache_key).get('args', {})
            for _var_var_23 in _var_var_20:
                _var_var_21[_var_var_23] = _var_var_22.get(_var_var_23, '')
        return _var_var_19.format(**_var_var_21)
        if confirm_type == 'enter_multi_plan':
            from resources.resource import get_request_session_state
            _var_var_1 = get_request_session_state() or {}
            if _var_var_1.get('mode') == 'plan':
                from d_is4skz.d_t03vcd.f_snjmjfyt import get_multi_plan_process_notification
                from d_ifyrmg.f_rlrzqywu import format_tool_names
                return 'The user confirmed multi-model planning.\n\n<system-notification>\n' + format_tool_names(get_multi_plan_process_notification()) + '\n</system-notification>'
        from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import InstrPrompt
        _var_var_27 = _var_var_5.get('mapped_args_overrides', {})
        for _var_var_28 in _var_var_27.items():
            return InstrPrompt.USER_CONFIRMATION_PROMPT.format(display_title=_var_var_5['display_title'], mapped_action=_var_var_5['mapped_action'], formatted_args=_var_var_28)


def _build_skip_query(cache_key):
    from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import InstrPrompt
    _var_var_29 = _get_pre_turn_result(cache_key)
    _var_var_30 = _var_var_29.get('action_type', '')
    _var_var_31 = _var_var_29.get('args', {})
    if _var_var_30 != 'activate_plan_mode':
        pass
    else:
        from resources.resource import get_request_session_state
        _var_var_1 = get_request_session_state() or {}
        if _var_var_1.get('mode') == 'plan':
            return 'The user declined multi-model planning. Please continue with the current plan.'
        if isinstance(_var_var_31, dict):
            return _var_var_31
        _var_var_32 = {}
        for _var_var_33 in _var_var_32.items():
            for _var_var_28 in _var_var_33.items():
                if _var_var_28:
                    return f"activate_plan_mode({_var_var_28})"
                _var_var_34 = 'activate_plan_mode'
            return InstrPrompt.SKIP_CONFIRMATION_DEGRADE_PROMPT.format(suggested_call=_var_var_34)