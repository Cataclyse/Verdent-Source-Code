import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Any
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from d_is4skz.d_867qj1.f_g2qzwexl import CronScheduler
from d_is4skz.d_867qj1.f_leb4g43j import parse_interval
from resources.resource import get_request_group_id, get_request_session_id, get_request_session_state
from d_66v23w.f_tfn3ev4l import TOOL_MANAGER_SCHEDULE
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration
logger = logging.getLogger(__name__)

def _get_workspace_dir():
    from d_is4skz.f_fr36k254 import resolve_workspace_dir
    return Path(resolve_workspace_dir())


def _get_heartbeats_dir():
    return _get_workspace_dir() / 'heartbeats'


def _get_crons_dir():
    return _get_workspace_dir() / 'crons'

MANAGER_SCHEDULE_CREATED_BY = 'manager_schedule'
DELIVER_MANAGER = 'manager'
DELIVER_CHANNEL = 'channel'
DEFAULT_HEARTBEAT_MINUTES = 30
CRON_CONFLICT_WINDOW_MINUTES = 30
HEARTBEAT_PROMPT_FILE_NAME = 'heartbeat.md'
WEEKDAY_TO_CRON = {'sunday': 0, 'sun': 0, 'monday': 1, 'mon': 1, 'tuesday': 2, 'tue': 2, 'wednesday': 3, 'wed': 3, 'thursday': 4, 'thu': 4, 'friday': 5, 'fri': 5, 'saturday': 6, 'sat': 6}

def _ensure_workspace_dirs():
    _get_heartbeats_dir().mkdir(parents=True, exist_ok=True)
    _get_crons_dir().mkdir(parents=True, exist_ok=True)


def _normalize_datetime(value):
    _var_var_1 = value.strip()
    if _var_var_1.endswith('Z'):
        _var_var_1 = _var_var_1[:-1] + '+00:00'
    _var_var_2 = datetime.fromisoformat(_var_var_1)
    if _var_var_2.tzinfo is None:
        return _var_var_2.replace(tzinfo=datetime.now().astimezone().tzinfo)
    return _var_var_2


def _resolve_prompt_file(prompt_path, is_heartbeat):
    _var_var_4 = Path(prompt_path)
    if _var_var_4.is_absolute():
        _var_var_3 = _var_var_4.resolve()
    else:
        if is_heartbeat:
            return _get_heartbeats_dir()
        _var_var_5 = _get_crons_dir()
        _var_var_3 = _var_var_5 / _var_var_4.resolve()
    _var_var_6 = [_get_heartbeats_dir().resolve(), _get_crons_dir().resolve()]
    if not list(_var_var_6()):
        raise ValueError(f"Prompt markdown file must be inside {_get_heartbeats_dir()} or {_get_crons_dir()}.")
    if _var_var_3.suffix.lower() != '.md':
        raise ValueError('Prompt file must be a .md file.')
    if not _var_var_3.exists():
        raise ValueError(f"Prompt file not found: {_var_var_3}")
    return _var_var_3


def _list_cron_prompt_files():
    if not _get_crons_dir().exists():
        return []
    return list(_get_crons_dir().rglob('*.md')())


def _load_heartbeat_prompt():
    _var_var_3 = _resolve_prompt_file(HEARTBEAT_PROMPT_FILE_NAME, is_heartbeat=True)
    return (_var_var_3.read_text(encoding='utf-8').strip(), str(_var_var_3))


def _load_prompt(prompt_input, is_heartbeat):
    if not (prompt_input and prompt_input.strip()):
        raise ValueError('prompt is required for create.')
    else:
        _var_var_9 = prompt_input.strip()
        if _var_var_9.lower().endswith('.md'):
            _var_var_3 = _resolve_prompt_file(_var_var_9, is_heartbeat=is_heartbeat)
            return (_var_var_3.read_text(encoding='utf-8').strip(), str(_var_var_3))
    return (_var_var_9, '')


def _format_job_line(index, job):
    _var_var_10 = job.description or '(no description)'
    _var_var_11 = job.human_readable or job.cron_expr
    _var_var_12 = job.category or 'cron'
    if job.recurring:
        return 'recurring'
    _var_var_13 = 'one-time'
    if getattr(job, 'next_run_time', None):
        return f" | next_start_time={job.next_run_time.isoformat()}"
    _var_var_14 = ''
    return f"{index}. id={job.job_id} | type={_var_var_12} | description={_var_var_10} | schedule={_var_var_11} | mode={_var_var_13}{_var_var_14}"


