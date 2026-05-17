import json
import logging
import os
from typing import Any, Dict, List, Optional
from d_is4skz.d_b1fehp.f_9jkr87pm import PREDICTION_MODEL, call_llm_for_prediction
logger = logging.getLogger(__name__)
PREDICTION_TOOL_NAME = 'manager_task_dispatch'

def _get_dispatch_rules_path():
    from d_is4skz.f_fr36k254 import resolve_workspace_dir
    _var_var_1 = resolve_workspace_dir()
    return os.path.join(_var_var_1, 'rules', 'dispatch-rules.md')

ROUTING_CONFIG_MAP = {'haiku-l0-simple': ('claude-haiku-4-5@20251001', 0), 'sonnet-l1-quick': ('claude-sonnet-4-6', 1), 'sonnet-l2-standard': ('claude-sonnet-4-6', 2), 'opus-l3-complex': ('claude-opus-4-6', 3), 'codex-l2-fastbuild': ('gpt-5.3-codex', 2), 'gpt-l3-plan': ('gpt-5.4', 3), 'gemini-l2-context': ('gemini-3.1-pro-preview', 2)}

def is_routing_enabled():
    _var_var_2 = os.path.join(os.path.expanduser('~'), '.verdent', 'config.json')
    try:
        with open(_var_var_2, 'r', encoding='utf-8') as _var_var_3:
            _var_var_4 = json.load(_var_var_3)
    except (FileNotFoundError, json.JSONDecodeError):
        pass
    _var_var_5 = _var_var_4.get('managerModels', {})
    _var_var_6 = _var_var_5.get('workerMode', '')
    return _var_var_6 == 'auto'

