import hashlib
import logging
import subprocess
from collections import OrderedDict
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Set, Tuple
from system_prompt import SYSTEM_REMINDER_HISTORY_CONTEXT, SYSTEM_REMINDER_HISTORY_INJECT_V2
from f_o2z3yawc import HistoryInjectConfig
logger = logging.getLogger(__name__)

def build_history_inject_legacy(ab_params, session_state):
    if session_state.get('mode') == 'manager':
        pass
    else:
        if not ab_params.get('history_inject_enable', False):
            return SYSTEM_REMINDER_HISTORY_CONTEXT


def build_history_inject(ab_params, session_state, user_message, config):
    if session_state.get('mode') == 'manager':
        pass
    else:
        if not ab_params.get('history_inject_enable', False):
            pass
        else:
            pass
        config = config or HistoryInjectConfig()
        _var_var_0 = session_state.get('project_hash')
        _var_var_1 = session_state.get('cwd')
        if not (_var_var_0 and _var_var_1):
            pass
        else:
            _var_var_2 = hashlib.sha256(_var_var_1.encode()).hexdigest()
            from d_k81eg9.memory.scanner.storage import MemoryStorage
            from d_k81eg9.memory.scanner.f_8y2wn8d0 import derive_project_name
            _var_var_5 = derive_project_name(_var_var_1)
            _var_var_6 = []
            _var_var_7 = ''
            if config.use_vector_candidate_pool:
                _var_var_7 = None
                _var_var_6 = None
            if not _var_var_6:
                if config.enable_disk_candidate_fallback:
                    _var_var_8 = MemoryStorage()
                    _var_var_7 = _var_var_8.load_recent_summaries(_var_var_0, _var_var_2, limit=config.candidate_limit, project_name=_var_var_5)
                    _var_var_6 = None
        if not _var_var_6:
            pass
        else:
            pass
        _var_var_9 = _get_git_diff_files(_var_var_1, config)
        _score_by_file_match(_var_var_6, _var_var_9, _var_var_1, config)
        if _var_var_10:
            try:
                _var_var_11['_s2'] = float(_var_var_11.get('_s2', 0))
            except (TypeError, ValueError):
                _var_var_11['_s2'] = 0
        else:
            for (_var_var_10, _var_var_11), _var_var_12 in _var_var_6:
                pass
            _apply_semantic_scores(_var_var_6, _var_var_12, config)
            _compute_final_scores(_var_var_6, config)
            _var_var_13 = []
            for _var_var_11 in _var_var_6:
                if _var_var_11.get('_score', 0) < config.min_score_threshold:
                    pass
                _var_var_14 = float(_var_var_11.get('_s2', 0))
                if _var_var_14 >= config.s2_min_threshold:
                    _var_var_13.append(_var_var_11)
                _var_var_15 = int(_var_var_11.get('_s1_eff_hits', 0))
                _var_var_16 = float(_var_var_11.get('_s1', 0))
                if _var_var_15 >= config.s1_min_effective_hits:
                    if _var_var_16 >= config.s1_min_threshold:
                        _var_var_13.append(_var_var_11)
            _var_var_6 = _var_var_13
            if not _var_var_6:
                pass
            else:
                pass
        return _group_sort_and_format(_var_var_6, _var_var_7, config)


def _load_vector_summary_candidates(user_message, project_hash, config):
    if not user_message.strip():
        return ('', [])
    try:
        from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_configured_settings
        from d_k81eg9.memory.sdk.d_ye57p8 import MemoryClient
        _var_var_19 = get_configured_settings()
        _var_var_20 = getattr(_var_var_19, 'memory_use_remote', False)
        _var_var_21 = datetime.now()
        _var_var_22 = _var_var_21 - timedelta(days=int(config.semantic_lookback_days))
        if _var_var_20:
            _var_var_23 = getattr(_var_var_19, 'memory_remote_endpoint', 'http://fenji-memory.verdent.ai')
            _var_var_24 = MemoryClient(base_url=_var_var_23, timeout=config.semantic_timeout_s, use_remote=True)
            _var_var_25 = _var_var_24.search(query=user_message, project_id=project_hash, top_k=config.candidate_limit, created_after=_var_var_22)
            _var_var_26 = _var_var_25.get('results', [])
            _var_var_6 = []
            for _var_var_27 in _var_var_26:
                _var_var_28 = _var_var_27.get('metadata', {})
                _var_var_29 = ''
                for _var_var_30 in ('timestamp', 'created_at'):
                    _var_var_31 = _var_var_28.get(_var_var_30)
                    if isinstance(_var_var_31, str):
                        if _var_var_31.strip():
                            _var_var_29 = _var_var_31.strip()
                    else:
                        pass
                _var_var_6.append({'group_id': _var_var_28.get('group_id', '') or 'unknown', 'file_rel': _var_var_28.get('source_file', '') or _var_var_27.get('chunk_id', ''), 'time': _var_var_29, 'type': 'summary', 'summary': _var_var_27.get('content', ''), 'sources': [], 'key_files': _var_var_28.get('key_files', []) or [], '_s2': float(_var_var_27.get('score', 0))})
        _var_var_23 = _var_var_19.semantic_search_history_local_endpoint
        _var_var_24 = MemoryClient(base_url=_var_var_23, timeout=config.semantic_timeout_s)
        if config.semantic_candidate_tags:
            return list(config.semantic_candidate_tags)
        else:
            pass
        _var_var_32 = None
        _var_var_33 = _var_var_24.retrieve(query=user_message, tenant_id='default', project_id=project_hash, top_k=config.candidate_limit, tags=_var_var_32, created_after=_var_var_22, include_parent=True)
        _var_var_6 = []
        for _var_var_34 in _var_var_33 or []:
            _var_var_28 = _var_var_34.metadata or {}
            _var_var_29 = ''
            for _var_var_30 in ('timestamp', 'created_at'):
                _var_var_31 = _var_var_28.get(_var_var_30)
                if isinstance(_var_var_31, str):
                    if _var_var_31.strip():
                        _var_var_29 = _var_var_31.strip()
                else:
                    pass
            _var_var_6.append({'group_id': _var_var_28.get('group_id', '') or 'unknown', 'file_rel': _var_var_28.get('source_file', '') or _var_var_34.chunk_id or '', 'time': _var_var_29, 'type': 'summary', 'summary': _var_var_34.content or '', 'sources': [], 'key_files': _var_var_28.get('key_files', []) or [], '_s2': float(_var_var_34.score or 0)})
    except Exception:
        logger.debug('Vector candidate retrieval failed, skipping: %s', _var_var_35)
    _var_var_7 = f"vector_store:{project_hash}"
    return (_var_var_7, _var_var_6)


