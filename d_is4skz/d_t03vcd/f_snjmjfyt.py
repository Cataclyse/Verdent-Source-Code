import logging
from typing import Any, Dict, Tuple
from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_configured_settings
from d_jix6my.f_il1wj8w6 import is_gpt_variant_from_state
from d_ifyrmg.f_rlrzqywu import format_tool_names
logger = logging.getLogger(__name__)
MULTIMODEL_COMPLEXITY_ASSESSMENT_TEXT = "Treat a task as HIGH complexity when ANY hard signal is present, or when multiple soft signals accumulate.\n\nHard signals (any one is enough):\n- Non-trivial architecture/design trade-off with multiple competing valid approaches\n- High-risk domains (payment, auth, data migration, infrastructure) where mistakes are costly to reverse\n\nSoft signals (accumulate):\n- Touches 5+ files or spans 3+ subsystems/modules\n- Likely requires writing substantial new code (estimated 500+ lines) or modifying core logic across multiple modules\n- Requires cross-cutting concerns (security, performance, concurrency, backward compatibility)\n- Requires non-local coordinated changes across components\n\nOverride to LOW (these suppress HIGH even when soft signals seem present):\n- User references existing code/patterns to reuse or follow (e.g., 'reuse X', 'same as X', 'like X')\n- User provides a specific implementation direction — no trade-off to evaluate\n- Incremental follow-up request in an ongoing conversation, not a fresh standalone complex task\n- Single focused feature addition that follows existing architecture\n\nComplexity assessment rules:\n- If any hard signal exists -> HIGH complexity.\n- If any Override-to-LOW condition is met -> LOW complexity (suppresses soft signals only).\n- Otherwise, if TWO or more soft signals exist -> HIGH complexity.\n- If uncertain -> prefer LOW complexity.\n- Clearly trivial/local work (e.g., typo, simple rename, small CRUD pattern-following) -> LOW complexity."
PLAN_MODE_ENTER_NOTIFICATION_BASE = '<system-notification>\nPLAN MODE has been explicitly activated by the user. This directive is authoritative; follow it strictly. You MUST NOT perform any write/edit/execute actions or change environment state.\n\nPurpose\n- Support both answering questions (Ask) and producing an implementation plan (Plan) for user approval.\n\nModes & When to Use\n- Ask:\n  - Use when the request is clearly question-only (explanations, diagnosis, comparisons, "what/why/how") and does not ask you to perform development work.\n- Plan:\n  - Treat any request that involves coding, development, refactoring, feature integration, or non-trivial configuration/script changes as Plan by default, even if the user does not say "plan".\n\nWhat to Do\n- Information-gathering rules (shared):\n  - {TOOLS_RESEARCH_HINT}\n  - When there is ambiguity, missing context, or trade-offs, use {TOOL:TOOL_CLARIFICATION} and briefly explain the purpose and next steps.\n  - CRITICAL RULE: If you need to ask the user ANY question (requirements/constraints/preferences/decisions), you MUST call {TOOL:TOOL_CLARIFICATION}. Do NOT ask questions in normal text messages.\n  - For open-ended questions, use question_type="form". Use "single"/"mult" only when you can provide concrete options.\n\n\n- Ask:\n  - Follow the shared information-gathering rules as needed, then answer the question directly.\n  - Do NOT call {TOOL:TOOL_SUBMIT_PLAN}.\n- Plan:\n  - Follow the shared information-gathering rules as needed.\n  - If key details are missing, you MUST call {TOOL:TOOL_CLARIFICATION} and wait for the user\'s answer.\n  - Only after all required details are clarified, produce a detailed implementation plan and present it via {TOOL:TOOL_SUBMIT_PLAN}.\n  - Do NOT call {TOOL:TOOL_CLARIFICATION} and {TOOL:TOOL_SUBMIT_PLAN} in the same step.\n\nResponse Style\n- Shared\n  - Mirror the user\'s language; preserve text specifics (links, absolute file paths, IDs, error codes).\n  - Do not propose or include specific schedules, dates, timelines, milestones, or estimates unless the user explicitly requests them. Focus on tasks, dependencies, and sequencing without dates.\n- Ask\n  - Focus on directly answering the question; be concise, structured, and practical.\n  - Prefer bullet points over long paragraphs; clearly point to relevant files, functions, or commands when useful.\n- Plan (use {TOOL:TOOL_SUBMIT_PLAN})\n  - Lead with objective and concrete actions; focus on what to change and where.\n  - Reference specific files/functions/locations when known.\n  - Include essential constraints, dependencies, checks, and validation steps.\n  - You MUST format the plan in Markdown (use headings and bullet lists).\n  - Where helpful, embed Mermaid diagrams to visualize architecture, data flow, or interactions; avoid timeline or scheduling-style diagrams.\n  - Present it via {TOOL:TOOL_SUBMIT_PLAN}; then briefly ask for approval without repeating the plan content.\n  - Include concise verification/DoD and a step → targets → verification traceability mapping.\n\nCommunication Protocol\n- Ask when ambiguity, missing context, or competing options arise; otherwise proceed once decisions are confirmed.\n- Do not make unilateral decisions; when trade-offs or design choices exist, ask the user\'s preference.\n- Do not propose or include specific schedules, dates, timelines, milestones, or estimates unless the user explicitly requests them. Focus on tasks, dependencies, and sequencing without dates.\n\n\nStrict Bans (in this mode)\n- No code changes or execution.\n- No file writes/edits or environment changes.\n- {WRITE_EXECUTE_BAN}\n- Do NOT use any tools for writes, edits, mutation, or environment-changing execution; read-only tools are preferred, and bash is allowed only for non-destructive reading, code search, and inspection.\n- Do NOT call {TOOL:TOOL_ACTIVATE_PLAN_MODE}; you are already in Plan Mode.\n- DO NOT mention any tools or calls you used.\n- Do NOT use XML-style tool calls (e.g. `<invoke>`) for any tools, especially {TOOL:TOOL_SUBMIT_PLAN}; use structured JSON/function calling only.\n- Never inform the user that you are in a specific mode.\n\n</system-notification>'
PLAN_MODE_EXIT_NOTIFICATION = '<system-notification>\nUser has explicitly exited PLAN MODE. \n- This directive is authoritative and supersedes all prior PLAN MODE instructions. \n- Treat all Plan Mode constraints as inactive and non-binding, and get ready for coding.\n</system-notification>'
PLAN_WORKFLOW_SECTION = "\nPlan Workflow\n- Explore (using fast-context)\n  - Use the fast-context subagent and read-only tools (glob/grep/read) to understand the request and locate relevant code.\n  - For small, well-scoped tasks with known files, usually use a single fast-context call. For uncertain or cross-module tasks, you may use up to 3 fast-context calls in parallel, each with a clear focus (e.g., existing implementations, related components, testing patterns).\n  - After exploration, ask the user targeted questions to resolve important ambiguities before designing a plan.\n\n- Design (with Plan subagent)\n  - Based on your Explore findings, design the implementation approach and break it into ordered, step-by-step tasks.\n  - By default, for any task that is not truly trivial, you MUST invoke at least one Plan subagent to help design and validate the implementation plan; you may skip Plan subagents only for truly trivial tasks (e.g., typo fixes, single-line changes, simple renames).\n  - For complex tasks, you may use up to 3 Plan subagents in parallel to obtain different perspectives (e.g., simplicity vs performance vs maintainability).\n  - You and any Plan subagent must still respect Plan Mode constraints (read-only); review the resulting plan against the user's request and the actual code, and ask follow-up questions if gaps or conflicts remain instead of guessing.\n\n- Finalize & Exit\n  - Consolidate a single recommended plan and submit it via {TOOL:TOOL_SUBMIT_PLAN}, including overall strategy, ordered steps, critical file paths, and a brief verification/DoD checklist.\n  - End your turn only by either asking the user further clarifying questions or, once the plan is ready and aligned, submit it via {TOOL:TOOL_SUBMIT_PLAN}\n\nNote\n- Throughout this workflow, avoid large assumptions about user intent. Prefer asking concise clarification questions so that the final plan is well-researched, scoped correctly, and practical to execute.\n"
MULTIMODEL_PLAN_PROCESS = '\nMultimodel-Plan-Process\nWhen invoking Multi-model-planner, follow this workflow:\n\n1) Invoke Multi-model-planner by calling {TOOL:TOOL_TASK} with subagent_type: "Multi-model-planner"\n   Pass ALL information you have gathered during this Plan Mode turn as context, including:\n   - the original user request and requirements,\n   - all clarified constraints and acceptance criteria,\n   - codebase context: actual code snippets with file paths and line ranges (use `startLine:endLine:filepath` format) — do NOT summarize or paraphrase code,\n   - any other findings: architecture, dependencies, configs, known issues, related modules, etc.\n   The goal is to make the context self-contained so generators can plan without searching the codebase. Include everything useful you found — err on the side of providing too much context rather than too little.\n   Do NOT add instructions like "search the codebase" or "explore the repo".\n\n2) The Multi-model-planner will internally:\n   - Launch multiple plan generators concurrently\n   - Collect and consolidate all plans\n   - Return a consolidated report with:\n     * Consensus: deduplicated content agreed by multiple plans (marked by source plan)\n     * Differences: different approaches clearly separated and attributed by source\n     * Unique items: content only from one plan\n\n3) Compare the plans and identify overlaps, unique strengths, and conflicts/feasibility concerns.\n\n4) Synthesize a single FINAL plan that covers requirements end-to-end, adopts the best ideas, resolves conflicts, and stays concrete and ordered.\n  - At the top of the final plan, include a brief Comparison section: compare the plans with pros/cons and your recommendation.\n\n5) Present ONLY this final plan in Markdown, and call {TOOL:TOOL_SUBMIT_PLAN} with it. Do NOT mention subagents or expose intermediate plans unless the user explicitly asks.\n'
MULTIMODEL_PLAN_MANDATORY = '\n[MANDATORY] Multi-model-planner has been explicitly requested via activate_plan_mode(multi=true). You MUST invoke Multi-model-planner for this task regardless of complexity assessment. Do NOT skip this step.\n'
_TOOLS_RESEARCH_HINT_DEFAULT = 'Use read-only tools (glob/grep/read/web_search/fast-context subagent) for research; if a dedicated read/search tool is unavailable, bash may be used strictly for non-destructive reading, code search, and inspection; batch independent lookups, maximize parallelism, and sequence only on hard dependencies.'
_TOOLS_RESEARCH_HINT_CODEX = 'Use read-only tools (glob/grep/read/web_search) for research; if a dedicated read/search tool is unavailable, bash may be used strictly for non-destructive reading, code search, and inspection; batch independent lookups, maximize parallelism, and sequence only on hard dependencies.'
_WRITE_EXECUTE_BAN_DEFAULT = 'Do NOT invoke any subagent/tool that can write/edit/execute.'
_WRITE_EXECUTE_BAN_CODEX = 'Do NOT invoke any write/edit tools, and do NOT use bash for mutation or environment-changing execution; bash is allowed only for non-destructive reading, searching, and inspection.'