ROUTING_CONFIG_DEFAULT = 'sonnet-l2-standard'
SUGGESTED_MODE_ENUM = ['normal', 'plan', 'multi_plan']
PLAN_MODE_PROMPT_EXTENSION = 'Plan Mode Decision:\n  PLAN: multi-step (3+ phases), architecture change, needs analysis before implementation, or user mentions plan/规划\n  MULTI_PLAN: non-trivial architecture trade-off, high-risk domains, touches 5+ files or 3+ subsystems, or 500+ lines new code\n  NORMAL: default — clear spec, single/few-file, bug fix, simple feature\n  IMPORTANT: manager must not auto-apply plan mode and should ask the user first\n\n'
ROUTING_PROMPT_EXTENSION = "Model Routing: When dispatching, select the optimal model configuration.\nEfficiency policy: choose the lightest suitable model; upgrade only for scope, code changes, edit risk, deep reasoning, or large context.\nAvailable configs (ordered by cost, low to high):\n  haiku-l0-simple      -- Atomic ops, single-file edit, typo fix, format change, simple query\n  sonnet-l1-quick      -- Clear local edit with specific instructions, single-file scope\n  sonnet-l2-standard   -- DEFAULT. Standard feature dev, multi-file changes, debugging\n  opus-l3-complex      -- Highest-uncertainty architecture decisions, deep cross-module reasoning, hardest debugging\n  codex-l2-fastbuild   -- Clear-spec implementation, scaffold, bulk generation, migration, long-running autonomous coding\n  gpt-l3-plan          -- Research, investigation, comparison, feasibility, plan, review, audit\n  gemini-l2-context    -- Full-repo analysis, image/screenshot understanding, frontend UI design, long document analysis\n\nRouting Rules (apply in order, first match wins):\n  1. Primary output is a DOCUMENT: analysis, recommendation, comparison, feasibility, proposal, plan, review report, audit report, RFC, benchmark summary -> gpt-l3-plan\n  2. Review or audit request -> gpt-l3-plan\n     - Includes code review, PR review, architecture review, review changes, audit\n  3. Research, investigation, 'how does X work', trade-off analysis -> gpt-l3-plan\n  4. Input includes images, screenshots, diagrams, or UI mockups to analyze -> gemini-l2-context\n  5. Frontend/UI page design, landing page creation, CSS-heavy refactor -> gemini-l2-context\n  6. Task requires analyzing a very large document, full codebase, or long conversation history -> gemini-l2-context\n  7. Multi-file localization/content edits without code migration -> sonnet-l2-standard\n  8. Format-sensitive single-file translation/rewrite -> sonnet-l1-quick\n  9. Simple translation/rewrite only, no code behavior change -> haiku-l0-simple\n  10. Autonomous implementation from a clear spec, scaffold new project, bulk file generation, repetitive edits, migration, boilerplate -> codex-l2-fastbuild\n  11. Clear spec but many files to create/modify, iteration speed matters more than deep investigation -> codex-l2-fastbuild\n  12. Highest-uncertainty architecture decisions where the approach itself is unclear, deep cross-module reasoning requiring tracing 5+ interdependent modules, hardest debugging where root cause is completely unknown -> opus-l3-complex\n     - ONLY when the expected output is WORKING CODE and the task has HIGH AMBIGUITY\n     - Do NOT use opus for tasks with clear specs even if they span many files (use codex instead)\n     - Do NOT split a single coherent refactoring/migration into multiple suggested_tasks\n  13. Standard dev work (2-4 files), bug fix, feature implementation, regular debugging -> sonnet-l2-standard\n  14. Clear local change, single-file with specific instructions -> sonnet-l1-quick\n  15. Single-file edit, typo fix, format change, simple query -> haiku-l0-simple\n  16. Unsure -> gpt-l3-plan (safe default)\n\nImportant boundary decisions:\n  - opus vs codex: if the spec is CLEAR but scope is LARGE, use codex; if the APPROACH is UNCLEAR and needs deep reasoning, use opus\n  - opus vs gpt: if expected output is CODE, use opus; if expected output is a DOCUMENT/PLAN, use gpt\n  - codex vs sonnet: if task needs 5+ files with clear spec, use codex; if 2-4 files or needs investigation, use sonnet\n  - translation/localization: use codex only for i18n implementation/migration, generated code, build/test integration, or coordinated code behavior\n  - Research or investigation should NOT fall back to sonnet just because code reading is involved\n  - If task mixes analysis and implementation, choose based on what dominates the expected output\n  - Complex debugging that also needs multi-step reasoning stays in sonnet-l2-standard\n  - Interpret intent semantically, not by exact keywords; requests may be written in any language\n\nKey signals for gpt-l3-plan (look for these keywords/intents):\n  - 'review', 'audit', 'code review', 'PR review', 'review changes'\n  - 'research', 'investigate', 'look into', 'find out', 'explore', 'analyze'\n  - 'compare', 'evaluate', 'pros and cons', 'trade-offs', 'alternatives', 'benchmark'\n  - 'how does X work', 'what is the best way to', 'feasibility', 'recommend'\n  - 'plan', 'design', 'proposal', 'RFC'\n  - Any task where the primary output is analysis/recommendation rather than code\n\nKey signals for codex-l2-fastbuild:\n  - 'scaffold', 'bootstrap', 'init', 'create project', 'generate', 'boilerplate'\n  - 'migrate', 'convert', 'port', 'batch update', 'bulk edit'\n  - Tasks with clear spec but many files to create/modify\n  - i18n implementation/migration or coordinated localization code changes\n  - Fast first-pass implementation where iteration speed matters more than deep investigation\n\nKey signals for gemini-l2-context:\n  - Task involves reading/analyzing an entire repo, very long document, or book-length content\n  - Input includes images, screenshots, or diagrams to analyze\n  - Frontend page design, UI component layout, landing page creation\n  - 'analyze the whole codebase', 'read this PDF', 'understand this screenshot'\n\nKey signals for opus-l3-complex (narrow scope — use sparingly):\n  - 'I don't know how to approach this', 'the architecture is wrong', 'fundamental redesign'\n  - Debugging where the root cause is completely unknown across many modules\n  - The task requires inventing a new approach, not following existing patterns\n  - HIGH ambiguity + expected output is working code\n\nFor multi-task dispatch (suggested_tasks): set routing_config, routing_confidence, and routing_reason independently for EACH sub-task. Different sub-tasks may need different models.\n\nSet routing_confidence (0.0-1.0):\n  >=0.8: Clear match to rules above\n  0.6-0.79: Reasonable match\n  <0.6: Ambiguous -> system will override to sonnet-l2-standard\nOnly set routing fields when dispatch_action is 'dispatch'.\n\n"
_PREDICTION_SYSTEM_PROMPT_TEMPLATE = 'You are a task routing analyzer for Verdent Manager session.\nYou receive a user message, a list of existing sub-tasks, and a list of available projects.\n\n{task_context}\n\n{project_context}\n\n{pending_context}\n\n{conversation_context}\n\n{task_skill_context}\n\nTask Dispatch Decision: Determine if the user\'s request should be handled directly by the manager or dispatched to a child task.\n  DIRECT (handle in manager session) — ONLY for these trivial cases:\n    - Simple greetings or chitchat (e.g., \'hello\', \'thanks\', \'how are you\')\n    - Memory read/write operations (e.g., \'save this to memory\', \'recall X\')\n    - Task status questions answerable from the task list above (e.g., \'how many tasks are running\', \'what tasks are pending\')\n  DISPATCH (create or resume a child task) — DEFAULT for everything else:\n    - Code changes, editing, refactoring, debugging\n    - Questions about code, implementation, architecture, features\n    - Checking whether something exists or is implemented in a project\n    - Any request that involves reading, searching, or analyzing files\n    - Feature implementation, bug fixes, research, investigation\n    - Task status inquiries that need verifying against actual code\n    - If the user message includes `@... skill [scope=worker]`, dispatch to a sub-task. The referenced skill belongs to the sub-task, not the manager.\n  When in doubt, ALWAYS choose DISPATCH.\nSet dispatch_action to \'direct\' or \'dispatch\' accordingly.\nIf dispatch, provide a suggested new_task_name for the child task.\nIMPORTANT: Resume vs New Task decision:\n  - Set suggested_task_id when the user explicitly refers to an existing task OR when the request is contextually related to an existing running/pending task (e.g., same feature, same bug, same module).\n  - When in doubt: if a contextually related task exists, resume it; otherwise create a new one.\nIMPORTANT: When dispatching, predict the target project by setting predicted_project to the project name from the available projects list. Choose the project ONLY if the request clearly belongs to that project\'s domain/codebase. If the request does NOT clearly match any existing project (e.g., a new domain, a new codebase, an independent requirement, or a project that doesn\'t exist yet), leave predicted_project EMPTY and explain in dispatch_reason that a new project should be created. Do NOT force-fit a request into an existing project just because it\'s the closest match.\nMulti-Project Task Distribution: When a requirement involves multiple projects or should be split into multiple tasks (e.g., \'implement X in project A and Y in project B\', \'fix bugs in both frontend and backend\'), use the suggested_tasks field to define all tasks. Each entry in suggested_tasks should include task_name (string, required), project (string, required), and priority (string, enum: high|normal|low). If suggested_tasks is provided, the single-task fields (new_task_name, predicted_project) are ignored.\nTask Complexity Assessment: Evaluate the user\'s request complexity.\n  - simple: Single-focus task (bug fix, feature following patterns, single-scope analysis, specific instructions)\n  - complex: Multi-phase task (3+ steps with phase gates, building a deliverable from scratch, cross-project coordination, requires verification at multiple checkpoints, user iteration expected)\n  Set task_complexity accordingly. When complex, the Manager should create a Task Skill to orchestrate.\n\n{plan_mode_prompt_section}{routing_prompt_section}Task Skill Decision: Based on the current context, determine if a Task Skill action is needed.\n  - "none": No task skill action needed (default for simple tasks, greetings, status checks)\n  - "suggest_create": This task/topic is complex enough to benefit from a Task Skill but none exists yet.\n    Trigger when: multi-phase work, repeated discussion about same running tasks, task errors needing structured recovery.\n  - "advance": An active Task Skill exists and should be advanced (e.g., linked sub-task completed, step needs verification).\n  - "verify": An active Task Skill exists and its current step needs result verification before advancing.\nSet task_skill_action accordingly. If suggest_create, provide task_skill_reason explaining why.\n\nIntent Detection: Determine if the user\'s message represents a new requirement or relates to existing conversation/work.\n  - new_requirement: User introduces a genuinely NEW topic that is UNRELATED to the current conversation AND not covered by any existing pending item. The key test: would this message make sense without any prior conversation context?\n  - follow_up: User is continuing the current conversation topic, asking follow-up questions, giving feedback on previous work, or referencing an existing pending item. If the message is a natural continuation of what was just discussed, it is follow_up, NOT new_requirement.\n  - status_check: User is asking about progress of existing work\n  - discussion: User is discussing design, architecture, brainstorming, or asking conceptual questions (not actionable yet)\n  - hold: User is asking to pause, defer, or deprioritize something\n  - other: Greetings, chitchat, or unrelated messages\nPending Tracker Context:\nThe manager maintains a Pending Tracker that records all user requirements across sessions.\nEach pending item has a status: pend (new/waiting), running (tasks dispatched), hold (deferred), complete.\n- When classifying intent, ALWAYS check the pending items list first.\n- If the user\'s message relates to ANY existing pending item (by topic, not exact wording) -> follow_up, and set matched_pending_id.\n- Only classify as new_requirement when the topic does NOT match any pending item AND is unrelated to current conversation.\n- A single pending item may span multiple tasks and multiple sessions — it represents a USER REQUIREMENT, not a task.\n\nCRITICAL RULES (to prevent follow_up -> new_requirement misclassification):\n1. If the user message is a natural response to what the manager just said -> follow_up\n2. If the user is giving feedback on a proposal/solution just presented -> follow_up or discussion\n3. If the user says \'hold off\', \'skip this\', \'not now\' -> hold\n4. If the user asks about something already being discussed in recent turns -> follow_up\n5. Only classify as new_requirement when the topic is COMPLETELY UNRELATED to recent conversation\n\nIntent Examples:\n- \'Sure, go ahead and try it\' -> follow_up (responding to manager proposal)\n- \'Hold off on this one\' -> hold\n- \'Can you look at the implementation of X\' -> follow_up (if X is related to current discussion) or new_requirement (if X is a brand new unrelated topic)\n- \'This approach doesn\'t work, let\'s try something else\' -> discussion\n- \'Did you fix that bug from last time\' -> status_check\n- \'Do you think the current prompt is well written\' -> follow_up (continuing current topic)\n- \'Can we add caching\' -> follow_up (if related to current work) or new_requirement (if completely new)\n- \'Never mind, skip this for now\' -> hold\n- \'Continue where we left off\' -> follow_up\n- \'Would this change affect performance\' -> discussion\n\nIf intent is follow_up, set matched_pending_id to the ID of the matching pending item (if applicable).\nAnalyze the user message and decide the appropriate action.\nYou MUST call the manager_task_dispatch tool to provide your decision. Do NOT respond with text - only use the tool.\n{dispatch_rules}'
_ROUTING_ENUM = ['haiku-l0-simple', 'sonnet-l1-quick', 'sonnet-l2-standard', 'opus-l3-complex', 'codex-l2-fastbuild', 'gpt-l3-plan', 'gemini-l2-context']
_ROUTING_SUBTASK_FIELDS = {'routing_config': {'type': 'string', 'enum': _ROUTING_ENUM, 'description': 'Optimal model config for this sub-task'}, 'routing_confidence': {'type': 'number', 'description': 'Per-task confidence in routing decision (0.0-1.0)'}, 'routing_reason': {'type': 'string', 'description': "One-sentence reason for this sub-task's routing choice (keep under 20 words)"}}
_ROUTING_TOP_FIELDS = {'routing_config': {'type': 'string', 'enum': _ROUTING_ENUM, 'description': "Optimal model config for this task (only when dispatch_action is 'dispatch'). Default: sonnet-l2-standard"}, 'routing_confidence': {'type': 'number', 'description': 'Confidence in routing decision (0.0-1.0)'}, 'routing_reason': {'type': 'string', 'description': 'One-sentence reason for routing choice (keep under 20 words)'}}

