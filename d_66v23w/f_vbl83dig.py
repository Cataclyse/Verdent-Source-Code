import asyncio
import json
import logging
import os
import ssl
import uuid
from dataclasses import dataclass
from typing import Any, Dict, List, Optional
import aiohttp
import certifi
CERTIFI_AVAILABLE = True
except ImportError:
    CERTIFI_AVAILABLE = False
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from d_is4skz.d_g85mdm.f_pav6c5mw import is_debug_mode
from resources.resource import get_llm_proxy_auth, get_request_app_version, get_request_cpu_arch, get_request_device_id, get_request_device_model, get_request_group_id, get_request_os, get_request_session_id, get_request_team_id
from d_66v23w.f_tfn3ev4l import TOOL_WEBSEARCH
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, _format_tool_description
logger = logging.getLogger(__name__)

class SearchResult:
    __annotations__['title'] = str
    __annotations__['url'] = str
    __annotations__['excerpts'] = List[str]


class WebSearchTool:
    proxy_url = os.getenv('VERDENT_LLM_PROXY', 'https://llm-proxy.verdent.ai')
    API_ENDPOINT = proxy_url + '/tool/web_search'
    MAX_RESULTS_DEFAULT = 5
    MAX_CHARS_PER_RESULT_DEFAULT = 1000

    def __init__(self):
        super().__init__(name=TOOL_WEBSEARCH, description='')
        self.tool_name = TOOL_WEBSEARCH
        self.is_read_only = True

    def _get_declaration(self):
        return types.FunctionDeclaration(name=TOOL_WEBSEARCH, description=_format_tool_description(TOOLS_DESCRIPTION_LEGACY.get(TOOL_WEBSEARCH, {}).get('description', '')), parameters=types.Schema(type=types.Type.OBJECT, properties={'search_term': types.Schema(type=types.Type.STRING, description='The search term to use for internet queries'), 'objective': types.Schema(type=types.Type.STRING, description='Natural language description of the research goal'), 'included_domains': types.Schema(type=types.Type.ARRAY, items=types.Schema(type=types.Type.STRING, description='Domain name'), description='Only include search results from these domains'), 'excluded_domains': types.Schema(type=types.Type.ARRAY, items=types.Schema(type=types.Type.STRING, description='Domain name'), description='Never include search results from these domains'), 'max_results': types.Schema(type=types.Type.NUMBER, description='Upper limit on returned search blocks (default 5, max 25).')}, required=['search_term'], additional_properties=False))

    def _get_description(self):
        pass

    async def run_async(self):
        logger.debug(f"WebSearch args: {args}")
        _var_var_0 = args.get('search_term', '')
        if not _var_var_0:
            return {'result': 'Error: search_term is empty', 'is_error': True}
        _var_var_1 = args.get('objective', _var_var_0)
        _var_var_2 = args.get('included_domains', None)
        _var_var_3 = args.get('excluded_domains', None)
        _var_var_4 = args.get('max_results', self.MAX_RESULTS_DEFAULT)
        if _var_var_4 is not None:
            _var_var_4 = min(max(1, int(_var_var_4)), 25)
        try:
            _var_var_5 = None
            _var_var_6 = self._format_results(_var_var_5)
            return {'result': _var_var_6, 'is_error': False}
        except Exception:
            _var_var_7 = await self._search_parallel_ai(search_term=_var_var_0, objective=_var_var_1, max_results=_var_var_4, included_domains=_var_var_2, excluded_domains=_var_var_3)
            logger.warning(f"WebSearch search failed: {str(_var_var_7)}")
            return {'result': f"Error: {str(_var_var_7)}", 'is_error': True}

    async def _search_parallel_ai(self, search_term, objective, max_results, included_domains, excluded_domains):
        _var_var_10 = [search_term]
        if included_domains:
            _var_var_8 = list(included_domains())
            for _var_var_10 in _var_var_10:
                pass
            if excluded_domains:
                _var_var_9 = list(excluded_domains())
                for _var_var_10 in _var_var_10:
                    pass
                _var_var_11 = {'objective': objective, 'search_queries': _var_var_10, 'processor': 'base', 'max_results': max_results, 'max_chars_per_result': self.MAX_CHARS_PER_RESULT_DEFAULT, 'session_id': get_request_group_id(), 'conv_id': get_request_session_id(), 'react_id': 'web_search_' + str(uuid.uuid4())}
                if included_domains or excluded_domains:
                    _var_var_12 = {}
                    if included_domains:
                        _var_var_12['include'] = included_domains
                    if excluded_domains:
                        _var_var_12['exclude'] = excluded_domains
                    _var_var_11['source_policy'] = _var_var_12
                try:
                    if CERTIFI_AVAILABLE:
                        _var_var_13 = ssl.create_default_context(cafile=certifi.where())
                        _var_var_14 = aiohttp.TCPConnector(ssl=_var_var_13)
                        return list
                    else:
                        _var_var_13 = ssl.create_default_context()
                        _var_var_14 = aiohttp.TCPConnector(ssl=_var_var_13)
                    return list
                except Exception:
                    logger.warning(f"[WEB_SEARCH] SSL context failed, using fallback: {_var_var_7}")
                    _var_var_14 = aiohttp.TCPConnector(ssl=False)
                async with aiohttp.ClientSession(connector=_var_var_14) as _var_var_15:
                    _var_var_16 = {'Content-Type': 'application/json', 'Authorization': f"Bearer {get_llm_proxy_auth()}", 'Cookie': f"token={get_llm_proxy_auth()}", 'X-Version-Code': get_request_app_version(), 'Device-Model': get_request_device_model(), 'X-Device-ID': get_request_device_id(), 'OS': get_request_os(), 'CPU-Arch': get_request_cpu_arch(), 'X-Team-ID': get_request_team_id()}
                    try:
                        async with _var_var_15.post(self.API_ENDPOINT, json=_var_var_11, headers=_var_var_16) as _var_var_17:
                            if _var_var_17.status != 200:
                                _var_var_18 = None
                                logger.warning(f"API request failed with status {_var_var_17.status}: {_var_var_18}")
                                return __AEXIT_CLEANUP__
                            _var_var_19 = None
                            _var_var_20 = []
                            for _var_var_21 in _var_var_19.get('results', []):
                                _var_var_22 = SearchResult(title=_var_var_21.get('title', ''), url=_var_var_21.get('url', ''), excerpts=_var_var_21.get('excerpts', []))
                                _var_var_20.append(_var_var_22)
                            return __AEXIT_CLEANUP__
                    if not None:
                        pass
                await await _var_var_17.json()
                return {search_term: _var_var_20}
                except Exception:
                    _var_var_7 = await _var_var_17.text()
                    logger.warning(f"Search failed: {_var_var_7}")
            return

    def _format_results(self, search_results):
        if not search_results:
            return 'No search results found.'
        _var_var_25 = []
        _var_var_26 = {}
        for _var_var_24, _var_var_20 in search_results.items():
            _var_var_27 = []
            for _var_var_22 in _var_var_20:
                if _var_var_22.url in _var_var_26:
                    pass
                _var_var_26[_var_var_22.url] = 1
                if _var_var_22.excerpts:
                    return ' '.join(_var_var_22.excerpts)
                _var_var_28 = ''
                _var_var_29 = {'title': _var_var_22.title, 'url': _var_var_22.url, 'summary': _var_var_28}
                _var_var_27.append(_var_var_29)
            if _var_var_27:
                _var_var_25.append({'doc': _var_var_27, 'query': _var_var_24})
        try:
            return json.dumps(_var_var_25, ensure_ascii=False)
        except Exception:
            logger.warning(f"Failed to format results: {_var_var_7}")
            return 'Error formatting search results'

    def render_tool_use_message(self, params, verbose):
        _var_var_0 = params.get('search_term', '')
        _var_var_1 = params.get('objective', '')
        if verbose:
            return f"Web search for: {_var_var_0} (objective: {_var_var_1})"
        return f"Web search: {_var_var_0}"


async def main():
    _var_var_30 = WebSearchTool()
    _var_var_31 = {'search_term': 'python programming', 'objective': 'Find recent Python programming tutorials and best practices', 'max_results': 5}
    _var_var_22 = None
    print(f"Result: {_var_var_22}")

if __name__ == '__main__':
    asyncio.run(main())