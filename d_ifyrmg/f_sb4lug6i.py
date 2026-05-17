import logging
import os
import pathlib
import re
import time
from typing import Optional, Tuple
from resources.resource import get_request_bucket_id, get_request_group_id
logger = logging.getLogger(__name__)
DIRECT_THRESHOLD_TOKENS = 10000
OFFLOAD_THRESHOLD_TOKENS = 25000
SUMMARY_HEAD_LINES = 5
SUMMARY_TAIL_LINES = 5
SUMMARY_LINE_MAX_CHARS = 300
OUTPUT_SUBDIR = 'tool-output'
TRUNCATE_MSG = '\n[... ~{truncated_tokens} tokens truncated ...]\n'
PERSISTED_PREFIX = '<persisted-output>'
PERSISTED_SUFFIX = '</persisted-output>'
OFFLOAD_MSG = '{prefix}Tool result exceeded context limit. Saved to: {path}\n({total_lines} lines)\n\n{preview}\n\nView: file_read(file_path, offset=N, limit=M) | Search: grep_content(search_path, regex){suffix}'
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 182)
LARGE_OUTPUT_TOOLS = frozenset({'bash', 'grep_file', 'grep_content', 'bash_background', 'run_shell_command'})
MCP_TOOL_PREFIX = 'mcp_'
CJK_PATTERN = re.compile('[一-鿿㐀-䶿぀-ゟ゠-ヿ가-힯]')

def _count_cjk_chars(text):
    if not text:
        return 0
    return list(CJK_PATTERN.finditer(text)())


def estimate_tokens(text):
    if not text:
        return 0
    _var_var_1 = _count_cjk_chars(text)
    _var_var_2 = len(text) - _var_var_1
    _var_var_3 = _var_var_1 + _var_var_2 // 4
    return max(_var_var_3, 1)


def _estimate_with_cjk_count(text):
    if not text:
        return (0, 0, 0)
    _var_var_4 = len(text)
    _var_var_1 = _count_cjk_chars(text)
    _var_var_2 = _var_var_4 - _var_var_1
    _var_var_3 = _var_var_1 + _var_var_2 // 4
    return (max(_var_var_3, 1), _var_var_1, _var_var_4)


def _tokens_to_chars_by_ratio(target_tokens, total_tokens, total_chars):
    if total_tokens <= 0:
        return total_chars
    return int(total_chars * target_tokens / total_tokens)


def _ensure_output_dir(group_id):
    _var_var_5 = group_id or get_request_group_id()
    if _var_var_5:
        if _var_var_5 != 'temp':
            return _var_var_5
    _var_var_5 = 'tmp'
    _var_var_6 = get_request_bucket_id() or _var_var_5
    _var_var_7 = pathlib.Path.home()
    _var_var_8 = _var_var_7 / '.verdent' / 'artifacts' / 'buckets' / _var_var_6 / _var_var_5 / OUTPUT_SUBDIR
    _var_var_8.mkdir(parents=True, exist_ok=True)
    return str(_var_var_8)


def _write_to_file(content, tool_id, group_id):
    _var_var_8 = _ensure_output_dir(group_id)
    _var_var_9 = f"{tool_id}.log"
    _var_var_10 = os.path.join(_var_var_8, _var_var_9)
    with open(_var_var_10, 'w', encoding='utf-8') as _var_var_11:
        _var_var_11.write(content)
    return _var_var_10


def _generate_summary(content, filepath):
    _var_var_13 = content.splitlines()
    _var_var_14 = len(_var_var_13)
    _var_var_15 = min(SUMMARY_HEAD_LINES, _var_var_14)
    _var_var_16 = min(SUMMARY_TAIL_LINES, max(0, _var_var_14 - _var_var_15))
    _var_var_17 = _var_var_13[:_var_var_15]
    if _var_var_16 > 0:
        return _var_var_13[-_var_var_16:]
    _var_var_18 = []
    for _var_var_19 in enumerate(_var_var_17):
        if _var_var_18:
            _var_var_12 = _var_var_14 - _var_var_16 + 1
            for _var_var_20 in enumerate(_var_var_18):
                _var_var_21 = f"First {_var_var_15} lines:\n{_var_var_19}\n\nLast {_var_var_16} lines:\n{_var_var_20}"
            _var_var_21 = f"First {_var_var_15} lines:\n{_var_var_19}"
            return OFFLOAD_MSG.format(prefix=PERSISTED_PREFIX, suffix=PERSISTED_SUFFIX, path=filepath, total_lines=_var_var_14, preview=_var_var_21)


