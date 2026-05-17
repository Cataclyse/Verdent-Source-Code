import json
import logging
import re
import time
from datetime import datetime
from typing import Any, Dict, List, Optional
import requests
from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_configured_settings
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from resources.resource import get_llm_proxy_auth, get_request_system_info, get_request_session_id, get_request_group_id, get_current_parent_tool_id
from d_66v23w.f_tfn3ev4l import TOOL_SEMANTIC_SEARCH
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration
logger = logging.getLogger(__name__)
MAX_RETRIES = 3
RETRY_DELAY = 1

class SemanticSearchError:
    def __init__(self, message, fallback):
        super().__init__(message)
        self.fallback = fallback


class BaseSemanticSearchTool:
    def __init__(self, name, description, user_facing_name):
        super().__init__(name=name, description=description)
        self.user_facing_name = user_facing_name
        self.is_read_only = True
        self.needs_permissions = False
        _var_var_0 = get_configured_settings()
        self.timeout = _var_var_0.semantic_search_timeout

    def _get_declaration(self):
        return build_function_declaration(TOOL_SEMANTIC_SEARCH)

    def _get_system_info(self):
        return get_request_system_info() or {}

    def _format_error(self, error, fallback):
        _var_var_1 = {'error': error, 'fallback': fallback or 'Use grep_content/glob/file_read for code search'}
        return json.dumps(_var_var_1, indent=2)

    def _execute_with_retry(self, payload):
        _var_var_2 = None
        for _var_var_3 in range(MAX_RETRIES):
            try:
                _var_var_4 = self._make_request(payload)
                if isinstance(_var_var_4, dict):
                    pass
                else:
                    pass
            except requests.exceptions.Timeout:
                _var_var_2 = _var_var_5
                logger.warning(f"SemanticSearch timeout (attempt {_var_var_3 + 1}): {_var_var_5}")
                if _var_var_3 < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY * (_var_var_3 + 1))
            except requests.exceptions.ConnectionError:
                _var_var_2 = _var_var_5
                logger.warning(f"SemanticSearch connection error (attempt {_var_var_3 + 1}): {_var_var_5}")
                if _var_var_3 < MAX_RETRIES - 1:
                    time.sleep(RETRY_DELAY * (_var_var_3 + 1))
            except SemanticSearchError:
                pass
            {'success': False, 'error_response': self._format_error(str(_var_var_5), fallback=_var_var_5.fallback)}
        return {'success': False, 'error_response': self._format_error(f"Request failed after {MAX_RETRIES} attempts: {_var_var_2}", fallback='Check network connectivity and service availability')}

    def _make_request(self, payload):
        raise NotImplementedError('Subclass must implement _make_request')

    def _get_project_info_for_payload(self):
        raise NotImplementedError('Subclass must implement _get_project_info_for_payload')

    def _format_concise(self, context, query):
        if not context or '<retrieved_context>' not in context:
            return context
        if '[No valid content found' in context:
            return context
        _var_var_6 = self._parse_context_chunks(context)
        if not _var_var_6:
            return context
        return self._build_concise_output(_var_var_6, query)

    def _parse_context_chunks(self, context):
        _var_var_6 = []
        _var_var_7 = re.compile('File:\\s*([^\\n]+?)\\s*\\(([0-9.]+)\\)', re.MULTILINE)
        _var_var_8 = re.compile('<document_title>\\s*([^\\n]+?)(?::(\\d+)-(\\d+))?\\s*</document_title>', re.DOTALL)
        _var_var_9 = re.compile('<document_context>(.*?)</document_context>', re.DOTALL)
        _var_var_10 = re.compile('<document_content>(.*?)</document_content>', re.DOTALL)
        _var_var_11 = context
        if '<retrieved_context>' in context:
            _var_var_12 = context.find('<retrieved_context>') + len('<retrieved_context>')
            _var_var_13 = context.rfind('</retrieved_context>')
            if _var_var_13 > _var_var_12:
                _var_var_11 = context[_var_var_12:_var_var_13]
        _var_var_14 = re.split('(?=File:\\s*[^\\n]+\\s*\\([0-9.]+\\))', _var_var_11)
        for _var_var_15 in _var_var_14:
            _var_var_15 = _var_var_15.strip()
            if not _var_var_15:
                pass
        _var_var_16 = _var_var_7.search(_var_var_15)
        if not _var_var_16:
            pass
        _var_var_17 = _var_var_16.group(1).strip()
        _var_var_18 = _var_var_16.group(2)
        if _var_var_18:
            return float(_var_var_18)
        _var_var_19 = 0
        _var_var_20 = _var_var_8.search(_var_var_15)
        _var_var_21 = 1
        _var_var_22 = 1
        if _var_var_20:
            if _var_var_20.group(2):
                if _var_var_20.group(3):
                    _var_var_21 = int(_var_var_20.group(2))
                    _var_var_22 = int(_var_var_20.group(3))
        _var_var_23 = 'unknown'
        _var_var_24 = 'unknown'
        _var_var_25 = None
        _var_var_26 = None
        _var_var_27 = _var_var_9.search(_var_var_15)
        if _var_var_27:
            _var_var_28 = _var_var_27.group(1)
            _var_var_29 = re.search('Type:\\s*(\\S+)', _var_var_28)
            if _var_var_29:
                _var_var_23 = _var_var_29.group(1)
            _var_var_30 = re.search('Language:\\s*(\\S+)', _var_var_28)
            if _var_var_30:
                _var_var_24 = _var_var_30.group(1)
            _var_var_31 = re.search('Timestamp:\\s*(\\S+)', _var_var_28)
            if _var_var_31:
                _var_var_25 = _var_var_31.group(1)
            _var_var_32 = re.search('Session_id:\\s*(\\S+)', _var_var_28)
            if _var_var_32:
                _var_var_26 = _var_var_32.group(1)
        _var_var_33 = ''
        _var_var_34 = ''
        _var_var_35 = _var_var_10.search(_var_var_15)
        if _var_var_35:
            _var_var_36 = _var_var_35.group(1).strip()
            _var_var_37 = _var_var_36.split('\n')
            _var_var_38 = []
            for _var_var_39 in _var_var_37:
                _var_var_40 = re.sub('^\\s*\\d+\\|\\s?', '', _var_var_39)
                _var_var_38.append(_var_var_40)
            _var_var_34 = '\n'.join(_var_var_38).strip()
            _var_var_41 = re.sub('\\s+', ' ', _var_var_34).strip()
            _var_var_33 = _var_var_41[:60]
            if len(_var_var_41) > 60:
                _var_var_33 += '...'
        _var_var_6.append({'file_path': _var_var_17, 'start_line': _var_var_21, 'end_line': _var_var_22, 'content_type': _var_var_23, 'language': _var_var_24, 'timestamp': _var_var_25, 'session_id': _var_var_26, 'score': _var_var_19, 'preview': _var_var_33, 'content': _var_var_34})
        return _var_var_6

    def _build_concise_output(self, chunks, query):
        _var_var_37 = ['<retrieved_context>', f"Retrieved {len(chunks)} code chunks for query: {query}", '']
        for _var_var_42, _var_var_43 in enumerate(chunks, 1):
            _var_var_37.append(f"[{_var_var_42}] File: {_var_var_43['file_path']}:{_var_var_43['start_line']}-{_var_var_43['end_line']}")
            _var_var_37.append(f"    Type: {_var_var_43['content_type']} ({_var_var_43['language']})")
            _var_var_37.append(f"    Score: {_var_var_43['score']:.4f}")
            _var_var_37.append(f"    Preview: {_var_var_43['preview']}")
            _var_var_37.append('')
        _var_var_37.append('</retrieved_context>')
        return '\n'.join(_var_var_37)
    _HISTORY_PREVIEW_LINES = 5

    def _build_history_output(self, chunks, query):
        _var_var_44 = datetime.now().strftime('%Y-%m-%dT%H:%M:%S')
        _var_var_37 = ['<retrieved_context>', f"Retrieved {len(chunks)} history chunks for query: {query}", f"Current time: {_var_var_44}", '']
        for _var_var_42, _var_var_43 in enumerate(chunks, 1):
            _var_var_37.append(f"[{_var_var_42}] file: {_var_var_43['file_path']}:{_var_var_43['start_line']}-{_var_var_43['end_line']}")
            _var_var_37.append(f"    Score: {_var_var_43['score']:.4f}")
            if _var_var_43.get('timestamp'):
                _var_var_37.append(f"    Timestamp: {_var_var_43['timestamp']}")
            if _var_var_43.get('session_id'):
                _var_var_37.append(f"    Session_id: {_var_var_43['session_id']}")
            _var_var_34 = _var_var_43.get('content', '')
            if _var_var_34:
                _var_var_38 = _var_var_34.split('\n')
                _var_var_45 = self._HISTORY_PREVIEW_LINES
                if len(_var_var_38) > _var_var_45 * 2:
                    _var_var_46 = _var_var_38[:_var_var_45]
                    _var_var_47 = _var_var_38[-_var_var_45:]
                    _var_var_48 = len(_var_var_38) - _var_var_45 * 2
                    _var_var_49 = _var_var_46 + [f"        ... ({_var_var_48} lines omitted) ..."] + _var_var_47
                else:
                    _var_var_49 = _var_var_38
                for _var_var_50 in _var_var_49:
                    _var_var_37.append(f"    Content:\n{_var_var_50}")
                else:
                    _var_var_37.append(f"    Preview: {_var_var_43['preview']}")
                _var_var_37.append('')
            _var_var_37.append('</retrieved_context>')
            return '\n'.join(_var_var_37)

    async def run_async(self):
        _var_var_51 = args.get('query', '')
        if not _var_var_51:
            return self._format_error("Parameter 'query' is required")
        _var_var_52, _var_var_53 = self._get_project_info_for_payload()
        if _var_var_53:
            return self._format_error(_var_var_53, fallback='Ensure project info is set in request context')
        _var_var_54 = {'query': _var_var_51, **_var_var_52}
        _var_var_55 = time.time()
        _var_var_1 = self._execute_with_retry(_var_var_54)
        _var_var_56 = time.time() - _var_var_55
        _var_var_57 = self.user_facing_name
        logger.info(f"SemanticSearch completed ({_var_var_57}): query={_var_var_51[:50]}...', duration={_var_var_56:.2f}s, success={_var_var_1.get('success', False)}")
        if _var_var_1.get('success'):
            _var_var_58 = _var_var_1.get('context', '')
            logger.debug(f"SemanticSearch result preview:\n{_var_var_58[:2000]}")
            _var_var_59 = self._format_concise(_var_var_58, _var_var_51)
            return _var_var_59
        return _var_var_1.get('error_response', self._format_error('Unknown error'))


