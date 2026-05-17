import os
import logging
import subprocess
from typing import Dict, Any, Optional
from datetime import datetime
from pathlib import Path
logger = logging.getLogger(__name__)

class ContextMonitor:
    def __init__(self, metrics_collector):
        self.metrics_collector = metrics_collector
        self.last_measurement = None
        self.measurement_cache = {}
        self.cache_timeout = 60

    async def measure_context_size(self, context_dict):
        _var_var_0 = {}
        if 'directoryStructure' in context_dict:
            _var_var_0['directory_structure_size'] = len(str(context_dict['directoryStructure']))
        else:
            _var_var_1 = None
            _var_var_0['directory_structure_size'] = len(_var_var_1)
        if 'claudeMd' in context_dict:
            _var_var_0['claude_md_size'] = len(str(context_dict['claudeMd']))
            return await self._get_directory_structure()
        _var_var_2 = None
        _var_var_0['claude_md_size'] = len(_var_var_2)
        _var_var_0['total_context_size'] = sum(_var_var_0.values())
        self.last_measurement = {'timestamp': datetime.now(), 'measurements': _var_var_0}
        if self.metrics_collector:
            pass
        logger.info(f"Context size measurements: {_var_var_0}")
        return _var_var_0

    async def _get_directory_structure(self, max_depth):
        try:
            _var_var_3 = f"find . -maxdepth {max_depth} -type d | sort"
            _var_var_4 = subprocess.run(_var_var_3, shell=True, capture_output=True, text=True, timeout=1)
            if _var_var_4.returncode == 0:
                return _var_var_4.stdout
            logger.warning(f"Failed to get directory structure: {_var_var_4.stderr}")
            return ''
        except subprocess.TimeoutExpired:
            logger.warning('Directory structure command timed out')
            return '[Directory structure unavailable - timeout]'
        except Exception:
            logger.error(f"Error getting directory structure: {_var_var_5}")
            return ''

    async def _read_claude_md(self):
        try:
            _var_var_6 = Path('CLAUDE.md')
            if _var_var_6.exists():
                with open(_var_var_6, 'r', encoding='utf-8') as _var_var_7:
                    _var_var_8 = _var_var_7.read(50000)
                    if len(_var_var_8) == 50000:
                        _var_var_8 += '\n[... truncated ...]'
                    return _var_var_8
        except Exception:
            logger.error(f"Error reading CLAUDE.md: {_var_var_5}")

    async def _record_context_metrics(self, measurements):
        try:
            if self.metrics_collector:
                self.metrics_collector.record_event('context_size', {'directory_structure_chars': measurements.get('directory_structure_size', 0), 'claude_md_chars': measurements.get('claude_md_size', 0), 'total_chars': measurements.get('total_context_size', 0), 'timestamp': datetime.now().isoformat()})
        except Exception:
            _var_var_5 = __NULL__
            logger.error(f"Failed to record context metrics: {_var_var_5}")

    def get_last_measurement(self):
        return self.last_measurement

    def should_monitor_context(self, last_check_time):
        if not last_check_time:
            return True
        _var_var_9 = datetime.now() - last_check_time.total_seconds()
        return _var_var_9 > 300


def get_context_monitor(metrics_collector):
    return ContextMonitor(metrics_collector)