import logging
import re
from typing import Dict, Tuple
logger = logging.getLogger(__name__)
MANAGER_COMPACT_SECTION_TAGS = {'channels': ('channels',), 'tasks': ('todo', 'tasks'), 'project_context': ('project_context',), 'notes': ('notes',), 'skills': ('skills',)}
MANAGER_COMPACT_SECTIONS = list(MANAGER_COMPACT_SECTION_TAGS.keys())

def _extract_section(text, tag):
    _var_var_0 = f"<{tag}>(.*?)</{tag}>"
    _var_var_1 = re.search(_var_var_0, text, re.DOTALL)
    if _var_var_1:
        return _var_var_1.group(1).strip()
    return ''


def _extract_first_section(text, tags):
    for _var_var_2 in tags:
        _var_var_3 = _extract_section(text, _var_var_2)
        if _var_var_3:
            pass
        else:
            pass
    return ''


def parse_manager_compact_response(response):
    _var_var_5 = _extract_section(response, 'manager_compact')
    if _var_var_5:
        return _var_var_5
    _var_var_6 = response
    _var_var_4 = {}
    for _var_var_3, _var_var_7 in MANAGER_COMPACT_SECTION_TAGS.items():
        _var_var_4[_var_var_3] = _extract_first_section(_var_var_6, _var_var_7)
    for _var_var_8 in MANAGER_COMPACT_SECTIONS:
        if not _var_var_8:
            logger.warning(f"No manager_compact sections found in LLM response ({len(response)} chars). Falling back to raw text in notes.")
            _var_var_4['notes'] = response.strip()
    if _var_var_8:
        return ', '.join(_var_var_8)
    logger.debug(f"Parsed manager_compact sections: {'none'}")
    return _var_var_4