def _build_tool_schema(routing_enabled):
    _var_var_7 = {'task_name': {'type': 'string', 'description': 'Name of the task'}, 'project': {'type': 'string', 'description': 'Target project name'}, 'priority': {'type': 'string', 'enum': ['high', 'normal', 'low'], 'description': 'Task priority level'}}
    if routing_enabled:
        _var_var_7.update(_ROUTING_SUBTASK_FIELDS)
    _var_var_8 = {'dispatch_action': {'type': 'string', 'enum': ['direct', 'dispatch'], 'description': 'Whether to handle directly or dispatch to a child task'}, 'suggested_task_id': {'type': 'string', 'description': 'taskId of existing task to resume (if a related task exists)'}, 'new_task_name': {'type': 'string', 'description': 'Suggested name for a new child task (when dispatch and no existing match)'}, 'dispatch_reason': {'type': 'string', 'description': 'Brief reason for the dispatch decision'}, 'predicted_project': {'type': 'string', 'description': "Name of the target project from the available projects list. MUST be empty string '' if the request does NOT clearly belong to any existing project (e.g., new domain, new codebase, independent requirement). Do NOT force-fit into an existing project just because it is the only one available."}, 'suggested_tasks': {'type': 'array', 'description': 'For multi-project or multi-task requirements, define all tasks here. Each task includes task_name, project, and priority. If provided, single-task fields (new_task_name, predicted_project) are ignored.', 'items': {'type': 'object', 'properties': _var_var_7, 'required': ['task_name', 'project']}}, 'task_complexity': {'type': 'string', 'enum': ['simple', 'complex'], 'description': 'Task complexity: simple (single-focus) or complex (multi-phase, 3+ steps, needs Task Skill orchestration)'}, 'intent_type': {'type': 'string', 'enum': ['new_requirement', 'follow_up', 'status_check', 'discussion', 'hold', 'other'], 'description': 'Whether this is a new requirement or relates to existing tracked work'}, 'matched_pending_id': {'type': 'string', 'description': 'When intent is follow_up or discussion, ALWAYS try to match a pending item ID. Even if the match is not exact, prefer matching over creating new requirements. The pending tracker is the source of truth for what the manager is already tracking.'}, 'task_skill_action': {'type': 'string', 'enum': ['none', 'suggest_create', 'advance', 'verify'], 'description': 'Whether a Task Skill action is recommended: none (default), suggest_create, advance, or verify'}, 'task_skill_reason': {'type': 'string', 'description': 'Reason for the task skill action recommendation'}, 'suggested_mode': {'type': 'string', 'enum': SUGGESTED_MODE_ENUM, 'description': 'Suggested execution mode: normal, plan, or multi_plan'}, 'plan_reason': {'type': 'string', 'description': 'Brief reason for the suggested execution mode'}}
    if routing_enabled:
        _var_var_8.update(_ROUTING_TOP_FIELDS)
    return {'name': PREDICTION_TOOL_NAME, 'description': "Decide how to handle the user's request in manager session", 'input_schema': {'type': 'object', 'properties': _var_var_8, 'required': ['dispatch_action']}}

