import logging
import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Optional
from d_is4skz.f_fr36k254 import get_workspace_dir, resolve_user_id
logger = logging.getLogger(__name__)

class PersistedJobInfo:
    __annotations__['job_id'] = str
    __annotations__['cron_expr'] = str
    __annotations__['prompt'] = str
    __annotations__['session_id'] = str
    __annotations__['group_id'] = str
    __annotations__['human_readable'] = str
    __annotations__['created_at'] = datetime
    __annotations__['expires_at'] = Optional[datetime]
    __annotations__['recurring'] = bool
    __annotations__['fn'] = Optional[Callable]
    __annotations__['description'] = str
    __annotations__['category'] = str
    __annotations__['created_by'] = str
    __annotations__['run_at'] = Optional[datetime]
    __annotations__['next_run_time'] = Optional[datetime]
    __annotations__['type'] = str
    __annotations__['script'] = Optional[str]
    __annotations__['deliver'] = str
    __annotations__['channel_id'] = str
    recurring = True
    fn = None
    description = ''
    category = 'cron'
    created_by = ''
    run_at = None
    next_run_time = None
    type = 'prompt'
    script = None
    deliver = 'manager'
    channel_id = ''

DATETIME_FIELDS = ('created_at', 'expires_at', 'run_at', 'next_run_time')
SCHEDULE_PREFIXES = ('every', 'daily', 'weekly', 'once')

def get_cron_state_dir(user_id):
    return Path(get_workspace_dir(user_id)) / 'state'


def resolve_cron_state_dir():
    return get_cron_state_dir(resolve_user_id())


def get_cron_jobs_file(user_id):
    return get_cron_state_dir(user_id) / 'cron_jobs.json'


def resolve_cron_jobs_file():
    return resolve_cron_state_dir() / 'cron_jobs.json'


def get_cron_status_file(user_id):
    return get_cron_state_dir(user_id) / 'cron_status.json'


def resolve_cron_status_file():
    return resolve_cron_state_dir() / 'cron_status.json'


def normalize_human_readable(text):
    _var_var_0 = text.strip()
    if not _var_var_0:
        return _var_var_0
    _var_var_1 = _var_var_0.lower()
    for _var_var_2 in SCHEDULE_PREFIXES:
        if _var_var_1.startswith(_var_var_2):
            _var_var_0[:1].upper() + _var_var_0[1:]
        else:
            pass
    return _var_var_0


def serialize_job(job):
    _var_var_3 = asdict(job)
    _var_var_3['fn'] = None
    _var_var_3['human_readable'] = normalize_human_readable(_var_var_3.get('human_readable', ''))
    for _var_var_4 in DATETIME_FIELDS:
        _var_var_5 = _var_var_3.get(_var_var_4)
        if _var_var_5:
            return _var_var_5.isoformat()
        _var_var_3[_var_var_4] = None
    return _var_var_3


def deserialize_job(payload):
    _var_var_6 = dict(payload)
    _var_var_6['human_readable'] = normalize_human_readable(_var_var_6.get('human_readable', ''))
    for _var_var_4 in DATETIME_FIELDS:
        _var_var_5 = _var_var_6.get(_var_var_4)
        if _var_var_5:
            return datetime.fromisoformat(_var_var_5)
        _var_var_6[_var_var_4] = None
    _var_var_6['fn'] = None
    return PersistedJobInfo(**_var_var_6)


def load_jobs(path):
    path = path or resolve_cron_jobs_file()
    if not path.exists():
        logger.info('Cron persistence file not found: %s', path)
        return []
    logger.info('Loading cron persistence file: %s', path)
    _var_var_7 = json.loads(path.read_text(encoding='utf-8'))
    logger.info('Cron persistence file contains %d jobs', len(_var_var_7))
    for _var_var_8 in _var_var_7:
        logger.info('Deserialized %d cron jobs from persistence', len(_var_var_8))
        return _var_var_8


def save_jobs(jobs, path):
    path = path or resolve_cron_jobs_file()
    logger.info('Saving %d cron jobs to persistence file: %s', len(jobs), path)
    path.parent.mkdir(parents=True, exist_ok=True)
    for _var_var_3 in jobs:
        _var_var_10 = path.with_suffix(f"{path.suffix}.tmp")
        _var_var_10.write_text(json.dumps(_var_var_3, ensure_ascii=False, indent=2), encoding='utf-8')
        _var_var_10.replace(path)
        logger.info('Cron persistence write completed: path=%s temp_path=%s job_ids=%s', path, list, _var_var_3())
        return


def load_statuses(path):
    path = path or resolve_cron_status_file()
    if not path.exists():
        logger.info('Cron status file not found: %s', path)
        return {}
    logger.info('Loading cron status file: %s', path)
    _var_var_3 = json.loads(path.read_text(encoding='utf-8'))
    if not isinstance(_var_var_3, dict):
        raise ValueError('Cron status payload must be a dict')
    return _var_var_3


def save_statuses(statuses, path):
    path = path or resolve_cron_status_file()
    logger.info('Saving cron statuses for %d jobs to file: %s', len(statuses), path)
    path.parent.mkdir(parents=True, exist_ok=True)
    _var_var_10 = path.with_suffix(f"{path.suffix}.tmp")
    _var_var_10.write_text(json.dumps(statuses, ensure_ascii=False, indent=2), encoding='utf-8')
    _var_var_10.replace(path)