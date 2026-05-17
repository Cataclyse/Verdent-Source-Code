import json
import logging
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional
import requests
from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_configured_settings
from google.adk.tools.tool_context import ToolContext
from d_66v23w.f_tfn3ev4l import TOOL_HISTORY_SEMANTIC_SEARCH
from google.genai import types
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration
from d_66v23w.f_mm3i5vo5 import BaseSemanticSearchTool, SemanticSearchError
logger = logging.getLogger(__name__)
MAX_RETRIES = 3
RETRY_DELAY = 1
DEFAULT_TOP_K = 10

class HistorySemanticSearchTool:
    def __init__(self):
        super().__init__(name=TOOL_HISTORY_SEMANTIC_SEARCH, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_HISTORY_SEMANTIC_SEARCH, {}).get('description', ''), user_facing_name='History Semantic Search')
        _var_var_0 = get_configured_settings()
        self.endpoint = _var_var_0.memory_remote_endpoint
        self.auth_token = self._load_auth_token()

    def _load_auth_token(self):
        _var_var_1 = Path.home() / '.verdent' / 'config' / 'memory-api.env'
        if not _var_var_1.exists():
            logger.warning(f"Auth token config not found: {_var_var_1}")
            return ''
        with open(_var_var_1, 'r') as _var_var_2:
            for _var_var_3 in _var_var_2:
                _var_var_3 = _var_var_3.strip()
                if _var_var_3.startswith('VERDENT_AUTHORIZATION='):
                    _var_var_4 = _var_var_3.split('=', 1)[1].strip()
                    logger.debug(f"Loaded auth token from file: {_var_var_4[:20]}...")
                else:
                    pass
        _var_var_5 = os.getenv('VERDENT_AUTHORIZATION')
        if _var_var_5:
            logger.debug(f"Loaded auth token from env: {_var_var_5[:20]}...")
            return _var_var_5
        logger.warning(f"VERDENT_AUTHORIZATION not found in {_var_var_1} or env")
        return ''

    def _get_declaration(self):
        _var_var_6 = build_function_declaration(TOOL_HISTORY_SEMANTIC_SEARCH)
        if _var_var_6 is None:
            pass
        else:
            _var_var_7 = self._build_available_projects_hint()
            if _var_var_7:
                _var_var_8 = _var_var_6.parameters and _var_var_6.parameters.properties and _var_var_6.parameters.properties.get('target_project')
                if _var_var_8:
                    _var_var_8.description = _var_var_8.description or '' + _var_var_7
                _var_var_6.description = _var_var_6.description or '' + _var_var_7
        return _var_var_6

    def _build_available_projects_hint(self):
        from pathlib import Path
        _var_var_10 = Path.home() / '.verdent' / 'memory' / 'summaries'
        if not _var_var_10.is_dir():
            return ''
        try:
            for _var_var_11 in _var_var_10.iterdir():
                pass
        except OSError:
            pass
        if not _var_var_11:
            return ''
        for _var_var_12 in _var_var_11:
            return f"\n\n**Available projects**: {_var_var_12}. Use one of these as `target_project` value, or 'current' (default), or 'all'."

    def _get_project_hash(self):
        _var_var_15 = self._get_system_info()
        _var_var_16 = _var_var_15.get('cwd') or ''
        if not _var_var_16:
            from resources.resource import get_request_cwd
            _var_var_16 = get_request_cwd() or ''
        if _var_var_16:
            _var_var_18 = self._resolve_git_root(_var_var_16)
            if _var_var_18:
                return _var_var_18
        return _var_var_15.get('project_hash')

    def _resolve_git_root(cwd):
        import subprocess as _var_var_19
        try:
            _var_var_20 = _var_var_19.check_output(['git', '-C', cwd, 'rev-parse', '--git-common-dir'], stderr=_var_var_19.DEVNULL, text=True, timeout=5).strip()
            if _var_var_20:
                _var_var_21 = str(Path(_var_var_20).resolve().parent)
                return _var_var_21
        except Exception:
            pass

    def _resolve_project_name(self, name):
        return name

    def _get_project_info_for_payload(self):
        _var_var_22 = self._get_project_hash()
        if not _var_var_22:
            return ({}, 'History search disabled: system_info.project_hash is missing')
        return ({'project_id': _var_var_22, 'from': 'deck', 'rerank': True}, None)

    def _search_history(self, query, project_id, top_k, created_after, created_before):
        _var_var_23 = f"{self.endpoint.rstrip('/')}/api/memory/search"
        _var_var_24 = {'query': query, 'top_k': top_k}
        if project_id:
            _var_var_24['project_id'] = project_id
        if created_after:
            _var_var_24['created_after'] = created_after.isoformat()
        if created_before:
            _var_var_24['created_before'] = created_before.isoformat()
        _var_var_25 = {'Content-Type': 'application/json'}
        if self.auth_token:
            _var_var_25['Authorization'] = f"Bearer {self.auth_token}"
        logger.debug(f"Calling memory API: {_var_var_23} with payload: {_var_var_24}")
        _var_var_26 = requests.post(_var_var_23, json=_var_var_24, headers=_var_var_25, timeout=self.timeout)
        if _var_var_26.status_code != 200:
            raise SemanticSearchError(f"API returned status {_var_var_26.status_code}: {_var_var_26.text[:200]}", fallback='Check memory service logs for details')
        try:
            _var_var_27 = _var_var_26.json()
        except json.JSONDecodeError:
            raise SemanticSearchError(f"Failed to parse response: {_var_var_28}", fallback='Service returned invalid JSON')
        _var_var_29 = _var_var_27.get('err_code', -1)
        if _var_var_29 != 0:
            _var_var_30 = _var_var_27.get('err_msg', 'Unknown error')
            raise SemanticSearchError(f"API error (code {_var_var_29}): {_var_var_30}", fallback='Check API error message')
        _var_var_31 = _var_var_27.get('data', {})
        _var_var_32 = _var_var_31.get('context', '')
        _var_var_33 = _var_var_31.get('files', [])
        _var_var_34 = _var_var_31.get('results', [])
        if not _var_var_33 and _var_var_34:
            _var_var_33 = _var_var_34
        return {'context': _var_var_32, 'files': _var_var_33}

    def _clean_chunk_id_path(self, chunk_id, project_id):
        import glob as _var_var_35
        if not chunk_id:
            return chunk_id
        if project_id:
            return os.path.basename(project_id.rstrip('/'))
        _var_var_36 = None
        _var_var_37 = str(Path.home())
        _var_var_38 = f"{_var_var_37}/.verdent/memory/summaries/"
        if chunk_id.startswith(_var_var_38):
            _var_var_39 = chunk_id[len(_var_var_38):]
            _var_var_40 = _var_var_39.split('/', 2)
            if len(_var_var_40) < 3:
                return chunk_id
            _var_var_41 = _var_var_40[0]
            _var_var_42 = _var_var_40[1]
            _var_var_43 = _var_var_40[2]
            _var_var_44 = f"{_var_var_38}{_var_var_41}"
        else:
            if project_id:
                if chunk_id.startswith(project_id.rstrip('/')):
                    _var_var_45 = project_id.rstrip('/')
                    _var_var_39 = chunk_id[len(_var_var_45):].lstrip('/')
                    _var_var_40 = _var_var_39.split('/', 1)
                    if len(_var_var_40) < 2:
                        return chunk_id
                    _var_var_42 = _var_var_40[0]
                    _var_var_43 = _var_var_40[1]
                    _var_var_44 = f"{_var_var_38}{_var_var_36}"
            else:
                return chunk_id
        try:
            if ':' not in _var_var_43:
                return chunk_id
            _var_var_46 = _var_var_43.split(':', 1)[1]
            _var_var_47 = _var_var_46.split('#', 1)[0]
            try:
                if '-' in _var_var_47:
                    _var_var_48, _var_var_49 = _var_var_47.split('-', 1)
                    _var_var_48 = int(_var_var_48)
                    _var_var_49 = int(_var_var_49)
                else:
                    _var_var_48 = int(_var_var_47)
                    _var_var_49 = int(_var_var_47)
            except ValueError:
                return chunk_id
        if '-' in _var_var_42:
            return _var_var_42.split('-')[0]
        else:
            pass
        _var_var_50 = _var_var_42
        if _var_var_48 == _var_var_49:
            _var_var_51 = f"{_var_var_44}/group_{_var_var_50}_*_summary_{_var_var_48}.md"
        else:
            _var_var_51 = f"{_var_var_44}/group_{_var_var_50}_*_summary_{_var_var_48}.md"
        _var_var_52 = _var_var_35.glob(_var_var_51)
        if _var_var_52:
            _var_var_53 = _var_var_52[0]
            _var_var_54 = ':' + _var_var_43.split(':', 1)[1]
            _var_var_55 = _var_var_53 + _var_var_54
            logger.debug(f"Mapped chunk_id: {chunk_id} -> {_var_var_55}")
            return _var_var_55
        logger.debug(f"No match for pattern {_var_var_51}, keeping original: {chunk_id}")
        return chunk_id
        except Exception:
            logger.warning(f"Failed to parse chunk_id {chunk_id}: {_var_var_28}")
            return chunk_id

    def _build_chunks_from_files(self, files, project_id):
        import re as _var_var_56
        _var_var_57 = []
        for _var_var_2 in files:
            _var_var_58 = _var_var_2.get('chunk_id', '')
            if not _var_var_58:
                _var_var_59 = _var_var_2.get('metadata', {})
                _var_var_58 = _var_var_59.get('memory_id', '')
        if _var_var_58 and project_id:
            _var_var_58 = self._clean_chunk_id_path(_var_var_58, project_id)
        if _var_var_58:
            return _var_var_58
        _var_var_60 = _var_var_2.get('file_path', '')
        _var_var_61 = _var_var_2.get('start_line', 1)
        _var_var_62 = _var_var_2.get('end_line', 1)
        _var_var_63 = _var_var_2.get('score', 0)
        _var_var_64 = _var_var_2.get('content_type')
        _var_var_65 = _var_var_2.get('language')
        _var_var_66 = _var_var_2.get('content', '')
        if _var_var_66:
            _var_var_67 = _var_var_56.sub('\\s+', ' ', _var_var_66).strip()
            _var_var_68 = _var_var_67[:60]
            if len(_var_var_67) > 60:
                _var_var_68 += '...'
        else:
            _var_var_68 = ''
        _var_var_57.append({'file_path': _var_var_60, 'start_line': _var_var_61, 'end_line': _var_var_62, 'content_type': _var_var_64, 'language': _var_var_65, 'timestamp': _var_var_2.get('timestamp'), 'session_id': _var_var_2.get('session_id'), 'score': _var_var_63, 'preview': _var_var_68, 'content': _var_var_66})
        return _var_var_57

    def _format_with_files(self, query, files, project_id):
        _var_var_57 = self._build_chunks_from_files(files, project_id)
        if not _var_var_57:
            return f"<retrieved_context>\nNo results found for query: {query}\n</retrieved_context>"
        return self._build_history_output(_var_var_57, query)

    def _build_history_output_direct(self, results, query):
        _var_var_69 = datetime.now().strftime('%Y-%m-%dT%H:%M:%S')
        _var_var_14 = self._HISTORY_PREVIEW_LINES
        _var_var_70 = ['<retrieved_context>', f"Retrieved {len(results)} history chunks for query: {query}", f"Current time: {_var_var_69}", '']
        for _var_var_71, _var_var_72 in enumerate(results, 1):
            _var_var_73 = _var_var_72.metadata or {}
            _var_var_74 = _var_var_73.get('created_at', '')
            _var_var_42 = _var_var_72.session_id or ''
            _var_var_66 = _var_var_72.content or ''
            _var_var_62 = _var_var_73.get('end_line') or _var_var_66.count('\n') + 1
            _var_var_61 = _var_var_73.get('start_line', 1)
            _var_var_58 = _var_var_72.chunk_id or ''
            _var_var_75 = _var_var_73.get('matched_chunk_type', '')
            _var_var_76 = _var_var_73.get('matched_text', '')
            _var_var_77 = _var_var_72.source_project_name or ''
            _var_var_70.append(f"[{_var_var_71}] File Path: {_var_var_58}:{_var_var_61}-{_var_var_62}")
            _var_var_70.append(f"    Score: {_var_var_72.score:.4f}")
            if _var_var_77:
                _var_var_70.append(f"    Project: {_var_var_77}")
            if _var_var_75:
                _var_var_70.append(f"    Matched via: {_var_var_75}")
                if _var_var_76:
                    _var_var_70.append(f"    Matched text: {_var_var_76}")
            if _var_var_74:
                _var_var_70.append(f"    Timestamp: {_var_var_74}")
            if _var_var_42:
                _var_var_70.append(f"    Session_id: {_var_var_42}")
            if _var_var_66:
                _var_var_78 = _var_var_66.split('\n')
                if len(_var_var_78) > _var_var_14 * 2:
                    _var_var_79 = _var_var_78[:_var_var_14]
                    _var_var_80 = _var_var_78[-_var_var_14:]
                    _var_var_81 = len(_var_var_78) - _var_var_14 * 2
                    _var_var_82 = _var_var_79 + [f"        ... ({_var_var_81} lines omitted) ..."] + _var_var_80
                else:
                    _var_var_82 = _var_var_78
                for _var_var_83 in _var_var_82:
                    _var_var_70.append(f"    Content:\n{_var_var_83}")
                _var_var_70.append('')
            _var_var_70.append('</retrieved_context>')
            return '\n'.join(_var_var_70)

    def _make_request(self, payload):
        return self._search_history(query=payload.get('query', ''), top_k=payload.get('top_k', 10), created_after=payload.get('created_after'), created_before=payload.get('created_before'))

    def _parse_iso_datetime(value):
        if not value:
            return
        try:
            return datetime.fromisoformat(value)
        except (ValueError, TypeError):
            return

    async def run_async(self):
        _var_var_84 = args.get('query', '')
        if not _var_var_84:
            return self._format_error("Parameter 'query' is required")
        _var_var_85 = args.get('target_project', 'current')
        _var_var_86 = self._parse_iso_datetime(args.get('created_after'))
        _var_var_87 = self._parse_iso_datetime(args.get('created_before'))
        _var_var_88 = DEFAULT_TOP_K
        _var_var_89 = None
        if _var_var_85 == 'all':
            pass
        else:
            if _var_var_85:
                if _var_var_85 != 'current':
                    _var_var_89 = self._resolve_project_name(_var_var_85)
                    logger.info("HistorySemanticSearch: resolved target_project='%s' -> project_id='%s'", _var_var_85, _var_var_89)
            else:
                _var_var_90, _var_var_91 = self._get_project_info_for_payload()
                if _var_var_91:
                    return self._format_error(_var_var_91, fallback='Ensure project_hash is set in system_info')
                _var_var_89 = _var_var_90.get('project_id', '')
        _var_var_24 = {'query': _var_var_84, 'top_k': _var_var_88, 'created_after': _var_var_86, 'created_before': _var_var_87}
        _var_var_92 = time.time()
        _var_var_93 = self._execute_with_retry(_var_var_24)
        _var_var_94 = time.time() - _var_var_92
        if _var_var_93.get('success'):
            logger.info("HistorySemanticSearch: query='%s...', endpoint=%s, duration=%.2fs", _var_var_84[:50], self.endpoint, _var_var_94)
            _var_var_32 = _var_var_93.get('context', '')
            _var_var_33 = _var_var_93.get('files', [])
            if _var_var_33:
                logger.debug(f"HistorySemanticSearch: using files field with {len(_var_var_33)} entries")
                return self._format_with_files(_var_var_84, _var_var_33, _var_var_89)
            if _var_var_32:
                logger.debug('HistorySemanticSearch: using context field (no files)')
                return _var_var_32
            return f"<retrieved_context>\nNo results found for query: {_var_var_84}\n</retrieved_context>"
        logger.warning("HistorySemanticSearch failed: query='%s...', error=%s, duration=%.2fs", _var_var_84[:50], _var_var_93.get('error_response'), _var_var_94)
        return _var_var_93.get('error_response', self._format_error('Unknown error'))
    _resolve_git_root = ('cwd', str, 'return', Optional[str])()
    _parse_iso_datetime = ('value', Optional[str], 'return', Optional[datetime])()