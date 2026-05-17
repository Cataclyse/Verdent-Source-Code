import json
import logging
import os
from pathlib import Path
from typing import Optional
from google.adk.agents.callback_context import CallbackContext
from google.adk.models import LlmRequest
from google.genai import types
logger = logging.getLogger(__name__)
MEMORY_QUERY_ARTIFACTS_DIR = Path.home() / '.verdent' / 'artifacts' / 'memory-query'

def memory_query_result_injection_callback(callback_context, llm_request):
    try:
        _var_var_0 = callback_context.session.id
        if not _var_var_0:
            logger.debug('No session_id found, skipping memory query injection')
        else:
            pass
        _var_var_1 = MEMORY_QUERY_ARTIFACTS_DIR / _var_var_0 / 'result.json'
        if not _var_var_1.exists():
            pass
        else:
            pass
        try:
            with open(_var_var_1, 'r', encoding='utf-8') as _var_var_2:
                _var_var_3 = _var_var_2.read()
        except Exception:
            _var_var_4 = None
            logger.warning(f"Failed to read memory query result file {_var_var_1}: {_var_var_4}")
    try:
        os.remove(_var_var_1)
        logger.debug(f"Deleted memory query result file: {_var_var_1}")
    except Exception:
        _var_var_4 = None
        logger.warning(f"Failed to delete memory query result file {_var_var_1}: {_var_var_4}")
    try:
        _var_var_5 = json.loads(_var_var_3)
    except json.JSONDecodeError:
        _var_var_4 = None
        logger.warning(f"Failed to parse memory query result JSON: {_var_var_4}")
    _var_var_6 = _format_memory_notification(_var_var_5)
    if not _var_var_6:
        logger.debug('Memory query result is empty, skipping injection')
    else:
        pass
    _var_var_7 = types.Content(role='user', parts=[types.Part(text=_var_var_6)])
    if llm_request.contents is None:
        llm_request.contents = []
    llm_request.contents.append(_var_var_7)
    logger.info('Injected memory query result as system-notification')
    logger.debug(f"Memory notification preview: {_var_var_6[:200]}...")
    except Exception:
        _var_var_4 = None
        logger.warning(f"Error in memory_query_result_injection_callback: {_var_var_4}")


def _format_memory_notification(memory_data):
    _var_var_8 = []
    _var_var_9 = memory_data.get('relevant_lessons', [])
    if _var_var_9:
        _var_var_8.append('**Relevant Lessons:**')
        for _var_var_10 in _var_var_9:
            _var_var_8.append(f"- {_var_var_10}")
        _var_var_8.append('')
    _var_var_11 = memory_data.get('project_context', {})
    if _var_var_11:
        _var_var_8.append('**Project Context:**')
        for _var_var_12, _var_var_13 in _var_var_11.items():
            _var_var_8.append(f"- **{_var_var_12}**: {_var_var_13}")
        _var_var_8.append('')
    _var_var_14 = memory_data.get('mistakes_to_avoid', [])
    if _var_var_14:
        _var_var_8.append('**Mistakes to Avoid:**')
        for _var_var_15 in _var_var_14:
            _var_var_8.append(f"- {_var_var_15}")
        _var_var_8.append('')
    _var_var_16 = memory_data.get('complexity_signals', [])
    if _var_var_16:
        _var_var_8.append('**Complexity Signals:**')
        for _var_var_17 in _var_var_16:
            _var_var_8.append(f"- {_var_var_17}")
        _var_var_8.append('')
    if not _var_var_8:
        return ''
    _var_var_18 = '\n'.join(_var_var_8).strip()
    return f"<system-notification>\n[Memory Query Result]\n\n{_var_var_18}\n</system-notification>"