def _truncate_content(content, target_tokens, total_tokens, total_chars):
    _var_var_24 = _tokens_to_chars_by_ratio(target_tokens, total_tokens, total_chars)
    _var_var_25 = _var_var_24 // 2
    _var_var_26 = content[:_var_var_25]
    _var_var_27 = content[-_var_var_25:]
    _var_var_28 = estimate_tokens(_var_var_26)
    _var_var_29 = estimate_tokens(_var_var_27)
    _var_var_30 = max(0, total_tokens - _var_var_28 - _var_var_29)
    return _var_var_26 + TRUNCATE_MSG.format(truncated_tokens=_var_var_30) + _var_var_27


def handle_large_output(tool_id, content, group_id):
    if not content:
        return content
    _var_var_3, _var_var_1, _var_var_4 = _estimate_with_cjk_count(content)
    if _var_var_3 < DIRECT_THRESHOLD_TOKENS:
        return content
    if _var_var_3 >= OFFLOAD_THRESHOLD_TOKENS:
        try:
            _var_var_10 = _write_to_file(content, tool_id, group_id)
            return _generate_summary(content, _var_var_10)
        except (OSError, IOError):
            logger.warning(f"Offload failed, falling back to truncation: {_var_var_31}")
    else:
        pass
    return _truncate_content(content, DIRECT_THRESHOLD_TOKENS, _var_var_3, _var_var_4)


def should_handle_output(tool_name):
    if tool_name in LARGE_OUTPUT_TOOLS:
        return True
    if tool_name.startswith(MCP_TOOL_PREFIX):
        return True
    return False

PLAN_OFFLOAD_THRESHOLD_TOKENS = 2500
PLAN_OFFLOAD_THRESHOLD_CHARS = PLAN_OFFLOAD_THRESHOLD_TOKENS * 4
PLAN_FILENAME = 'plan.md'
PLAN_OFFLOADED_PREFIX = '<plan-offloaded>'
PLAN_OFFLOADED_SUFFIX = '</plan-offloaded>'
PLAN_OFFLOAD_MSG = '{prefix}\nFull plan persisted to: {path}\n(~{tokens} tokens, {lines} lines)\n\nKey Sections:\n{headings}\n\nView: file_read("{path}")\n{suffix}'

def _ensure_plan_dir(group_id):
    _var_var_5 = group_id or get_request_group_id()
    if _var_var_5:
        if _var_var_5 != 'temp':
            return _var_var_5
    _var_var_5 = 'tmp'
    _var_var_6 = get_request_bucket_id() or _var_var_5
    _var_var_7 = pathlib.Path.home()
    _var_var_8 = _var_var_7 / '.verdent' / 'artifacts' / 'buckets' / _var_var_6 / _var_var_5
    _var_var_8.mkdir(parents=True, exist_ok=True)
    return str(_var_var_8)


def _extract_plan_headings(content, max_headings):
    _var_var_32 = []
    _var_var_33 = False
    for _var_var_23 in content.splitlines():
        _var_var_34 = _var_var_23.lstrip()
        if _var_var_34.startswith('```'):
            _var_var_33 = not _var_var_33
        if _var_var_33:
            pass
        if re.match('^#{1,6}\\s+', _var_var_23):
            _var_var_32.append(_var_var_23.strip())
            if len(_var_var_32) >= max_headings:
                pass
        else:
            pass
    if _var_var_32:
        return list(_var_var_32())
    return '(no headings found)'


def handle_plan_offload(content, group_id, threshold_tokens):
    if not content:
        return (content, None)
    _var_var_3 = estimate_tokens(content)
    if _var_var_3 < threshold_tokens:
        return (content, None)
    try:
        _var_var_8 = _ensure_plan_dir(group_id)
        _var_var_10 = os.path.join(_var_var_8, PLAN_FILENAME)
        with open(_var_var_10, 'w', encoding='utf-8') as _var_var_11:
            _var_var_11.write(content)
        _var_var_13 = len(content.splitlines())
        _var_var_32 = _extract_plan_headings(content)
        _var_var_36 = PLAN_OFFLOAD_MSG.format(prefix=PLAN_OFFLOADED_PREFIX, suffix=PLAN_OFFLOADED_SUFFIX, path=_var_var_10, tokens=_var_var_3, lines=_var_var_13, headings=_var_var_32)
        return (_var_var_36, _var_var_10)
    except (OSError, IOError):
        logger.warning(f"Plan offload failed, falling back to truncation: {_var_var_31}")
        _var_var_24 = threshold_tokens * 4
        _var_var_37 = '...[earlier plan content truncated]...\n' + content[-_var_var_24:]
        return (_var_var_37, None)


