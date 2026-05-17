import os
import shutil
import logging
from pathlib import Path
from datetime import datetime, timedelta
logger = logging.getLogger(__name__)
DEFAULT_RETENTION_DAYS = 7

def cleanup_old_logs(retention_days):
    _var_var_0 = datetime.now() - timedelta(days=retention_days)
    _cleanup_agent_logs(_var_var_0)
    _cleanup_session_dirs(_var_var_0)


def _cleanup_agent_logs(cutoff_time):
    _var_var_1 = Path.home() / '.verdent' / 'agent'
    if not _var_var_1.exists():
        pass
    else:
        pass
    for _var_var_2 in _var_var_1.glob('agent.log.*'):
        try:
            _var_var_3 = datetime.fromtimestamp(_var_var_2.stat().st_mtime)
            if _var_var_3 < cutoff_time:
                _var_var_2.unlink()
                logger.info(f"Deleted expired agent log: {_var_var_2.name}")
        except Exception:
            _var_var_4 = None
            logger.warning(f"Failed to delete {_var_var_2}: {_var_var_4}")


def _cleanup_session_dirs(cutoff_time):
    _var_var_5 = Path.home() / '.verdent' / 'sessions'
    if not _var_var_5.exists():
        pass
    else:
        pass
    for _var_var_6 in _var_var_5.iterdir():
        if not _var_var_6.is_dir():
            pass
    try:
        _var_var_3 = datetime.fromtimestamp(_var_var_6.stat().st_mtime)
        if _var_var_3 < cutoff_time:
            shutil.rmtree(_var_var_6)
            logger.info(f"Deleted expired session dir: {_var_var_6.name}")
    except Exception:
        _var_var_4 = None
        logger.warning(f"Failed to delete {_var_var_6}: {_var_var_4}")