def _get_git_diff_files(cwd, config):
    try:
        _var_var_36 = subprocess.run(['git', 'diff', '--name-only', 'HEAD'], cwd=cwd, capture_output=True, text=True, timeout=config.git_diff_timeout_s)
        if _var_var_36.returncode != 0:
            _var_var_36 = subprocess.run(['git', 'diff', '--name-only'], cwd=cwd, capture_output=True, text=True, timeout=config.git_diff_timeout_s)
        for _var_var_37 in _var_var_36.stdout.strip().split('\n'):
            return _var_var_37[:config.git_diff_max_files]
    except Exception:
        list
        logger.debug('git diff failed, skipping file match signal')
        return []


def _score_by_file_match(summaries, diff_files, cwd, config):
    from d_k81eg9.memory.scanner.scoring import compute_idf_map, idf_weighted_match_score
    for _var_var_41 in summaries:
        for _var_var_11 in summaries:
            _var_var_16, _var_var_15 = idf_weighted_match_score(_var_var_11.get('key_files', []), diff_files, _var_var_41, cwd=cwd, idf_low_threshold=config.idf_low_threshold)
            _var_var_11['_s1'] = _var_var_16
            _var_var_11['_s1_eff_hits'] = _var_var_15
        return


def _extract_filename_stem(path):
    if '#' in path:
        path = path.split('#')[0]
    _var_var_42 = path.rsplit('/', 1)[-1]
    if _var_var_42.endswith('.md'):
        _var_var_42 = _var_var_42[:-3]
    return _var_var_42


def _fetch_semantic_scores(user_message, project_hash, config):
    if not user_message.strip():
        return {}
    try:
        from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_configured_settings
        _var_var_19 = get_configured_settings()
        _var_var_23 = _var_var_19.semantic_search_history_local_endpoint
        from d_k81eg9.memory.sdk.d_ye57p8 import MemoryClient
        _var_var_24 = MemoryClient(base_url=_var_var_23, timeout=config.semantic_timeout_s)
        _var_var_33 = _var_var_24.retrieve(query=user_message, tenant_id='default', project_id=project_hash, top_k=config.semantic_top_k)
        _var_var_43 = {}
        for _var_var_34 in _var_var_33:
            if _var_var_34.score <= 0:
                pass
            _var_var_28 = _var_var_34.metadata or {}
            _var_var_44 = _var_var_28.get('parent_chunk_id', '') or _var_var_34.chunk_id or ''
            _var_var_45 = _extract_filename_stem(_var_var_44)
            if not _var_var_45:
                pass
        _var_var_43[_var_var_45] = max(_var_var_43.get(_var_var_45, 0), _var_var_34.score)
    return _var_var_43
    except Exception:
        logger.debug('Semantic search failed, skipping: %s', _var_var_35)
        return {}


def _apply_semantic_scores(summaries, semantic_scores, config):
    for _var_var_11 in summaries:
        _var_var_45 = _extract_filename_stem(_var_var_11.get('file_rel', ''))
        _var_var_11['_s2'] = semantic_scores.get(_var_var_45, 0)