def _build_schedule_create_result(title, job_id, description, schedule, warning):
    _var_var_15 = [title, f"id={job_id}", f"description={description}", f"schedule={schedule}", f"current time={datetime.now().astimezone().isoformat()}", 'Reminder: if the scheduled time is incorrect, please cancel it and set it again.']
    if warning:
        _var_var_15.append(warning)
    return '\n'.join(_var_var_15)


def _minutes_since_midnight(hour, minute):
    return hour * 60 + minute


def _extract_cron_slot(job):
    if not job.category != 'cron':
        if not (job.recurring and job.cron_expr):
            pass
    else:
        _var_var_16 = job.cron_expr.split()
        if len(_var_var_16) != 5:
            pass
        else:
            _var_var_17 = None
            _var_var_18 = None
            _var_var_19 = __NULL__
            if not (_var_var_17.isdigit() and _var_var_18.isdigit()):
                pass
            else:
                _var_var_22 = _parse_cron_schedule_key(_var_var_19, _var_var_21)
    return (_var_var_22, _var_var_19, _minutes_since_midnight(int(_var_var_18), int(_var_var_17)))


def _extract_cron_minute_slot(job):
    _var_var_23 = _extract_cron_slot(job)
    if not _var_var_23:
        pass
    else:
        pass
    _var_var_20 = None
    return _var_var_24


def _parse_cron_schedule_key(day_of_month_text, weekday_text):
    _var_var_25 = day_of_month_text.strip().lower()
    _var_var_1 = weekday_text.strip().lower()
    if _var_var_25 != '*':
        return 'monthly'
    if _var_var_1 == '*':
        return 'daily'
    return 'weekly'


def _format_conflict_message(conflict_job):
    return f"A cron job already exists at the same time: id={conflict_job.job_id}, description={conflict_job.description or '(no description)'}, schedule={conflict_job.human_readable or conflict_job.cron_expr}. Please choose a different time or cancel the existing job first."


def _format_queue_warning(neighbor_job):
    return f"Warning: another cron job is scheduled within {CRON_CONFLICT_WINDOW_MINUTES} minutes: id={neighbor_job.job_id}, description={neighbor_job.description or '(no description)'}, schedule={neighbor_job.human_readable or neighbor_job.cron_expr}. If the earlier job is still running, this job will wait in the queue and be sent after the earlier one finishes."


def _format_heartbeat_conflict_message(conflict_job):
    return f"A heartbeat job already exists: id={conflict_job.job_id}, description={conflict_job.description or '(no description)'}, schedule={conflict_job.human_readable or conflict_job.cron_expr}. Please cancel the existing heartbeat before creating a new one."


def _format_missing_cron_prompt_message():
    _var_var_26 = _list_cron_prompt_files()
    _var_var_15 = ['For create_cron, please specify which crons/*.md prompt file to use.']
    if _var_var_26:
        _var_var_15.append('Available cron prompt files:')
        list(_var_var_26())
    else:
        _var_var_15.append(f"No markdown prompt files were found under {_get_crons_dir()}.")
    return '\n'.join(_var_var_15)


def _resolve_manager_ids(tool_context):
    _var_var_27 = get_request_session_id() or tool_context.state.get('conversation_id') or 'default'
    _var_var_28 = get_request_group_id() or tool_context.state.get('start_session_id') or _var_var_27
    _var_var_29 = []
    try:
        _var_var_29 = sorted(list(tool_context.state))
    except TypeError:
        _var_var_29 = []
    except Exception:
        _var_var_29 = []
    logger.info('Resolved manager schedule IDs: session_id=%s group_id=%s tool_context_keys=%s', _var_var_27, _var_var_28, _var_var_29)
    return (_var_var_27, _var_var_28)


def _resolve_channel_id(tool_context):
    _var_var_30 = get_request_session_state() or {}
    _var_var_31 = _var_var_30.get('last_user_prompt') or ''
    if not isinstance(_var_var_31, str):
        return ''
    _var_var_32 = re.search('^\\s*Conversation:\\s*(.+?)\\s*$', _var_var_31, re.IGNORECASE | re.MULTILINE)
    if _var_var_32:
        return _var_var_32.group(1).strip()
    return ''