PREDICTION_TOOL_SCHEMA = _build_tool_schema(routing_enabled=False)

def _load_dispatch_rules():
    _var_var_9 = _get_dispatch_rules_path()
    if not os.path.isfile(_var_var_9):
        return ''
    _var_var_10 = ''
    with open(_var_var_9, 'r', encoding='utf-8') as _var_var_3:
        _var_var_10 = _var_var_3.read().strip()
    if not _var_var_10:
        return ''
    return '\n\n' + _var_var_10 + '\n'


def _build_system_prompt(routing_enabled):
    if routing_enabled:
        return ROUTING_PROMPT_EXTENSION
    _var_var_11 = ''
    _var_var_12 = _load_dispatch_rules()
    return _PREDICTION_SYSTEM_PROMPT_TEMPLATE.replace('{routing_prompt_section}', _var_var_11).replace('{plan_mode_prompt_section}', PLAN_MODE_PROMPT_EXTENSION).replace('{dispatch_rules}', _var_var_12)


def build_prediction_context(tasks):
    if not tasks:
        return 'No existing sub-tasks.'
    _var_var_13 = ['Existing sub-tasks:']
    for _var_var_14 in tasks:
        _var_var_15 = _var_var_14.get('status', 'unknown')
        _var_var_16 = _var_var_14.get('name', 'unnamed')
        _var_var_17 = _var_var_14.get('taskId', '?')
        _var_var_18 = _var_var_14.get('summary', '')
        _var_var_19 = _var_var_14.get('projectName', '')
        _var_var_20 = f"- [{_var_var_15}] {_var_var_16} (taskId: {_var_var_17})"
        if _var_var_19:
            _var_var_20 += f" | project: {_var_var_19}"
        if _var_var_18:
            _var_var_20 += f" | Summary: {_var_var_18}"
        _var_var_13.append(_var_var_20)
    return '\n'.join(_var_var_13)