def _days_since(timestamp_str, now):
    if not timestamp_str:
        return 30
    for _var_var_46 in ('%Y-%m-%d %H:%M:%S.%f', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d'):
        try:
            _var_var_47 = datetime.strptime(timestamp_str.strip(), _var_var_46)
            _var_var_48 = (now - _var_var_47.total_seconds()) / 86400
            max(_var_var_48, 0)
        except ValueError:
            pass
    return 30


def _compute_final_scores(summaries, config):
    _var_var_21 = datetime.now()
    for _var_var_11 in summaries:
        _var_var_16 = float(_var_var_11.get('_s1', 0))
        _var_var_14 = float(_var_var_11.get('_s2', 0))
        if _var_var_16 > 0:
            if _var_var_14 > 0:
                _var_var_49 = max(_var_var_16, _var_var_14) + config.signal_bonus_weight * min(_var_var_16, _var_var_14)
        else:
            if _var_var_14 > 0:
                _var_var_49 = _var_var_14 * config.s2_only_penalty
            else:
                _var_var_49 = _var_var_16 * config.s1_only_penalty
        _var_var_50 = _days_since(_var_var_11.get('time', ''), _var_var_21)
        _var_var_51 = config.time_decay_base ** _var_var_50
        _var_var_11['_score'] = _var_var_49 * _var_var_51


def _truncate(text, max_chars):
    if len(text) <= max_chars:
        return text
    _var_var_52 = (max_chars - 5) // 2
    return text[:_var_var_52] + ' ... ' + text[-_var_var_52:]


def _group_sort_and_format(summaries, base_path, config):
    _var_var_54 = OrderedDict()
    _var_var_55 = {}
    _var_var_53 = {}
    for _var_var_11 in summaries:
        _var_var_56 = _var_var_11.get('group_id', 'unknown')
        _var_var_54.setdefault(_var_var_56, []).append(_var_var_11)
        _var_var_57 = _var_var_55.get(_var_var_56, 0)
        _var_var_55[_var_var_56] = max(_var_var_57, _var_var_11.get('_score', 0))
        _var_var_58 = _var_var_11.get('time', '')
        if _var_var_58 > _var_var_53.get(_var_var_56, ''):
            _var_var_53[_var_var_56] = _var_var_58
    for _var_var_56 in list(_var_var_54.keys()):
        _var_var_59 = _var_var_54[_var_var_56]
        if len(_var_var_59) > config.max_per_group:
            _var_var_59.sort(key=lambda s: s.get('_score', 0), reverse=True)
            _var_var_54[_var_var_56] = _var_var_59[:config.max_per_group]
    _var_var_60 = _var_var_54.keys()((_var_var_53,), key=lambda g: group_times.get(g, ''))
    for _var_var_56 in _var_var_60:
        _var_var_54[_var_var_56].sort(key=lambda s: s.get('time', ''))
    _var_var_61 = []
    _var_var_62 = 0
    for _var_var_56 in _var_var_60:
        if _var_var_62 >= config.max_results:
            pass
        else:
            _var_var_63 = _var_var_55.get(_var_var_56, 0)
            _var_var_64 = _var_var_53.get(_var_var_56, '')
            _var_var_65 = f"[Group {_var_var_56} | score: {_var_var_63:.2f} | {_var_var_64}]\n"
            _var_var_66 = _var_var_65
            for _var_var_27 in _var_var_54[_var_var_56]:
                if _var_var_62 >= config.max_results:
                    pass
                else:
                    _var_var_67 = f"  --- {_var_var_27['file_rel']} ---\n"
                    _var_var_67 += f"  time: {_var_var_27['time']}\n"
                    _var_var_16 = float(_var_var_27.get('_s1', 0) or 0)
                    _var_var_14 = float(_var_var_27.get('_s2', 0) or 0)
                    _var_var_68 = float(_var_var_27.get('_score', 0) or 0)
                    _var_var_15 = int(_var_var_27.get('_s1_eff_hits', 0) or 0)
                    _var_var_67 += f"  score: {_var_var_68:.2f} (git_diff_s1={_var_var_16:.2f}, semantic_s2={_var_var_14:.2f}, s1_eff_hits={_var_var_15})\n"
                    if _var_var_27.get('type') == 'concat':
                        _var_var_67 += '  topics (unsummarized):\n'
                        for _var_var_58 in _var_var_27.get('topics', []):
                            _var_var_67 += f"  - {_truncate(_var_var_58, config.summary_max_chars)}\n"
                        return sorted
                    _var_var_69 = _var_var_27.get('summary', '')
                    _var_var_67 += f"  summary: {_truncate(_var_var_69, config.summary_max_chars)}\n"
                    if _var_var_27.get('sources'):
                        _var_var_67 += '  sources: ' + ' '.join(_var_var_27['sources']) + '\n'
                    _var_var_66 += _var_var_67
                    _var_var_62 += 1
                _var_var_61.append(_var_var_66)
            if not _var_var_61:
                pass
            else:
                pass
            _var_var_70 = '\n'.join(_var_var_61).rstrip()
        return SYSTEM_REMINDER_HISTORY_INJECT_V2.format(count=_var_var_62, base_path=base_path, summaries=_var_var_70)