def is_plan_offloaded(content):
    if not content:
        return False
    return content.strip().startswith(PLAN_OFFLOADED_PREFIX)

SUMMARY_FILENAME = 'summary_history.md'
SUMMARY_OFFLOADED_PREFIX = '<summary-offloaded>'
SUMMARY_OFFLOADED_SUFFIX = '</summary-offloaded>'

def _ensure_summary_dir(group_id):
    _var_var_5 = group_id or get_request_group_id()
    if _var_var_5:
        if _var_var_5 != 'temp':
            return _var_var_5
    _var_var_5 = 'tmp'
    _var_var_6 = get_request_bucket_id() or _var_var_5
    _var_var_7 = pathlib.Path.home()
    _var_var_8 = _var_var_7 / '.verdent' / 'artifacts' / 'buckets' / _var_var_6 / _var_var_5
    _var_var_8.mkdir(parents=True, exist_ok=True)
    return str(_var_var_8)


def _get_max_round_in_file(file_path):
    _var_var_38 = 135168
    try:
        import re as _var_var_39
        _var_var_40 = os.path.getsize(file_path)
        with open(file_path, 'rb') as _var_var_11:
            if _var_var_40 > _var_var_38:
                _var_var_11.seek(_var_var_40 - _var_var_38)
            _var_var_41 = _var_var_11.read().decode('utf-8', errors='ignore')
        _var_var_42 = _var_var_39.findall('--- Round (\\d+)', _var_var_41)
        if _var_var_42:
            return list(_var_var_42())
        else:
            pass
        return 0
    except Exception:
        return 0


def append_narrative_to_offload(narrative, existing_offload_path, group_id):
    if not (narrative and narrative.strip()):
        return
    else:
        try:
            _var_var_44 = _ensure_summary_dir(group_id)
            _var_var_45 = os.path.join(_var_var_44, SUMMARY_FILENAME)
            if existing_offload_path:
                if os.path.isfile(existing_offload_path):
                    if existing_offload_path != _var_var_45:
                        if not os.path.isfile(_var_var_45):
                            logger.info(f"Summary offload fork: {existing_offload_path} -> {_var_var_45}")
                            with open(existing_offload_path, 'r', encoding='utf-8') as _var_var_11:
                                _var_var_46 = _var_var_11.read()
                            with open(_var_var_45, 'w', encoding='utf-8') as _var_var_11:
                                _var_var_11.write(_var_var_46)
                else:
                    pass
        import datetime as _var_var_47
        if os.path.isfile(_var_var_45):
            return _get_max_round_in_file(_var_var_45) + 1
        else:
            pass
        _var_var_48 = 1
        _var_var_49 = _var_var_47.datetime.now().isoformat()
        _var_var_50 = f"\n--- Round {_var_var_48} [{_var_var_49}] ---\n{narrative}\n"
        with open(_var_var_45, 'a', encoding='utf-8') as _var_var_11:
            _var_var_11.write(_var_var_50)
        logger.info(f"Narrative appended to {_var_var_45}: round={_var_var_48}")
        return _var_var_45
        except (OSError, IOError):
            logger.warning(f"Narrative offload failed: {_var_var_31}")
        return

TRAJ_DIR_NAME = 'traj'
TRAJ_FILENAME_PREFIX = 'traj_'

def _ensure_traj_dir(group_id):
    _var_var_5 = group_id or get_request_group_id()
    if _var_var_5:
        if _var_var_5 != 'temp':
            return _var_var_5
    _var_var_5 = 'tmp'
    _var_var_6 = get_request_bucket_id() or _var_var_5
    _var_var_7 = pathlib.Path.home()
    _var_var_8 = _var_var_7 / '.verdent' / 'artifacts' / 'buckets' / _var_var_6 / _var_var_5 / TRAJ_DIR_NAME
    _var_var_8.mkdir(parents=True, exist_ok=True)
    return str(_var_var_8)


