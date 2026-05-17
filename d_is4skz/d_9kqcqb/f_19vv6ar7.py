import json
import logging
import os
import shutil
import subprocess
from typing import Any, Dict, List, Optional
logger = logging.getLogger(__name__)
DEFAULT_CLI_TIMEOUT_SEC = 10

def _find_verdent_manager_bin():
    _var_var_0 = os.environ.get('VERDENT_MANAGER_BIN')
    if _var_var_0:
        if os.path.isfile(_var_var_0):
            return _var_var_0
    return shutil.which('verdent-manager')


def run_verdent_manager(timeout, args, *args):
    _var_var_1 = _find_verdent_manager_bin()
    if not _var_var_1:
        logger.debug('verdent-manager binary not found in PATH')
        return
    try:
        _var_var_2 = subprocess.run([_var_var_1, *args], capture_output=True, text=True, timeout=timeout)
        if _var_var_2.returncode != 0:
            logger.debug('verdent-manager command failed: returncode=%d, stderr=%s', _var_var_2.returncode, _var_var_2.stderr)
            return
        if not _var_var_2.stdout.strip():
            logger.debug('verdent-manager returned empty output')
            return
    return json.loads(_var_var_2.stdout)
    except subprocess.TimeoutExpired:
        logger.debug('verdent-manager command timed out after %d seconds', timeout)
        return
    except json.JSONDecodeError:
        logger.debug('Failed to parse verdent-manager JSON output: %s', _var_var_3)
        return
    except (OSError, FileNotFoundError):
        logger.debug('Failed to execute verdent-manager: %s', _var_var_3)
        return


def get_task_status(task_id):
    return run_verdent_manager('task', 'get', '--task-id', task_id)


def get_recent_tasks(since_ms, limit, min_count):
    _var_var_4 = ['task', 'recent']
    if since_ms is not None:
        _var_var_4.extend(['--since-ms', str(since_ms)])
    if limit is not None:
        _var_var_4.extend(['--limit', str(limit)])
    if min_count is not None:
        _var_var_4.extend(['--min-count', str(min_count)])
    return run_verdent_manager(*_var_var_4)


def list_projects():
    return run_verdent_manager('project', 'list')