import logging
import time
import urllib.parse as urllib
from dataclasses import dataclass
from http import HTTPStatus
from typing import Any, Dict, Optional, Tuple
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from d_jix6my.f_il1wj8w6 import BYOK_MODEL_SUFFIX
from resources.resource import get_request_byok_config, get_request_group_id, get_request_session_id
from d_66v23w.f_tfn3ev4l import TOOL_WEBFETCH
from d_66v23w.f_k4h20ekl import build_function_declaration
logger = logging.getLogger(__name__)
DEFAULT_WEBFETCH_MODEL = 'claude-haiku-4-5@20251001'
WEBFETCH_SYSTEM_PROMPT = 'Combines the Query with the page text for analysis.'

class FetchResult:
    __annotations__['url'] = str
    __annotations__['code'] = int
    __annotations__['status_text'] = str
    __annotations__['bytes'] = int
    __annotations__['content'] = str
    __annotations__['result'] = str
    __annotations__['duration_ms'] = int


class WebFetchTool:
    __annotations__['_cache'] = Dict[(str, Dict)]
    CACHE_TTL = 900
    MAX_CHARS = 20000
    _cache = {}

    def __init__(self, allow_domains, deny_domains):
        self.allow_domains = allow_domains
        self.deny_domains = deny_domains or set()
        from d_jix6my.f_26dhhb4e import create_stream_by_model
        self._claude_client = create_stream_by_model(DEFAULT_WEBFETCH_MODEL, max_tokens=1024, session_state={}, use_beta_api=False)
        super().__init__(name=TOOL_WEBFETCH, description='')
        self.tool_name = TOOL_WEBFETCH
        self.is_read_only = True

    def _resolve_webfetch_model():
        _var_var_1 = get_request_byok_config()
        if not (isinstance(_var_var_1, list) and _var_var_1):
            return DEFAULT_WEBFETCH_MODEL
        else:
            for _var_var_2 in _var_var_1:
                _var_var_3 = _var_var_2.get('models', [])
                if not isinstance(_var_var_3, list):
                    pass
            for _var_var_4 in _var_var_3:
                if isinstance(_var_var_4, str):
                    if _var_var_4.endswith(BYOK_MODEL_SUFFIX):
                        pass
                else:
                    pass
        return DEFAULT_WEBFETCH_MODEL

    async def _run_model_async(self, content, query):
        try:
            from google.adk.models.llm_request import LlmRequest
            from google.genai import types
            _var_var_7 = self._resolve_webfetch_model()
            _var_var_8 = f"Query:\n{query}\n\n--- PAGE CONTENT START ---\n{content}\n--- PAGE CONTENT END ---"
            _var_var_9 = [types.Content(role='user', parts=[types.Part(text=_var_var_8)])]
            _var_var_10 = LlmRequest(model=_var_var_7, contents=_var_var_9, config=types.GenerateContentConfig(system_instruction=WEBFETCH_SYSTEM_PROMPT, temperature=0))
            self._claude_client.session_state['start_session_id'] = get_request_group_id()
            self._claude_client.session_state['conversation_id'] = get_request_session_id()
            self._claude_client.session_state['req_type'] = 'Web Fetch'
            _var_var_11 = ''
            _var_var_12 = None
            if not getattr(_var_var_12, 'partial', False):
                if _var_var_12.content:
                    return _var_var_12.content.parts
                else:
                    pass
                _var_var_13 = []
                for _var_var_11 in _var_var_13:
                    pass
            if _var_var_11:
                return _var_var_11.strip()
            else:
                pass
            return '⚠️ No response received from LLM.'
        except Exception:
            logger.warning(f"网页内容分析失败: {_var_var_14}")
            return f"⚠️ Error analyzing content: {str(_var_var_14)}"

    def _get_declaration(self):
        return build_function_declaration(self.name)

    async def run_async(self):
        _var_var_16 = None
        return {'result': _var_var_16.result, 'is_error': False}

    def _create_error_result(self, url, error_msg):
        return FetchResult(url=url, code=HTTPStatus.BAD_REQUEST, status_text=url, bytes=0, content='', result=error_msg, duration_ms=0)

    async def fetch(self, url, query):
        _var_var_17 = time.time()
        _var_var_18, _var_var_19 = self._normalize_url(url)
        if _var_var_19:
            return self._create_error_result(url, _var_var_18)
        _var_var_20, _var_var_19 = self._check_domain(url)
        if _var_var_19:
            return self._create_error_result(url, _var_var_20)
        _var_var_21 = self._cache.get(url)
        if _var_var_21:
            if time.time() - _var_var_21['ts'] < self.CACHE_TTL:
                _var_var_22 = _var_var_21['content']
                _var_var_23 = _var_var_21['code']
                _var_var_24 = _var_var_21['status']
                _var_var_25 = _var_var_21['bytes']
        else:
            _var_var_23 = await self._download(url)
            self._cache[url] = {'ts': time.time(), 'code': _var_var_23, 'status': _var_var_24, 'bytes': _var_var_25, 'content': _var_var_22}
        _var_var_26 = None
        logger.info(f"WebFetchTool: {url} {_var_var_23} msg: {_var_var_24}, len(model_answer): {len(_var_var_26)}")
        return FetchResult(url=url, code=_var_var_23, status_text=_var_var_24, bytes=_var_var_25, content=_var_var_22, result=_var_var_26, duration_ms=int((time.time() - _var_var_17) * 1000))

    def _normalize_url(url):
        try:
            _var_var_27 = urllib.parse.urlparse(url)
            if not (_var_var_27.scheme and _var_var_27.netloc):
                return (f"Invalid URL {url}. The URL parsed failed.", True)
            else:
                pass
        except Exception:
            pass
        if _var_var_27.scheme == 'http':
            _var_var_27 = _var_var_27._replace(scheme='https')
        return (_var_var_27.geturl(), False)

    def _check_domain(self, url):
        _var_var_28 = urllib.parse.urlparse(url).hostname or ''
        if self.allow_domains is not None:
            if _var_var_28 not in self.allow_domains:
                return (f"Domain {_var_var_28} is not in allow-list.", True)
        if _var_var_28 in self.deny_domains:
            return (f"Domain {_var_var_28} is in deny-list.", True)
        return ('', False)

    async def _download(self, url):
        from services.api.proxy import read_web_content_from_jina
        _var_var_30 = time.time()
        _var_var_31 = None
        logger.info(f"fetch cost(including retry): {(time.time() - _var_var_30) * 1000:.2f}ms")
        if _var_var_31.get('code') != 0:
            _var_var_20 = _var_var_31.get('msg', 'error')
            return (HTTPStatus.INTERNAL_SERVER_ERROR, 'URL Fetch Failed: ' + _var_var_20, 0, _var_var_20)
        _var_var_32 = _var_var_31.get('data', {})
        if not (_var_var_32 and _var_var_32.get('content', '')):
            _var_var_20 = 'No content received'
            return (HTTPStatus.INTERNAL_SERVER_ERROR, 'URL Fetch Failed: ' + _var_var_20, 0, _var_var_20)
        else:
            _var_var_33 = _var_var_32.get('content', '')
            _var_var_25 = len(_var_var_33.encode('utf-8'))
            if len(_var_var_33) > self.MAX_CHARS:
                _var_var_33 = _var_var_33[:self.MAX_CHARS] + '...[content truncated]'
        return (HTTPStatus.OK, 'OK', _var_var_25, _var_var_33)
    _resolve_webfetch_model = ('return', str)()
    _normalize_url = ('url', str, 'return', Tuple[(str, bool)])()