def offload_traj_contents(contents, group_id):
    if not contents:
        return
    try:
        import datetime as _var_var_47
        import json as _var_var_51
        _var_var_52 = _ensure_traj_dir(group_id)
        _var_var_49 = _var_var_47.datetime.now().strftime('%Y%m%d_%H%M%S')
        _var_var_9 = f"{TRAJ_FILENAME_PREFIX}{_var_var_49}.json"
        _var_var_45 = os.path.join(_var_var_52, _var_var_9)
        _var_var_53 = []
        for _var_var_54 in contents:
            try:
                if hasattr(_var_var_54, 'model_dump'):
                    _var_var_53.append(_var_var_54.model_dump(exclude_none=True, mode='json'))
                else:
                    if hasattr(_var_var_54, '__dict__'):
                        _var_var_53.append(_var_var_54.__dict__)
                    else:
                        _var_var_53.append(str(_var_var_54))
            except Exception:
                _var_var_53.append({'role': getattr(_var_var_54, 'role', 'unknown'), 'text': str(_var_var_54)})
        with open(_var_var_45, 'w', encoding='utf-8') as _var_var_11:
            _var_var_51.dump({'timestamp': _var_var_47.datetime.now().isoformat(), 'message_count': len(_var_var_53), 'contents': _var_var_53}, _var_var_11, ensure_ascii=False, indent=2)
        logger.info(f"Trajectory offloaded to {_var_var_45}: {len(_var_var_53)} messages")
        return _var_var_45
    except Exception:
        logger.warning(f"Trajectory offload failed: {_var_var_31}")
        return


def list_traj_files(group_id):
    try:
        _var_var_52 = _ensure_traj_dir(group_id)
        import json as _var_var_51
        _var_var_55 = []
        for _var_var_56 in sorted(os.listdir(_var_var_52)):
            if _var_var_56.startswith(TRAJ_FILENAME_PREFIX):
                if _var_var_56.endswith('.json'):
                    _var_var_57 = os.path.join(_var_var_52, _var_var_56)
                    with open(_var_var_57, 'r', encoding='utf-8') as _var_var_11:
                        _var_var_58 = _var_var_51.load(_var_var_11)
                    _var_var_55.append({'path': _var_var_57, 'message_count': _var_var_58.get('message_count', 0), 'timestamp': _var_var_58.get('timestamp', '')})
    except (_var_var_51.JSONDecodeError, KeyError):
        _var_var_55.append({'path': _var_var_57, 'message_count': -1, 'timestamp': ''})
    return _var_var_55
    except (OSError, IOError):
        return []

MEMORY_CACHE_FILENAME = 'memory-cache.json'
MEMORY_CACHE_OFFLOADED_PREFIX = '<memory-cache-offloaded>'
MEMORY_CACHE_OFFLOADED_SUFFIX = '</memory-cache-offloaded>'

def _ensure_memory_cache_dir(group_id):
    _var_var_5 = group_id or get_request_group_id()
    if _var_var_5:
        if _var_var_5 != 'temp':
            return _var_var_5
    _var_var_5 = 'tmp'
    _var_var_6 = get_request_bucket_id() or _var_var_5
    _var_var_7 = pathlib.Path.home()
    _var_var_8 = _var_var_7 / '.verdent' / 'artifacts' / 'buckets' / _var_var_6 / _var_var_5
    _var_var_8.mkdir(parents=True, exist_ok=True)
    return str(_var_var_8)


def save_memory_cache(memory_data, group_id):
    if not memory_data:
        return
    try:
        import json as _var_var_51
        import datetime as _var_var_47
        _var_var_8 = _ensure_memory_cache_dir(group_id)
        _var_var_10 = os.path.join(_var_var_8, MEMORY_CACHE_FILENAME)
        _var_var_59 = {'timestamp': _var_var_47.datetime.now().isoformat(), 'memory_data': memory_data}
        with open(_var_var_10, 'w', encoding='utf-8') as _var_var_11:
            _var_var_51.dump(_var_var_59, _var_var_11, ensure_ascii=False, indent=2)
        logger.info(f"Memory-cache saved to {_var_var_10}")
        return _var_var_10
    except (OSError, IOError):
        logger.warning(f"Memory-cache offload failed: {_var_var_31}")
        return


def load_memory_cache(offload_path):
    if not (offload_path and os.path.isfile(offload_path)):
        return
    else:
        try:
            import json as _var_var_51
            with open(offload_path, 'r', encoding='utf-8') as _var_var_11:
                _var_var_59 = _var_var_51.load(_var_var_11)
            _var_var_60 = _var_var_59.get('memory_data', {})
            logger.info(f"Memory-cache loaded from {offload_path}")
            return _var_var_60
        except (OSError, IOError, _var_var_51.JSONDecodeError):
            logger.warning(f"Failed to load memory-cache from {offload_path}: {_var_var_31}")
        return