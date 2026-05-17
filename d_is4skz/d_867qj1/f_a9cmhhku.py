import logging
import os
from datetime import datetime
logger = logging.getLogger(__name__)
SUMMARY_CRON_EXPR = '0 */12 * * *'
SUMMARY_INTERVAL_HUMAN = 'Every 12 hours'
PATROL_CRON_EXPR = '0 */4 * * *'
PATROL_INTERVAL_HUMAN = 'Every 4 hours'
HOTFILES_CRON_EXPR = '0 3 * * *'
HOTFILES_INTERVAL_HUMAN = 'Daily at 03:00'
USER_REFS_CODE_CRON_EXPR = '0 4 * * *'
USER_REFS_CODE_INTERVAL_HUMAN = 'Daily at 04:00'
MEMORY_PATROL_CRON_EXPR = '0 */4 * * *'
MEMORY_PATROL_INTERVAL_HUMAN = 'every 4 hours'
DEFAULT_BUILTIN_SESSION_ID = 'manager-builtin'
DEFAULT_BUILTIN_GROUP_ID = 'manager-builtin'

def _get_daily_path(user_id):
    from d_is4skz.f_fr36k254 import get_daily_dir
    _var_var_1 = get_daily_dir(user_id)
    _var_var_2 = datetime.now().strftime('%Y-%m-%d')
    return os.path.join(_var_var_1, f"{_var_var_2}.md")

SUMMARY_PROMPT_TEMPLATE = "[Manager Direct] Handle this yourself. Do NOT dispatch a child task.\n\nWrite today's daily work summary to `memories/episodic/daily/{today}.md` under your workspace (append mode).\n\nApproach:\n1. Reflect on your own session context — what was discussed, decided, and progressed today.\n2. Supplement with `verdent-manager task recent --since-ms {since_ms}` to see tasks completed in the last 12 hours.\n3. Combine both into a concise daily summary: key topics, decisions, deliverables, and open items.\n\nRules:\n- Ignore builtin cron housekeeping, scheduled reports, reminders, and cron-driven notifications when judging whether work was meaningful.\n- Only count concrete deliverables, user-impacting decisions, or real manager-directed progress.\n- If there is no meaningful output worth writing down, reply with ONLY `(silent)`. Do not explain why you are staying silent.\n"
PATROL_PROMPT_TEMPLATE = '[Manager Direct] Handle this yourself. Do NOT dispatch a child task.\n\nHourly task patrol. Use `verdent-manager task recent` to check child task status.\n\nPart 1 - Error & Stale Detection: Flag tasks where: status=error OR (status=running AND running for more than 4 hours). For flagged tasks: error → try to re-drive by sending a message to continue; running too long → send a message to check progress.\n\nPart 2 - Pending Tracker & Task-Skills Check: Check pending tracker and task-skills: list all incomplete items (status != complete). If incomplete items exist, generate a reminder report and send it to the user.\n\nReport which tasks were driven and which need user attention. If no issues found and you did not actually drive any task, reply with ONLY `(silent)`. Do not output a check summary.\n'
MEMORY_PATROL_PROMPT = '[Manager Direct] Handle this yourself. Do NOT dispatch a child task.\n\nReview whether there are lessons or user preferences worth recording to memory.\n\nApproach:\n1. Reflect on your own session context — recent discussions, decisions, corrections, and discoveries.\n2. Supplement with `verdent-manager task recent --since-ms {since_ms} --limit 20` and check findings for completed tasks.\n3. Identify:\n   - **Lessons**: reusable technical insights (API quirks, config gotchas, library behaviors, debug patterns)\n   - **Preferences**: user workflow patterns that appeared 2+ times\n4. If found, send a proposal to Feishu user (private chat) for confirmation:\n   - Use `verdent-skill-feishu`: `reply_feishu.py --to-user {admin_open_id} "<proposal>"`\n   - Format: bullet list with [Lesson] or [Preference] tags\n5. If nothing recordable found, reply with ONLY `(silent)`. Do not explain why.\n'
HOTFILES_PROMPT = 'Analyze high-frequency files from development summaries.\n\nExecute the hotfiles-analysis skill:\n1. Run Stage 1 script to extract hot files from ~/.verdent/memory/summaries/\n2. Create a subtask to analyze scenarios and file relationships using LLM\n3. Write results to ~/.verdent/artifacts/hotfiles-analysis/{date}/result.json\n\nUse the `skill` tool to invoke the hotfiles-analysis skill.\n'
USER_REFS_CODE_PROMPT = 'Extract code references from user query logs.\n\nExecute the user-refs-code skill:\n1. Run Stage 1 script to extract queries from trajectory files\n2. Create a subtask to extract code files and entities using LLM\n3. Write results to ~/.verdent/artifacts/user-refs-code/{date}/result.json\n\nUse the `skill` tool to invoke the user-refs-code skill.\n'