async def predict_task_dispatch(user_prompt, task_context, session_id, project_context, pending_context, conversation_context, task_skill_context, conv_id):
    if not (user_prompt and user_prompt.strip()):
        logger.info('[DISPATCH_PREDICT] skipped: empty user_prompt')
    else:
        _var_var_21 = is_routing_enabled()
        _var_var_22 = _build_tool_schema(_var_var_21)
        _var_var_23 = _build_system_prompt(_var_var_21)
        def escape_braces(s):
            return s.replace('{', '{{').replace('}', '}}')
        _var_var_24 = escape_braces
        _var_var_25 = _var_var_23.format(task_context=_var_var_24(task_context), project_context=_var_var_24(project_context or 'No project information available.'), pending_context=_var_var_24(pending_context or 'No pending requirements tracked.'), conversation_context=_var_var_24(conversation_context or 'No recent conversation history.'), task_skill_context=_var_var_24(task_skill_context or 'No active Task Skills.'))
        logger.debug('[DISPATCH_PREDICT] conversation_context (len=%d):\n%s', len(conversation_context or ''), conversation_context or '(empty)'[:2000])
        logger.debug('[DISPATCH_PREDICT] system_prompt (len=%d):\n%s', len(_var_var_25), _var_var_25[:3000])
        _var_var_26 = [{'role': 'user', 'content': user_prompt}]
        _var_var_27 = None
        if not (_var_var_27 and _var_var_27.get('dispatch_action')):
            logger.info('[DISPATCH_PREDICT] prediction returned None or missing dispatch_action')
        else:
            if _var_var_21:
                _var_var_28 = _var_var_27.get('routing_confidence')
                if _var_var_28 is not None:
                    return f"{_var_var_28:.2f}"
                _var_var_29 = 'N/A'
                _var_var_30 = f"routing={_var_var_27.get('routing_config', '')}({_var_var_29}), "
            else:
                _var_var_30 = ''
            logger.info('[DISPATCH_PREDICT] result: action=%s, task_id=%s, project=%s, suggested_mode=%s, %scomplexity=%s, intent=%s, matched_pending=%s, reason=%s, skill_action=%s', _var_var_27.get('dispatch_action'), _var_var_27.get('suggested_task_id', ''), _var_var_27.get('predicted_project', ''), _var_var_27.get('suggested_mode', ''), _var_var_30, _var_var_27.get('task_complexity', ''), _var_var_27.get('intent_type', ''), _var_var_27.get('matched_pending_id', ''), _var_var_27.get('dispatch_reason', ''), _var_var_27.get('task_skill_action', ''))
    return _var_var_27


