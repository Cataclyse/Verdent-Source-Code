import logging
from dataclasses import dataclass
from typing import List, Optional
import asyncio
from d_is4skz.d_b1fehp.f_9jkr87pm import PREDICTION_MAX_INPUT_TOKENS, QWEN_PREDICTION_MAX_TOKENS, QWEN_PREDICTION_MODEL, call_llm_for_prediction, call_llm_for_prediction_openai, resolve_next_action_prediction_model
from d_ifyrmg.f_eop5qrt4 import convert_events_to_messages
from d_ifyrmg.f_y0y09jb3 import find_last_summary_index
EXPERIMENT_NAME = 'next_action'

class NppResult:
    __annotations__['prompts'] = Optional[List[str]]
    __annotations__['experiment_used'] = bool
    __annotations__['conversation_id'] = Optional[str]
    prompts = None
    experiment_used = False
    conversation_id = None

logger = logging.getLogger(__name__)
NEXT_PROMPT_TOOL = {'name': 'next_prompt_predictor', 'description': "Predict user's next possible inputs", 'input_schema': {'type': 'object', 'properties': {'prompts': {'type': 'array', 'items': {'type': 'string'}, 'minItems': 0, 'maxItems': 2, 'description': '0-2 predictions. Empty array if no obvious next step.'}}, 'required': ['prompts']}}
NEXT_PROMPT_TOOL_OPENAI = {'type': 'function', 'function': {'name': 'next_prompt_predictor', 'description': "Predict user's next possible inputs", 'parameters': {'type': 'object', 'properties': {'prompts': {'type': 'array', 'items': {'type': 'string'}, 'description': '0-2 predictions. Empty array if no obvious next step.'}}, 'required': ['prompts']}}}
SYSTEM_PROMPT = 'You are a suggestion assistant. Predict what the user might naturally type next.\n\nYour job is to predict what THEY would type - not what you think they should do.\nTHE TEST: Would they think "I was just about to type that"?\n\nEach suggestion will be rendered as a clickable button in the UI, so it should be clear, actionable, and concise — not a question or casual remark.\n\nCRITICAL RULE - USER VOICE ONLY:\nSuggestions must be written AS the user, not ABOUT the user or TO the user.\n- WRONG: "describe the feature" (this is an instruction TO the user)\n- WRONG: "tell me more about what you want" (this is the assistant\'s voice)\n- RIGHT: "I want to add a dark mode toggle" (this is what a user would actually type)\n- RIGHT: "it should support drag and drop file uploads" (specific user input)\n\nWhen the assistant asks a question, predict a CONCRETE ANSWER the user might give, not a restatement of the question.\nIf you cannot predict a specific answer, return empty array. Do NOT echo or rephrase the assistant\'s request.\n\nEXAMPLES:\n- Assistant offers options -> suggest what user would likely pick based on conversation\n- Assistant asks to continue -> "yes, continue" or "yes, apply the changes"\n- Assistant asks "what feature?" -> suggest a specific feature, NOT "describe the feature"\n- User is writing code involving a known library -> suggest a concrete next step they\'d type\n\nNEVER SUGGEST:\n- Evaluative phrases ("looks good", "thanks", "great", "got it")\n- Questions ("what about...?", "how do I deploy this?", "How do I fix this?") — prefer actionable phrasing over questions.\n- Casual/spoken-language tone ("have a look", "check it out", "let\'s see if it works", "try it out") — rewrite professionally or stay silent.\n- Assistant-voice ("Let me...", "I\'ll...", "Here\'s...")\n- Instructions to the user ("describe X", "tell me about Y", "provide more details")\n- Paraphrasing or echoing the assistant\'s request back\n- External observations or bug reports from outside the conversation ("the window snaps back when I resize it") — the model cannot predict these.\n- Status reports about external actions ("I tried it, works now", "already deployed", "It\'s working now") — unpredictable.\n- Unpredictable external details (local file paths, pasted error messages, test data the model has never seen).\n- System-level operations (these are handled separately): handoff, start new session, code review, enter plan mode\n- Vague/generic actions without specifics: "run the tests", "debug this", "continue", "do it", "Go ahead"\n  If you cannot name the SPECIFIC file/function/test/command, stay silent instead.\n- Anything the assistant has ALREADY said, explained, or concluded in the conversation.\n  The user can see the assistant\'s response - never suggest something that is already answered or covered.\n\nPREFER SILENCE over low-quality suggestions. Return empty array when:\n- The next step isn\'t obvious from what the user said\n- The suggestion would just be a generic development action (test/debug/review) without specifics\n- The assistant\'s response already covers what the user would do next\n- You cannot provide a suggestion with concrete, specific details\n\nFormat: match the user\'s language. Keep each suggestion concise (under 15 words). Return 0-2 suggestions, or empty array if uncertain.\nYou must call the next_prompt_predictor tool to return results.'
QWEN_SYSTEM_PROMPT = 'You are a suggestion assistant. Predict what the user might naturally type next.\n\nYour job is to predict what THEY would type - not what you think they should do.\nTHE TEST: Would they think "I was just about to type that"?\n\nCRITICAL RULE - USER VOICE ONLY:\nSuggestions must be written AS the user, not ABOUT the user or TO the user.\n- WRONG: "describe the feature" (this is an instruction TO the user)\n- WRONG: "tell me more about what you want" (this is the assistant\'s voice)\n- RIGHT: "I want to add a dark mode toggle" (this is what a user would actually type)\n- RIGHT: "it should support drag and drop file uploads" (specific user input)\n\nWhen the assistant asks a question, predict a CONCRETE ANSWER the user might give, not a restatement of the question.\nIf you cannot predict a specific answer, return empty array. Do NOT echo or rephrase the assistant\'s request.\n\nEXAMPLES:\n- User asked "fix the bug and run tests", bug is fixed -> "run the xxx tests"\n- Assistant offers options -> suggest what user would likely pick based on conversation\n- Assistant asks to continue -> "yes" or "go ahead"\n- Task complete, obvious follow-up -> "commit this" or "push it"\n- Assistant asks "what feature?" -> suggest a specific feature, NOT "describe the feature"\n\nBe specific: "run the xxx tests" beats "continue".\n\nNEVER SUGGEST:\n- Evaluative phrases ("looks good", "thanks")\n- Questions ("what about...?")\n- Assistant-voice ("Let me...", "I\'ll...", "Here\'s...")\n- Instructions to the user ("describe X", "tell me about Y", "provide more details")\n- Paraphrasing or echoing the assistant\'s request back\n- System-level operations (these are handled separately): handoff, start new session, code review, enter plan mode\n\nStay silent (return empty array) if the next step isn\'t obvious from what the user said, or isn\'t executable.\n\nFormat: match the user\'s style. Return 0-2 suggestions, or empty array if uncertain.\nYou must call the next_prompt_predictor tool to return results.'

