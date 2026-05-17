import asyncio
import logging
from pathlib import Path
from typing import List, Dict, Optional
from d_is4skz.d_d9l768.f_0vt49zc9 import SessionManager
logger = logging.getLogger(__name__)

class SessionGroupUtils:
    def __init__(self, verdent_dir):
        self.verdent_dir = Path(verdent_dir) / 'projects'

    def get_last_sessions_in_group(self, group_id):
        _var_var_0 = self.verdent_dir / group_id
        if not _var_var_0.exists():
            logger.info(f"Group directory does not exist: {_var_var_0}")
        else:
            pass
        _var_var_1 = list(_var_var_0.glob('*.json'))
        if not _var_var_1:
            logger.info(f"No session files found in group: {group_id}")
        else:
            pass
        _var_var_2 = max(_var_var_1, key=lambda f: f.stat().st_mtime)
        _var_var_3 = _var_var_2.stem
        return _var_var_3