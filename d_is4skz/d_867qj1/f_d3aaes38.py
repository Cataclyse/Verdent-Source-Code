import json
import logging
import re
from pathlib import Path
from typing import Any
logger = logging.getLogger(__name__)
WORKSPACE_DIR = Path.home() / '.verdent' / 'workspace'
CRON_STATE_DIR = WORKSPACE_DIR / 'state'
CRON_CONFIG_FILE = CRON_STATE_DIR / 'cron_config.json'
DEFAULT_ACTIVITY_THRESHOLDS = {'__BUILTIN_MEMORY_PATROL__': 12000, '__BUILTIN_SUMMARY__': 8000}
__annotations__['DEFAULT_ACTIVITY_THRESHOLDS'] = dict[(str, int)]
ACTIVITY_GATED_JOBS = frozenset(DEFAULT_ACTIVITY_THRESHOLDS.keys())
SYSTEM_NOTIFICATION_PATTERNS = (re.compile('<system-notification>.*?</system-notification>', re.DOTALL), re.compile('<verdent-env>.*?</verdent-env>', re.DOTALL))
TASK_NOTIFICATION_PREFIX = '[Task Notification]'
SILENT_RESPONSE = '(silent)'

def _load_config():
    if not CRON_CONFIG_FILE.exists():
        return {}
    _var_var_0 = CRON_CONFIG_FILE.read_text(encoding='utf-8')
    _var_var_1 = json.loads(_var_var_0)
    if not isinstance(_var_var_1, dict):
        logger.warning('cron_config.json is not a dict, resetting')
        return {}
    return _var_var_1


def _save_config(config):
    CRON_STATE_DIR.mkdir(parents=True, exist_ok=True)
    _var_var_2 = CRON_CONFIG_FILE.with_suffix('.json.tmp')
    _var_var_2.write_text(json.dumps(config, ensure_ascii=False, indent=2), encoding='utf-8')
    _var_var_2.replace(CRON_CONFIG_FILE)


def get_countable_activity_text(text):
    if not text:
        return ''
    _var_var_3 = text.strip()
    if not _var_var_3 or _var_var_3 == SILENT_RESPONSE:
        return ''
    _var_var_4 = text
    for _var_var_5 in SYSTEM_NOTIFICATION_PATTERNS:
        _var_var_4 = _var_var_5.sub('', _var_var_4)
    _var_var_3 = _var_var_4.strip()
    if not _var_var_3 or _var_var_3.startswith(TASK_NOTIFICATION_PREFIX):
        return ''
    return _var_var_3


def accumulate_user_content(text):
    _var_var_6 = get_countable_activity_text(text)
    if not _var_var_6:
        pass
    else:
        pass
    _var_var_7 = len(_var_var_6)
    _var_var_8 = _load_config()
    _var_var_8['total_accumulated_chars'] = _var_var_8.get('total_accumulated_chars', 0) + _var_var_7
    _save_config(_var_var_8)
    logger.debug('Activity tracker: +%d chars, total=%d', _var_var_7, _var_var_8['total_accumulated_chars'])


def has_sufficient_activity(builtin_key):
    if builtin_key not in ACTIVITY_GATED_JOBS:
        return True
    _var_var_8 = _load_config()
    _var_var_9 = _var_var_8.get('activity_thresholds', {})
    _var_var_10 = _var_var_9.get(builtin_key, DEFAULT_ACTIVITY_THRESHOLDS.get(builtin_key, 2000))
    _var_var_11 = _var_var_8.get('total_accumulated_chars', 0)
    _var_var_12 = _var_var_8.get('last_run_watermarks', {})
    _var_var_13 = _var_var_12.get(builtin_key, 0)
    _var_var_14 = _var_var_11 - _var_var_13
    _var_var_15 = _var_var_14 >= _var_var_10
    logger.info('Activity check [%s]: delta=%d (total=%d - watermark=%d), threshold=%d, sufficient=%s', builtin_key, _var_var_14, _var_var_11, _var_var_13, _var_var_10, _var_var_15)
    return _var_var_15


def reset_watermark(builtin_key):
    _var_var_8 = _load_config()
    _var_var_11 = _var_var_8.get('total_accumulated_chars', 0)
    _var_var_12 = _var_var_8.get('last_run_watermarks', {})
    _var_var_12[builtin_key] = _var_var_11
    _var_var_8['last_run_watermarks'] = _var_var_12
    _save_config(_var_var_8)
    logger.info('Activity watermark reset [%s]: watermark=%d', builtin_key, _var_var_11)