class SemanticSearchTool:
    def __init__(self):
        super().__init__(name=TOOL_SEMANTIC_SEARCH, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_SEMANTIC_SEARCH, {}).get('description', ''), user_facing_name='Semantic Search')
        _var_var_0 = get_configured_settings()
        self.online_endpoint = _var_var_0.semantic_search_online_endpoint

    def _get_project_hash(self):
        _var_var_60 = self._get_system_info()
        return _var_var_60.get('project_hash')

    def _get_project_info_for_payload(self):
        _var_var_61 = self._get_project_hash()
        if not _var_var_61:
            return ({}, 'project_hash not configured')
        return ({'project_id': _var_var_61, 'from': 'deck', 'rerank': True}, None)

    def _make_request(self, payload):
        _var_var_62 = get_llm_proxy_auth()
        _var_var_63 = get_request_session_id() or ''
        _var_var_26 = get_request_group_id() or ''
        _var_var_64 = get_current_parent_tool_id() or ''
        if _var_var_62:
            return f"Bearer {_var_var_62}"
        _var_var_65 = {'Content-Type': 'application/json', 'Authorization': '', 'X-Session-Id': _var_var_26, 'X-Conv-Id': _var_var_63, 'X-Tool-Id': _var_var_64}
        _var_var_4 = requests.post(self.online_endpoint, json=payload, headers=_var_var_65, timeout=self.timeout)
        if _var_var_4.status_code != 200:
            raise SemanticSearchError(f"API returned status {_var_var_4.status_code}: {_var_var_4.text[:200]}", fallback='Check service logs for details')
        try:
            _var_var_66 = _var_var_4.json()
        except json.JSONDecodeError:
            raise SemanticSearchError(f"Failed to parse response: {_var_var_5}", fallback='Service returned invalid JSON')
        if _var_var_66.get('errCode') != 0:
            raise SemanticSearchError(f"API error: {_var_var_66.get('errMsg', 'Unknown error')}", fallback='Check API error message')
        _var_var_58 = _var_var_66.get('data', {}).get('context')
        if _var_var_58 is None:
            raise SemanticSearchError("Response missing 'context' field", fallback='Check API response format')
        return _var_var_58

    def _format_error(self, error, fallback):
        _var_var_1 = {'error': error, 'fallback': fallback or 'Use grep_content/glob/file_read for code search'}
        return json.dumps(_var_var_1, indent=2)