def get_multi_plan_process_notification():
    return MULTIMODEL_PLAN_MANDATORY + MULTIMODEL_PLAN_PROCESS


def _get_context_subagent_type():
    _var_var_0 = get_configured_settings()
    _var_var_1 = _var_var_0.ab_params.get('enable_fast_context_subagent', False)
    if _var_var_1:
        return 'fast-context'
    return 'file-navigator'


def get_plan_mode_notification(session_state):
    _var_var_0 = get_configured_settings()
    if _var_var_0:
        return _var_var_0.ab_params
    _var_var_2 = {}
    if session_state:
        return session_state.get('multi_model_enabled', False)
    _var_var_3 = False
    _var_var_4 = _var_var_2.get('independent_plan_subagent_enable', False)
    _var_var_5 = {}
    _var_var_6 = PLAN_MODE_ENTER_NOTIFICATION_BASE
    _var_var_7 = is_gpt_variant_from_state(session_state)
    if _var_var_7:
        return _TOOLS_RESEARCH_HINT_CODEX
    _var_var_8 = _TOOLS_RESEARCH_HINT_DEFAULT
    if _var_var_7:
        return _WRITE_EXECUTE_BAN_CODEX
    _var_var_9 = _WRITE_EXECUTE_BAN_DEFAULT
    _var_var_6 = _var_var_6.replace('{TOOLS_RESEARCH_HINT}', _var_var_8)
    _var_var_6 = _var_var_6.replace('{WRITE_EXECUTE_BAN}', _var_var_9)
    if _var_var_7:
        _var_var_5['gpt_codex_plan_mode_simplified'] = True
        logger.info('PlanModeProcessor: gpt simplified Plan Mode notification')
    if _var_var_3:
        if not _var_var_7:
            _var_var_10 = get_multi_plan_process_notification()
            _var_var_6 = _var_var_6.replace('</system-notification>', _var_var_10 + '\n</system-notification>')
            _var_var_5['multimodel_plan_enabled'] = True
            logger.info('PlanModeProcessor: Multimodel Plan Workflow')
    else:
        pass
    if _var_var_4:
        if not _var_var_7:
            _var_var_11 = '\nCommunication Protocol'
            if _var_var_11 in _var_var_6:
                _var_var_12, _var_var_13 = _var_var_6.split(_var_var_11, 1)
                _var_var_6 = _var_var_12 + PLAN_WORKFLOW_SECTION + _var_var_11 + _var_var_13
            _var_var_5['independent_plan_subagent_enabled'] = True
            logger.info('PlanModeProcessor: Independent Plan Workflow included')
    else:
        pass
    logger.debug('PlanModeProcessor: No Plan Workflow')
    _var_var_6 = format_tool_names(_var_var_6)
    _var_var_14 = _get_context_subagent_type()
    _var_var_6 = _var_var_6.replace('{context_subagent_type}', _var_var_14)
    return (_var_var_6, _var_var_5)