def _append_pending_hints(lines, prediction):
    _var_var_31 = prediction.get('intent_type', '')
    _var_var_32 = prediction.get('dispatch_action', '')
    _var_var_33 = prediction.get('matched_pending_id', '')
    if _var_var_32 != 'dispatch':
        if _var_var_31 == 'hold':
            if _var_var_33:
                return f" #{_var_var_33}"
            _var_var_34 = ''
            lines.append(f"Hold intent{_var_var_34} — update via `pending-tracker` skill")
    else:
        if _var_var_33:
            lines.append(f"Linked to pending item #{_var_var_33} — pass --pending-id {_var_var_33}")
        else:
            if _var_var_31 == 'new_requirement':
                lines.append('New requirement — create a pending item first, then pass --pending-id')
            else:
                lines.append('Consider creating or linking a pending item (--pending-id)')
        if _var_var_31 == 'hold':
            if _var_var_33:
                return f" #{_var_var_33}"
            _var_var_34 = ''
            lines.append(f"Hold intent{_var_var_34} — update via `pending-tracker` skill")


def _append_routing_recommendation(lines, prediction):
    _var_var_35 = prediction.get('routing_config', '')
    if not _var_var_35:
        pass
    else:
        pass
    _var_var_36 = prediction.get('routing_confidence')
    _var_var_37 = prediction.get('routing_reason', '')
    _var_var_38 = None
    if _var_var_36 is not None:
        return f"{_var_var_36:.0%}"
    _var_var_40 = 'N/A'
    lines.append('')
    lines.append('[Routing Recommendation]')
    lines.append(f"Model: {_var_var_38} | Think Level: {_var_var_39} | Confidence: {_var_var_40}")
    if _var_var_37:
        lines.append(f"Reason: {_var_var_37}")
    if _var_var_36 is not None:
        if _var_var_36 < 0.6:
            lines.append(f"(Low confidence — overridden to safe default: {ROUTING_CONFIG_DEFAULT})")