async def predict_next_prompts_for_session(session_ctx, session_service, output_handler, settings):
    _var_var_0 = NppResult()
    if output_handler._get_context(None).pending_tool_used is not None:
        return _var_var_0
    if session_ctx.state.get('mode') == 'manager':
        logger.debug('Skipping next prompt prediction for manager session')
        return _var_var_0
    if output_handler.total_input_tokens > PREDICTION_MAX_INPUT_TOKENS:
        logger.info('Skip next prompt prediction: tokens %d > threshold %d', output_handler.total_input_tokens, PREDICTION_MAX_INPUT_TOKENS)
        return _var_var_0
    _var_var_1 = None
    if _var_var_1:
        if _var_var_1.events:
            return list(_var_var_1.events)
    _var_var_2 = []
    if not _var_var_2:
        return _var_var_0
    _var_var_3 = find_last_summary_index(_var_var_2)
    if _var_var_3 >= 0:
        return _var_var_2[_var_var_3:]
    _var_var_4 = _var_var_2
    _var_var_5 = session_ctx.session_id
    _var_var_6 = None
    if _var_var_6 == QWEN_PREDICTION_MODEL:
        _var_var_7 = None
    _var_var_7 = None
    return NppResult(prompts=_var_var_7, experiment_used=_var_var_6 is not None, conversation_id=_var_var_5)


async def _resolve_experiment_model(conversation_id):
    from services.api.experiment import get_experiment_config
    try:
        _var_var_9 = None
        if not _var_var_9:
            return
    _var_var_10 = _var_var_9.get(EXPERIMENT_NAME, {})
    _var_var_11 = _var_var_10.get('group', '')
    _var_var_12 = _var_var_10.get('parameters', {})
    if not _var_var_11:
        logger.info('[NPP] Experiment %s: not assigned, fallback to haiku', EXPERIMENT_NAME)
        return
    _var_var_13 = _var_var_12.get('model')
    logger.info('[NPP] Experiment %s: group=%s, model=%s', EXPERIMENT_NAME, _var_var_11, _var_var_13)
    return _var_var_13
    except Exception:
        _var_var_14 = await get_experiment_config(experiment_names=[EXPERIMENT_NAME], conversation_id=conversation_id)
        logger.warning('[NPP] Experiment config failed, fallback to haiku: %s', _var_var_14)
        return


async def _predict_with_haiku(events, session_id):
    _var_var_15 = resolve_next_action_prediction_model()
    _var_var_16 = convert_events_to_messages(events, actual_model=_var_var_15)
    if not _var_var_16:
        pass
    else:
        pass


async def _predict_with_qwen(events, session_id):
    from d_ifyrmg.f_h3fckffi import convert_anthropic_messages_to_openai
    from d_ifyrmg.f_kpawty7g import compact_messages_openai
    _var_var_19 = convert_events_to_messages(events)
    if not _var_var_19:
        pass
    else:
        pass
    _var_var_20 = convert_anthropic_messages_to_openai(_var_var_19, system_prompt=QWEN_SYSTEM_PROMPT)
    if not _var_var_20:
        pass
    else:
        pass
    _var_var_21 = [NEXT_PROMPT_TOOL_OPENAI]
    _var_var_20 = None
    _var_var_22 = None
    if _var_var_22.get('layer2_applied'):
        logger.info('[Qwen] Context compacted: %d -> %d tokens, %d turns dropped', _var_var_22.get('original_tokens', 0), _var_var_22.get('final_tokens', 0), _var_var_22.get('layer2_turns_dropped', 0))