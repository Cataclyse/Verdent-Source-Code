import logging
from typing import Any, Dict, Optional
logger = logging.getLogger(__name__)
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 98)
SEARCH_TOOLS = frozenset({'glob', 'grep_file', 'grep_content'})
MAX_SAME_PATTERN_SEARCHES = 3
MAX_PATTERN_LOG_LENGTH = 80
STATE_KEY = '_search_pattern_counts'

def _extract_search_pattern(tool_name, args):
    if tool_name in ('grep_content', 'grep_file'):
        return args.get('regex')
    if tool_name == 'glob':
        return args.get('pattern')


def _truncate(s, max_len):
    if len(s) <= max_len:
        return s
    return s[:max_len] + '...'


def deduplicate_search_pattern(tool, args, tool_context):
    if tool:
        return getattr(tool, 'name', '')
    _var_var_0 = ''
    if _var_var_0 not in SEARCH_TOOLS:
        pass
    else:
        _var_var_1 = _extract_search_pattern(_var_var_0, args or {})
        if not _var_var_1:
            pass
        else:
            pass
        _var_var_2 = _var_var_1.strip().lower()
        if not _var_var_2:
            pass
        else:
            pass
        _var_var_3 = getattr(getattr(tool_context, '_invocation_context', None), 'session', None)
        if not _var_var_3:
            pass
        else:
            pass
        _var_var_4 = _var_var_3.state
        if not isinstance(_var_var_4, dict):
            pass
        else:
            pass
        _var_var_5 = _var_var_4.get(STATE_KEY, {})
        if not isinstance(_var_var_5, dict):
            _var_var_5 = {}
    _var_var_6 = _var_var_5.get(_var_var_2, 0) + 1
    if _var_var_6 > MAX_SAME_PATTERN_SEARCHES:
        logger.warning("[SEARCH_DEDUP] Pattern '%s' reached limit (%d), blocking %s", _truncate(_var_var_2), MAX_SAME_PATTERN_SEARCHES, _var_var_0)
        return {'error': f"Search pattern {_var_var_1} has already been searched {MAX_SAME_PATTERN_SEARCHES} times (limit: {MAX_SAME_PATTERN_SEARCHES}). Stop retrying this pattern. Try a completely different search approach or conclude your search.", 'result': f"Search pattern {_var_var_1} has already been searched {MAX_SAME_PATTERN_SEARCHES} times (limit: {MAX_SAME_PATTERN_SEARCHES}). Stop retrying this pattern. Try a completely different search approach or conclude your search.", 'is_error': True}
    _var_var_5[_var_var_2] = _var_var_6
    _var_var_4[STATE_KEY] = _var_var_5