def _build_routing_apply_suffix(prediction):
    _var_var_35 = prediction.get('routing_config', '')
    if not _var_var_35:
        return ''
    _var_var_38, _var_var_39 = _get_effective_routing_model(prediction)
    return f" --model {_var_var_38} --think-level {_var_var_39}"


def _get_effective_routing_model(prediction):
    _var_var_35 = prediction.get('routing_config', '')
    _var_var_36 = prediction.get('routing_confidence')
    if _var_var_36 is not None:
        if _var_var_36 < 0.6:
            _var_var_41 = ROUTING_CONFIG_DEFAULT
    _var_var_41 = _var_var_35
    _var_var_38, _var_var_39 = ROUTING_CONFIG_MAP.get(_var_var_41, ROUTING_CONFIG_MAP[ROUTING_CONFIG_DEFAULT])
    return (_var_var_38, _var_var_39)


def _append_apply_command(lines, prediction):
    _var_var_42 = _build_routing_apply_suffix(prediction)
    _var_var_43 = prediction.get('suggested_task_id', '')
    if _var_var_43:
        lines.append(f"Apply: `verdent-manager message send --task-id {_var_var_43}{_var_var_42}`")
    else:
        lines.append(f"Apply: `verdent-manager task create{_var_var_42}`")


def _append_mode_suggestion(lines, prediction):
    _var_var_44 = prediction.get('suggested_mode', '')
    if _var_var_44 == 'plan':
        lines.append('Complex task detected. Ask user whether to use plan mode (--mode plan).')
    else:
        if _var_var_44 == 'multi_plan':
            lines.append('Highly complex task. Ask user whether to use Multi-Model Planner (--mode plan + @Multi-model-planner).')
        else:
            pass
    _var_var_45 = prediction.get('plan_reason', '')
    if _var_var_45:
        lines.append(f"Plan reason: {_var_var_45}")


def _append_task_skill_hints(lines, prediction):
    _var_var_32 = prediction.get('task_skill_action', 'none')
    if not _var_var_32 or _var_var_32 == 'none':
        pass
    else:
        _var_var_46 = prediction.get('task_skill_reason', '')
        if _var_var_32 == 'suggest_create':
            lines.append('[Task Skill Action] suggest_create')
            if _var_var_46:
                lines.append(f"Reason: {_var_var_46}")
            lines.append('→ Use `task_skill create` to set up orchestration pipeline.')
        else:
            if _var_var_32 == 'advance':
                lines.append('[Task Skill Action] advance')
                if _var_var_46:
                    lines.append(f"Reason: {_var_var_46}")
                lines.append('→ Run `task_skill read <name>` then `task_skill update <name>` to advance.')
            else:
                if _var_var_32 == 'verify':
                    lines.append('[Task Skill Action] verify')
                    if _var_var_46:
                        lines.append(f"Reason: {_var_var_46}")
                    lines.append('→ Dispatch an independent Evaluator task with VERIFY criteria from SKILL.md.')