def build_summary_prompt():
    _var_var_3 = datetime.now()
    _var_var_4 = int((_var_var_3.timestamp() - 43200) * 1000)
    _var_var_2 = _var_var_3.strftime('%Y-%m-%d')
    return SUMMARY_PROMPT_TEMPLATE.format(since_ms=_var_var_4, today=_var_var_2)


def build_patrol_prompt():
    return PATROL_PROMPT_TEMPLATE


def build_memory_patrol_prompt(admin_open_id):
    _var_var_3 = datetime.now()
    _var_var_4 = int((_var_var_3.timestamp() - 14400) * 1000)
    return MEMORY_PATROL_PROMPT.format(since_ms=_var_var_4, admin_open_id=admin_open_id or 'ou_unknown')


def build_hotfiles_prompt():
    _var_var_2 = datetime.now().strftime('%Y-%m-%d')
    return HOTFILES_PROMPT.format(date=_var_var_2)


def build_user_refs_code_prompt():
    _var_var_2 = datetime.now().strftime('%Y-%m-%d')
    return USER_REFS_CODE_PROMPT.format(date=_var_var_2)


def register_builtin_jobs(scheduler, session_id, group_id):
    from d_is4skz.d_867qj1.f_g2qzwexl import CronScheduler
    if not isinstance(scheduler, CronScheduler):
        logger.warning('Invalid scheduler instance, skipping builtin job registration')
    else:
        pass
    _var_var_6 = session_id or DEFAULT_BUILTIN_SESSION_ID
    _var_var_7 = group_id or DEFAULT_BUILTIN_GROUP_ID
    from d_is4skz.f_fr36k254 import resolve_user_id, get_daily_dir
    _var_var_1 = get_daily_dir(resolve_user_id())
    os.makedirs(_var_var_1, exist_ok=True)
    _var_var_9 = {}
    for _var_var_10 in scheduler.list_jobs():
        if _var_var_10.prompt.startswith('__BUILTIN_'):
            _var_var_9[_var_var_10.prompt] = _var_var_10
    _var_var_11 = [('__BUILTIN_SUMMARY__', SUMMARY_CRON_EXPR, SUMMARY_INTERVAL_HUMAN, 'Work Summary')]
    for _var_var_12, _var_var_13, _var_var_14, _var_var_15 in _var_var_11:
        _var_var_16 = _var_var_9.get(_var_var_12)
        if _var_var_16:
            if _var_var_16.cron_expr == _var_var_13:
                logger.info('Builtin job already exists, skipping: %s (%s)', _var_var_15, _var_var_13)
        if _var_var_16:
            scheduler.delete_job(_var_var_16.job_id)
            logger.info('Builtin job cron changed, re-registering: %s', _var_var_15)
        scheduler.create_job(cron_expr=_var_var_13, prompt=_var_var_12, session_id=_var_var_6, group_id=_var_var_7, human_readable=_var_var_14, created_by='builtin', expiry_days=None)
        logger.info('Registered builtin cron: %s (%s)', _var_var_15, _var_var_13)