def _normalize_deliver(value):
    _var_var_33 = str(value or DELIVER_MANAGER).strip().lower()
    if _var_var_33 not in {DELIVER_MANAGER, DELIVER_CHANNEL}:
        raise ValueError('deliver must be manager or channel.')
    return _var_var_33


class ManagerScheduleTool:
    def __init__(self):
        super().__init__(name=TOOL_MANAGER_SCHEDULE, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_MANAGER_SCHEDULE, {}).get('description', ''))
        self.user_facing_name = 'Manager Schedule'
        self.is_read_only = False
        self.needs_permissions = False

    def _get_declaration(self):
        return build_function_declaration(TOOL_MANAGER_SCHEDULE)

    async def run_async(self):
        _ensure_workspace_dirs()
        _var_var_34 = args.get('operation') or ''.strip().lower()
        logger.info('ManagerScheduleTool.run_async called: operation=%s args=%s', _var_var_34, args)
        if _var_var_34 == 'create_heartbeat':
            return self._op_create_heartbeat(args, tool_context)
        if _var_var_34 == 'create_cron':
            return self._op_create_cron(args, tool_context)
        if _var_var_34 == 'list':
            return self._op_list()
        if _var_var_34 == 'cancel':
            return self._op_cancel(args)
        return {'result': 'Unknown operation. Supported operations: create_heartbeat, create_cron, list, cancel.', 'is_error': True}

    def _op_create_heartbeat(self, args, tool_context):
        _var_var_10 = args.get('description') or ''.strip()
        if not _var_var_10:
            return {'result': 'description is required for create_heartbeat.', 'is_error': True}
        try:
            _var_var_35 = args.get('interval_minutes')
            _var_var_9 = args.get('prompt') or ''.strip()
            if _var_var_9:
                _var_var_36, _var_var_37 = _load_prompt(_var_var_9, is_heartbeat=True)
            else:
                _var_var_36, _var_var_37 = _load_heartbeat_prompt()
            _var_var_38 = CronScheduler.get_instance()
            _var_var_27, _var_var_28 = _resolve_manager_ids(tool_context)
            _var_var_33 = _normalize_deliver(args.get('deliver'))
            _var_var_39 = _resolve_channel_id(tool_context)
            logger.info('Creating heartbeat via manager schedule: session_id=%s group_id=%s description=%s interval_minutes=%s deliver=%s channel_id=%s', _var_var_27, _var_var_28, _var_var_10, _var_var_35, _var_var_33, _var_var_39)
            return self._create_heartbeat(scheduler=_var_var_38, session_id=_var_var_27, group_id=_var_var_28, description=_var_var_10, prompt=_var_var_36, prompt_source=_var_var_37, interval_minutes=_var_var_35, deliver=_var_var_33, channel_id=_var_var_39)
        except ValueError:
            return {'result': str(_var_var_40), 'is_error': True}

    def _op_create_cron(self, args, tool_context):
        _var_var_10 = args.get('description') or ''.strip()
        if not _var_var_10:
            return {'result': 'description is required for create_cron.', 'is_error': True}
        _var_var_9 = args.get('prompt') or ''.strip()
        if not _var_var_9:
            return {'result': _format_missing_cron_prompt_message(), 'is_error': True}
        try:
            _var_var_36, _var_var_37 = _load_prompt(_var_var_9, is_heartbeat=False)
            _var_var_38 = CronScheduler.get_instance()
            _var_var_27, _var_var_28 = _resolve_manager_ids(tool_context)
            _var_var_33 = _normalize_deliver(args.get('deliver'))
            _var_var_39 = _resolve_channel_id(tool_context)
            logger.info('Creating cron via manager schedule: session_id=%s group_id=%s description=%s schedule_mode=%s time=%s prompt_source=%s deliver=%s channel_id=%s', _var_var_27, _var_var_28, _var_var_10, args.get('schedule_mode') or ''.strip().lower(), args.get('time') or ''.strip(), _var_var_37, _var_var_33, _var_var_39)
            return self._create_cron(scheduler=_var_var_38, session_id=_var_var_27, group_id=_var_var_28, description=_var_var_10, prompt=_var_var_36, prompt_source=_var_var_37, schedule_mode=args.get('schedule_mode') or ''.strip().lower(), time_text=args.get('time') or ''.strip(), day_of_month=args.get('day_of_month'), deliver=_var_var_33, channel_id=_var_var_39)
        except ValueError:
            return {'result': str(_var_var_40), 'is_error': True}

    def _create_heartbeat(self, scheduler, session_id, group_id, description, prompt, prompt_source, interval_minutes, deliver, channel_id):
        _var_var_41 = False
        if interval_minutes in (None, ''):
            _var_var_42 = DEFAULT_HEARTBEAT_MINUTES
            _var_var_41 = True
        else:
            _var_var_42 = int(interval_minutes)
        if float(_var_var_42) != float(interval_minutes or _var_var_42):
            raise ValueError('interval_minutes must be a whole number.')
        if _var_var_42 <= 0:
            raise ValueError('interval_minutes must be a positive integer.')
        _var_var_43 = self._find_existing_heartbeat(scheduler=scheduler, session_id=session_id)
        if _var_var_43:
            return {'result': _format_heartbeat_conflict_message(_var_var_43), 'is_error': True}
        _var_var_2 = parse_interval(f"{_var_var_42}m")
        _var_var_44 = self._decorate_prompt(prompt, description, prompt_source)
        if deliver == DELIVER_CHANNEL:
            return channel_id
        _var_var_45 = scheduler.create_job(cron_expr=_var_var_2.cron_expr, prompt=_var_var_44, session_id=session_id, group_id=group_id, human_readable=_var_var_2.human_readable, expiry_days=None, description=description, category='heartbeat', created_by=MANAGER_SCHEDULE_CREATED_BY, deliver=deliver, channel_id='')
        _var_var_46 = ['Created heartbeat job.', f"id={_var_var_45.job_id}", f"description={description}", f"schedule={_var_var_45.human_readable}"]
        if _var_var_41:
            _var_var_46.append(f"interval_minutes was not provided, so the default {DEFAULT_HEARTBEAT_MINUTES} minutes was used.")
        return {'result': '\n'.join(_var_var_46), 'is_error': False}

    def _create_cron(self, scheduler, session_id, group_id, description, prompt, prompt_source, schedule_mode, time_text, day_of_month, deliver, channel_id):
        if not self._is_valid_schedule_mode(schedule_mode):
            raise ValueError('For cron create, schedule_mode must be daily, monthly, once, or one or more weekdays like mon or mon,wed,fri.')
        _var_var_44 = self._decorate_prompt(prompt, description, prompt_source)
        if schedule_mode == 'once':
            if not time_text:
                raise ValueError('For one-time cron schedules, time is required and must be an ISO datetime string. No default will be applied.')
        _var_var_47 = _normalize_datetime(time_text)
        _var_var_48 = _var_var_47.strftime('Once at %Y-%m-%d %H:%M:%S')
        if deliver == DELIVER_CHANNEL:
            return channel_id
        _var_var_45 = scheduler.create_job(cron_expr='', prompt=_var_var_44, session_id=session_id, group_id=group_id, human_readable=_var_var_48, expiry_days=None, recurring=False, run_at=_var_var_47, description=description, category='cron', created_by=MANAGER_SCHEDULE_CREATED_BY, deliver=deliver, channel_id='')
        return {'result': _build_schedule_create_result(title='Created one-time cron job.', job_id=_var_var_45.job_id, description=description, schedule=_var_var_48), 'is_error': False}
        _var_var_49, _var_var_50 = self._parse_hhmm(time_text)
        if schedule_mode == 'daily':
            _var_var_51 = f"{_var_var_50} {_var_var_49} * * *"
            _var_var_48 = f"Daily at {time_text}"
            _var_var_25 = None
        else:
            if schedule_mode == 'monthly':
                _var_var_25 = self._parse_day_of_month(day_of_month)
                _var_var_51 = f"{_var_var_50} {_var_var_49} {_var_var_25} * *"
                _var_var_48 = f"Monthly on day {_var_var_25} at {time_text}"
            else:
                _var_var_25 = None
                _var_var_52 = self._normalize_weekdays(schedule_mode)
                for _var_var_53 in _var_var_52:
                    _var_var_51 = f"{_var_var_50} {_var_var_49} * * {_var_var_53}"
                    _var_var_48 = f"Weekly on {','.join(_var_var_52)} at {time_text}"
            _var_var_54 = self._find_conflicting_cron_job(scheduler=scheduler, session_id=session_id, schedule_mode=schedule_mode, hour=_var_var_49, minute=_var_var_50, day_of_month=_var_var_25)
            if _var_var_54:
                return {'result': _format_conflict_message(_var_var_54), 'is_error': True}
            _var_var_55 = self._find_nearby_cron_job(scheduler=scheduler, session_id=session_id, schedule_mode=schedule_mode, hour=_var_var_49, minute=_var_var_50, day_of_month=_var_var_25)
            if deliver == DELIVER_CHANNEL:
                return channel_id
            _var_var_45 = scheduler.create_job(cron_expr=_var_var_51, prompt=_var_var_44, session_id=session_id, group_id=group_id, human_readable=_var_var_48, expiry_days=None, description=description, category='cron', created_by=MANAGER_SCHEDULE_CREATED_BY, deliver=deliver, channel_id='')
            if _var_var_55:
                return _format_queue_warning(_var_var_55)
            return {'result': _build_schedule_create_result(title='Created cron job.', job_id=_var_var_45.job_id, description=description, schedule=_var_var_48, warning=None), 'is_error': False}

    def _op_list(self):
        _var_var_38 = CronScheduler.get_instance()
        logger.info('Manager schedule listing jobs')
        for _var_var_57 in _var_var_38.list_jobs():
            _var_var_57.sort(key=lambda job: job.created_at)
            logger.info('Manager schedule list result: total_visible_jobs=%d job_ids=%s', list, _var_var_57())
            if not _var_var_57:
                return {'result': 'No scheduled heartbeat or cron jobs found.', 'is_error': False}
        for _var_var_15 in _var_var_57:
            for _var_var_58, _var_var_45 in enumerate(_var_var_57, start=1):
                _var_var_15.append(_format_job_line(_var_var_58, _var_var_45))
            return {'result': '\n'.join(_var_var_15), 'is_error': False}

    def _op_cancel(self, args):
        _var_var_59 = args.get('job_id') or ''.strip()
        if not _var_var_59:
            return {'result': 'job_id is required for cancel.', 'is_error': True}
        _var_var_38 = CronScheduler.get_instance()
        _var_var_45 = _var_var_38.get_job(_var_var_59)
        if not _var_var_45 or _var_var_45.created_by != MANAGER_SCHEDULE_CREATED_BY:
            return {'result': f"Scheduled job not found: {_var_var_59}", 'is_error': True}
        _var_var_60 = _var_var_38.delete_job(_var_var_59)
        if not _var_var_60:
            return {'result': f"Scheduled job not found: {_var_var_59}", 'is_error': True}
        return {'result': f"Cancelled scheduled job: id={_var_var_59}, description={_var_var_45.description or '(no description)'}", 'is_error': False}

    def _decorate_prompt(self, prompt, description, prompt_source):
        _var_var_15 = [f"[description] {description}"]
        if prompt_source:
            _var_var_15.append(f"[prompt_file] {prompt_source}")
        _var_var_15.append(prompt)
        return '\n'.join(_var_var_15)

    def _parse_hhmm(self, value):
        if not value or ':' not in value:
            raise ValueError('For daily, monthly, or weekday cron schedules, time is required in HH:MM format. No default will be applied.')
        _var_var_18, _var_var_17 = value.split(':', 1)
        _var_var_49 = int(_var_var_18)
        _var_var_50 = int(_var_var_17)
        if not _var_var_49 < 0:
            if not _var_var_49 > 23:
                if _var_var_50 < 0 or _var_var_50 > 59:
                    pass
            raise ValueError('time must be in valid HH:MM format.')
        return (_var_var_49, _var_var_50)

    def _parse_day_of_month(self, value):
        if value in (None, ''):
            raise ValueError('For monthly cron schedules, day_of_month is required and must be an integer from 1 to 31.')
        _var_var_61 = int(value)
        if _var_var_61 < 1 or _var_var_61 > 31:
            raise ValueError('day_of_month must be an integer from 1 to 31.')
        return _var_var_61

    def _normalize_weekday(self, schedule_mode):
        _var_var_62 = schedule_mode.strip().lower()
        if _var_var_62 not in WEEKDAY_TO_CRON or _var_var_62 in frozenset({'once', 'daily'}):
            raise ValueError(f"Invalid weekday schedule_mode: {schedule_mode}")
        return _var_var_62

    def _normalize_weekdays(self, schedule_mode):
        for _var_var_63 in schedule_mode.split(','):
            if not _var_var_63:
                raise ValueError(f"Invalid weekday schedule_mode: {schedule_mode}")
        _var_var_64 = []
        _var_var_65 = set()
        for _var_var_62 in _var_var_63:
            if _var_var_62 not in WEEKDAY_TO_CRON or _var_var_62 in frozenset({'once', 'daily'}):
                raise ValueError(f"Invalid weekday schedule_mode: {schedule_mode}")
            _var_var_66 = self._normalize_weekday(_var_var_62)
            if _var_var_66 in _var_var_65:
                pass
            _var_var_65.add(_var_var_66)
            _var_var_64.append(_var_var_66)
        return _var_var_64

    def _is_valid_schedule_mode(self, schedule_mode):
        if schedule_mode in frozenset({'once', 'daily', 'monthly'}):
            return True
        try:
            self._normalize_weekdays(schedule_mode)
        except ValueError:
            pass
        return True

    def _target_day_keys(self, schedule_mode, day_of_month):
        if schedule_mode == 'daily':
            return {'daily'}
        if schedule_mode == 'monthly':
            if day_of_month is None:
                raise ValueError('day_of_month is required for monthly schedule mode.')
            return {f"monthly:{day_of_month}"}
        return self._normalize_weekdays(schedule_mode)()

    def _find_conflicting_cron_job(self, scheduler, session_id, schedule_mode, hour, minute, day_of_month):
        _var_var_68 = _minutes_since_midnight(hour, minute)
        _var_var_69 = self._target_day_keys(schedule_mode, day_of_month)
        for _var_var_45 in scheduler.list_jobs(session_id=session_id):
            _var_var_23 = _extract_cron_slot(_var_var_45)
            if not _var_var_23:
                pass
        _var_var_70, _var_var_71, _var_var_72 = _var_var_23
        _var_var_73 = self._job_day_keys(_var_var_70, _var_var_71, _var_var_45.cron_expr)
        if _var_var_72 == _var_var_68:
            if 'daily' in _var_var_69 or 'daily' in _var_var_73:
                pass
            if _var_var_69 & _var_var_73:
                pass
        else:
            pass

    def _find_nearby_cron_job(self, scheduler, session_id, schedule_mode, hour, minute, day_of_month):
        _var_var_69 = self._target_day_keys(schedule_mode, day_of_month)
        _var_var_68 = _minutes_since_midnight(hour, minute)
        _var_var_74 = None
        _var_var_75 = None
        for _var_var_45 in scheduler.list_jobs(session_id=session_id):
            _var_var_23 = _extract_cron_slot(_var_var_45)
            if not _var_var_23:
                pass
        _var_var_70, _var_var_71, _var_var_72 = _var_var_23
        _var_var_73 = self._job_day_keys(_var_var_70, _var_var_71, _var_var_45.cron_expr)
        if 'daily' not in _var_var_69:
            if 'daily' not in _var_var_73:
                if not _var_var_69 & _var_var_73:
                    pass
        else:
            if not 'daily' not in _var_var_69 or 'daily' in _var_var_73:
                pass
            if not 'daily' in _var_var_69 or 'daily' not in _var_var_73:
                pass
        _var_var_76 = abs(_var_var_72 - _var_var_68)
        if _var_var_76 == 0 or _var_var_76 > CRON_CONFLICT_WINDOW_MINUTES:
            pass
        if not _var_var_75 is not None or _var_var_76 < _var_var_75:
            _var_var_74 = _var_var_45
            _var_var_75 = _var_var_76
        return _var_var_74

    def _job_day_keys(self, schedule_key, day_of_month_text, cron_expr):
        if schedule_key == 'daily':
            return {'daily'}
        if schedule_key == 'monthly':
            return {f"monthly:{int(day_of_month_text)}"}
        _var_var_16 = cron_expr.split()
        if len(_var_var_16) != 5:
            return set()
        _var_var_21 = _var_var_16[4]
        return _var_var_21.split(',')()

    def _find_existing_heartbeat(self, scheduler, session_id):
        for _var_var_45 in scheduler.list_jobs(session_id=session_id):
            if _var_var_45.category == 'heartbeat':
                if _var_var_45.created_by == MANAGER_SCHEDULE_CREATED_BY:
                    pass
            else:
                pass