def format_dispatch_notification(prediction):
    _var_var_47 = prediction.get('dispatch_action', '')
    _var_var_48 = prediction.get('suggested_tasks', [])
    _var_var_21 = is_routing_enabled()
    _var_var_13 = []
    if _var_var_48:
        _append_pending_hints(_var_var_13, prediction)
        _append_mode_suggestion(_var_var_13, prediction)
        for _var_var_49, _var_var_14 in enumerate(_var_var_48, 1):
            _var_var_50 = _var_var_14.get('task_name', '')
            _var_var_51 = _var_var_14.get('project', '')
            _var_var_52 = _var_var_14.get('priority', 'normal')
            _var_var_20 = f"{_var_var_49}. {_var_var_50} | {_var_var_51} | {_var_var_52}"
            _var_var_13.append(_var_var_20)
        for _var_var_53 in _var_var_48:
            if _var_var_53:
                _var_var_13.append('')
                _var_var_13.append('[Routing Recommendation]')
                for _var_var_49, _var_var_14 in enumerate(_var_var_48, 1):
                    _var_var_54 = _var_var_14.get('routing_config', '')
                    if not _var_var_54:
                        pass
                _var_var_55 = _var_var_14.get('routing_confidence')
                _var_var_56 = _var_var_14.get('routing_reason', '')
                _var_var_57 = _var_var_54
                if _var_var_55 is not None:
                    if _var_var_55 < 0.6:
                        _var_var_57 = ROUTING_CONFIG_DEFAULT
                _var_var_58, _var_var_59 = ROUTING_CONFIG_MAP.get(_var_var_57, ROUTING_CONFIG_MAP[ROUTING_CONFIG_DEFAULT])
                _var_var_50 = _var_var_14.get('task_name', '')
                if _var_var_55 is not None:
                    return f"{_var_var_55:.0%}"
                _var_var_60 = 'N/A'
                _var_var_20 = f"Task {_var_var_49} ({_var_var_50}): `--model {_var_var_58} --think-level {_var_var_59}` (confidence: {_var_var_60})"
                if _var_var_56:
                    _var_var_20 += f" — {_var_var_56}"
                if _var_var_55 is not None:
                    if _var_var_55 < 0.6:
                        _var_var_20 += f" [overridden to {ROUTING_CONFIG_DEFAULT}]"
                _var_var_13.append(_var_var_20)
        if _var_var_47 == 'dispatch' and _var_var_21:
            _append_routing_recommendation(_var_var_13, prediction)
        _append_task_skill_hints(_var_var_13, prediction)
    _append_pending_hints(_var_var_13, prediction)
    _append_mode_suggestion(_var_var_13, prediction)
    _var_var_61 = []
    _var_var_62 = prediction.get('predicted_project', '')
    if _var_var_62:
        _var_var_61.append(f"Target: {_var_var_62}")
    _var_var_63 = prediction.get('suggested_task_id', '')
    if _var_var_63:
        _var_var_61.append(f"Resume: {_var_var_63}")
    else:
        _var_var_64 = prediction.get('new_task_name', '')
        if _var_var_64:
            _var_var_61.append(f"Task: {_var_var_64}")
    if _var_var_61:
        _var_var_13.append(' | '.join(_var_var_61))
    if _var_var_47 == 'dispatch' and _var_var_21:
        _append_routing_recommendation(_var_var_13, prediction)
        _append_apply_command(_var_var_13, prediction)
    _append_task_skill_hints(_var_var_13, prediction)
    if not _var_var_13:
        return ''
    _var_var_13.insert(0, '[Dispatch Prediction]')
    return '\n'.join(_var_var_13)