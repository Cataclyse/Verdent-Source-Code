import asyncio
import gzip
import logging
import ssl
import time
from typing import AsyncGenerator, Tuple, Union
import aiohttp
import certifi
import requests
from d_ifyrmg.f_iuinbazc import log_error, log_info, log_warning
logger = logging.getLogger(__name__)

def _parse_host(host):
    if isinstance(host, str):
        if host.startswith('http://') or host.startswith('https://'):
            return host
        return 'http://' + host
    raise Exception('host is invalid, host=%s' % host)


def _add_headers(kwargs, context):
    _var_var_0 = kwargs.get('headers', {})
    if context:
        _var_var_0['Content-Type'] = context.get('Content-Type', 'application/json')
    kwargs['headers'] = _var_var_0


def _log(host, path, method):
    _var_var_1 = f"host[{host}] path[{path}] method[{method}]"
    return _var_var_1


def _parse_async_timeout(timeout):
    if isinstance(timeout, (tuple, list)):
        if len(timeout) == 2:
            _var_var_2, _var_var_3 = timeout
            _var_var_4 = None
    else:
        _var_var_4 = float(timeout)
        _var_var_2 = _var_var_4 * 0.3
        _var_var_3 = _var_var_4 - _var_var_2
    _var_var_5 = aiohttp.ClientTimeout(total=_var_var_4, connect=_var_var_2, sock_read=_var_var_3)
    logger.info(f"[TIMEOUT_CONFIG] total={_var_var_4}, connect={_var_var_2}, sock_read={_var_var_3} (input_timeout={timeout})")
    return _var_var_5


def _parse_proxy(url, proxies):
    if not proxies:
        pass
    else:
        pass
    _var_var_6 = None
    if url.startswith('https://'):
        _var_var_6 = proxies.get('https') or proxies.get('http')
    if url.startswith('http://'):
        _var_var_6 = proxies.get('http')
    if not _var_var_6:
        pass
    else:
        pass
    return _var_var_6


def _get_module(trust_env):
    if trust_env is None:
        return requests
    _var_var_7 = requests.Session()
    _var_var_7.trust_env = trust_env
    return _var_var_7


def get(host, path, params, context, timeout, **kwargs):
    _add_headers(kwargs, context)
    _var_var_7 = _get_module(kwargs.pop('trust_env', None))
    _var_var_8 = kwargs.pop('retry', 0)
    _var_var_9 = kwargs.pop('stream', False)
    _var_var_10 = kwargs.pop('valid', None)
    kwargs['timeout'] = timeout
    _var_var_11 = kwargs.pop('proxies', None)
    _var_var_12 = 0
    _var_var_13 = _log(host, path, 'get')
    if _var_var_12 <= _var_var_8:
        _var_var_12 += 1
        _var_var_14 = time.time() * 1000
        _var_var_15 = _parse_host(host)
        _var_var_16 = _var_var_15 + path
        _var_var_17 = time.time() * 1000
        _var_var_18 = -1
        try:
            _var_var_19 = _var_var_7.get(*(_var_var_16,), **{'params': params, 'stream': _var_var_9, 'proxies': _var_var_11, **kwargs})
            _var_var_18 = _var_var_19.status_code
            _var_var_19 = _var_var_19.json()
            try:
                if _var_var_10 is not None:
                    try:
                        _var_var_10(_var_var_19)
                    except Exception:
                        logger.warning('%s %s', _var_var_13, _var_var_20)
                        if _var_var_12 > _var_var_8:
                            raise _var_var_20
                    _var_var_21 = time.time() * 1000
                    logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
            _var_var_21 = time.time() * 1000
            logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
            return _var_var_19
            except Exception:
                logger.warning('%s %s', _var_var_13, _var_var_20)
                if _var_var_12 > _var_var_8:
                    raise _var_var_20
            _var_var_21 = time.time() * 1000
            logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
        _var_var_21 = time.time() * 1000
        logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
        return


def post(host, path, data, context, timeout, **kwargs):
    _add_headers(kwargs, context)
    _var_var_7 = _get_module(kwargs.pop('trust_env', None))
    _var_var_8 = kwargs.pop('retry', 0)
    _var_var_9 = kwargs.pop('stream', False)
    _var_var_10 = kwargs.pop('valid', None)
    kwargs['timeout'] = timeout
    _var_var_11 = kwargs.pop('proxies', None)
    _var_var_12 = 0
    _var_var_13 = _log(host, path, 'post')
    if _var_var_12 <= _var_var_8:
        _var_var_12 += 1
        _var_var_14 = time.time() * 1000
        _var_var_15 = _parse_host(host)
        _var_var_16 = _var_var_15 + path
        _var_var_17 = time.time() * 1000
        _var_var_18 = -1
        try:
            _var_var_19 = _var_var_7.post(*(_var_var_16,), **{'data': data, 'stream': _var_var_9, 'proxies': _var_var_11, **kwargs})
            _var_var_18 = _var_var_19.status_code
            _var_var_19 = _var_var_19.json()
            try:
                if _var_var_10 is not None:
                    try:
                        _var_var_10(_var_var_19)
                    except Exception:
                        logger.warning('%s %s', _var_var_13, _var_var_20)
                        if _var_var_12 >= _var_var_8:
                            raise _var_var_20
                    _var_var_21 = time.time() * 1000
                    logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
            _var_var_21 = time.time() * 1000
            logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
            return _var_var_19
            except Exception:
                logger.warning('%s %s', _var_var_13, _var_var_20)
                if _var_var_12 >= _var_var_8:
                    raise _var_var_20
            _var_var_21 = time.time() * 1000
            logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
        _var_var_21 = time.time() * 1000
        logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
        return


def put(host, path, data, context, timeout, **kwargs):
    _add_headers(kwargs, context)
    _var_var_7 = _get_module(kwargs.pop('trust_env', None))
    _var_var_8 = kwargs.pop('retry', 0)
    _var_var_9 = kwargs.pop('stream', False)
    _var_var_10 = kwargs.pop('valid', None)
    kwargs['timeout'] = timeout
    _var_var_11 = kwargs.pop('proxies', None)
    _var_var_12 = 0
    _var_var_13 = _log(host, path, 'put')
    if _var_var_12 <= _var_var_8:
        _var_var_12 += 1
        _var_var_14 = time.time() * 1000
        _var_var_15 = _parse_host(host)
        _var_var_16 = _var_var_15 + path
        _var_var_17 = time.time() * 1000
        _var_var_18 = -1
        try:
            _var_var_19 = _var_var_7.put(*(_var_var_16,), **{'data': data, 'stream': _var_var_9, 'proxies': _var_var_11, **kwargs})
            _var_var_18 = _var_var_19.status_code
            _var_var_19 = _var_var_19.json()
            try:
                if _var_var_10 is not None:
                    try:
                        _var_var_10(_var_var_19)
                    except Exception:
                        logger.warning('%s %s', _var_var_13, _var_var_20)
                        if _var_var_12 >= _var_var_8:
                            raise _var_var_20
                    _var_var_21 = time.time() * 1000
                    logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
            _var_var_21 = time.time() * 1000
            logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
            return _var_var_19
            except Exception:
                logger.warning('%s %s', _var_var_13, _var_var_20)
                if _var_var_12 >= _var_var_8:
                    raise _var_var_20
            _var_var_21 = time.time() * 1000
            logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
        _var_var_21 = time.time() * 1000
        logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
        return


def patch(host, path, data, context, timeout, **kwargs):
    _add_headers(kwargs, context)
    _var_var_7 = _get_module(kwargs.pop('trust_env', None))
    _var_var_8 = kwargs.pop('retry', 0)
    _var_var_9 = kwargs.pop('stream', False)
    _var_var_10 = kwargs.pop('valid', None)
    kwargs['timeout'] = timeout
    _var_var_11 = kwargs.pop('proxies', None)
    _var_var_12 = 0
    _var_var_13 = _log(host, path, 'patch')
    if _var_var_12 <= _var_var_8:
        _var_var_12 += 1
        _var_var_14 = time.time() * 1000
        _var_var_15 = _parse_host(host)
        _var_var_16 = _var_var_15 + path
        _var_var_17 = time.time() * 1000
        _var_var_18 = -1
        try:
            _var_var_19 = _var_var_7.patch(*(_var_var_16,), **{'data': data, 'stream': _var_var_9, 'proxies': _var_var_11, **kwargs})
            _var_var_18 = _var_var_19.status_code
            _var_var_19 = _var_var_19.json()
            try:
                if _var_var_10 is not None:
                    try:
                        _var_var_10(_var_var_19)
                    except Exception:
                        logger.warning('%s %s', _var_var_13, _var_var_20)
                        if _var_var_12 >= _var_var_8:
                            raise _var_var_20
                    _var_var_21 = time.time() * 1000
                    logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
            _var_var_21 = time.time() * 1000
            logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
            return _var_var_19
            except Exception:
                logger.warning('%s %s', _var_var_13, _var_var_20)
                if _var_var_12 >= _var_var_8:
                    raise _var_var_20
            _var_var_21 = time.time() * 1000
            logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
        _var_var_21 = time.time() * 1000
        logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
        return


class PostStreamResponseError:
    def __init__(self, original, body):
        _var_var_22 = f"original.message or 'HTTP {original.status}"
        if body:
            if len(body) > 200:
                return body[:200] + '...'
            return body
        _var_var_23 = '(empty body)'
        _var_var_24 = f"{_var_var_22}, body={_var_var_23}"
        super().__init__(original.request_info, original.history, status=original.status, message=_var_var_24, headers=original.headers)
        self.response_body = body

    def __str__(self):
        return f"self.message or 'HTTP {self.status} error"

    def __repr__(self):
        if self.response_body:
            return len(self.response_body)
        return f"PostStreamResponseError(status={self.status}, body_length={0})"


async def _ensure_success(response, log_str):
    try:
        response.raise_for_status()
    except aiohttp.ClientResponseError:
        _var_var_26 = ''
        try:
            _var_var_26 = None
            logger.warning('%s status[%s] response_body[%s]', log_str, _var_var_25.status, _var_var_26)
            return await response.text()
        except Exception:
            logger.warning('%s status[%s] read_body_error[%s]', log_str, _var_var_25.status, _var_var_27)
    raise PostStreamResponseError(_var_var_25, _var_var_26) from _var_var_25


async def get_async(host, path, params, context, timeout, **kwargs):
    _add_headers(kwargs, context)
    _var_var_8 = kwargs.pop('retry', 0)
    _var_var_10 = kwargs.pop('valid', None)
    _var_var_28 = kwargs.pop('trust_env', False)
    _var_var_11 = kwargs.pop('proxies', None)
    _var_var_5 = _parse_async_timeout(timeout)
    _var_var_12 = 0
    _var_var_13 = _log(host, path, 'get_async')
    _var_var_29 = ssl.create_default_context(cafile=certifi.where())
    _var_var_30 = aiohttp.TCPConnector(ssl=_var_var_29)
    try:
        async with aiohttp.ClientSession(connector=_var_var_30, connector_owner=True, timeout=_var_var_5, trust_env=_var_var_28) as _var_var_31:
            if _var_var_12 <= _var_var_8:
                _var_var_12 += 1
                _var_var_14 = time.time() * 1000
                _var_var_15 = _parse_host(host)
                _var_var_16 = _var_var_15 + path
                _var_var_32 = _parse_proxy(_var_var_16, _var_var_11)
                _var_var_17 = time.time() * 1000
                _var_var_18 = -1
                try:
                    async with _var_var_31.get(*(_var_var_16,), **{'params': params, 'proxy': _var_var_32, **kwargs}) as _var_var_33:
                        _var_var_18 = _var_var_33.status
                        _var_var_19 = None
                        return __AEXIT_CLEANUP__
                    try:
                        if _var_var_10 is not None:
                            try:
                                _var_var_10(_var_var_19)
                                return await _var_var_33.json()
                            except Exception:
                                _var_var_20 = await _ensure_success(_var_var_33, _var_var_13)
                                logger.warning('%s %s', _var_var_13, _var_var_20)
                                log_warning(f"{_var_var_13} error: {_var_var_20}")
                                if _var_var_12 > _var_var_8:
                                    raise _var_var_20
                            _var_var_21 = time.time() * 1000
                            logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                            log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                        _var_var_21 = time.time() * 1000
                        logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                        log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                        return __AEXIT_CLEANUP__
                    except asyncio.CancelledError:
                        await _var_var_33.json()
                        logger.warning('%s cancelled by WebSocket disconnect or task cancel', _var_var_13)
                        log_warning(f"{_var_var_13} cancelled by WebSocket disconnect or task cancel")
                        raise
                        except PostStreamResponseError:
                            _var_var_20 = await _var_var_33.json()
                            if _var_var_12 > _var_var_8:
                                raise _var_var_20
                        _var_var_21 = time.time() * 1000
                        logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                        log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                        except Exception:
                            _var_var_20 = await _var_var_33.json()
                            logger.warning('%s %s', _var_var_13, _var_var_20)
                            log_warning(f"{_var_var_13} error: {_var_var_20}")
                            if _var_var_12 > _var_var_8:
                                raise _var_var_20
                        _var_var_21 = time.time() * 1000
                        logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                        log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                _var_var_21 = time.time() * 1000
                logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                return __AEXIT_CLEANUP__
            return await _ensure_success(_var_var_33, _var_var_13)
    except asyncio.CancelledError:
        logger.warning('%s cancelled by WebSocket disconnect or task cancel', _var_var_13)
        log_warning(f"{_var_var_13} cancelled by WebSocket disconnect or task cancel")
        raise


async def post_async(host, path, data, json, context, timeout, **kwargs):
    _add_headers(kwargs, context)
    _var_var_8 = kwargs.pop('retry', 0)
    _var_var_10 = kwargs.pop('valid', None)
    _var_var_28 = kwargs.pop('trust_env', False)
    _var_var_34 = kwargs.pop('response_type', 'json')
    _var_var_11 = kwargs.pop('proxies', None)
    _var_var_35 = kwargs.pop('use_gzip', False)
    _var_var_36 = time.time() * 1000
    _var_var_13 = _log(host, path, 'post_async')
    _var_var_37 = 0
    _var_var_38 = 0
    if _var_var_35:
        if json is not None:
            import json as _var_var_39
            _var_var_40 = _var_var_39.dumps(json, ensure_ascii=False).encode('utf-8')
            _var_var_37 = len(_var_var_40)
            _var_var_41 = gzip.compress(_var_var_40)
            _var_var_38 = len(_var_var_41)
            data = _var_var_41
            json = None
            _var_var_0 = kwargs.get('headers', {})
            _var_var_0['Content-Encoding'] = 'gzip'
            kwargs['headers'] = _var_var_0
    _var_var_5 = _parse_async_timeout(timeout)
    _var_var_12 = 0
    _var_var_29 = ssl.create_default_context(cafile=certifi.where())
    _var_var_30 = aiohttp.TCPConnector(ssl=_var_var_29)
    try:
        async with aiohttp.ClientSession(connector=_var_var_30, connector_owner=True, timeout=_var_var_5, trust_env=_var_var_28) as _var_var_31:
            if _var_var_12 <= _var_var_8:
                _var_var_12 += 1
                _var_var_14 = time.time() * 1000
                _var_var_15 = _parse_host(host)
                _var_var_16 = _var_var_15 + path
                _var_var_32 = _parse_proxy(_var_var_16, _var_var_11)
                _var_var_17 = time.time() * 1000
                _var_var_18 = -1
                try:
                    async with _var_var_31.post(*(_var_var_16,), **{'data': data, 'json': json, 'proxy': _var_var_32, **kwargs}) as _var_var_33:
                        _var_var_18 = _var_var_33.status
                        if _var_var_34 == 'text':
                            _var_var_19 = None
                            return await _var_var_33.text()
                        else:
                            _var_var_19 = None
                        return __AEXIT_CLEANUP__
                    try:
                        if _var_var_10 is not None:
                            try:
                                _var_var_10(_var_var_19)
                                return await _var_var_33.json()
                            except Exception:
                                _var_var_20 = await _ensure_success(_var_var_33, _var_var_13)
                                logger.warning('%s %s', _var_var_13, _var_var_20)
                                log_warning(f"{_var_var_13} error: {_var_var_20}")
                                if _var_var_12 >= _var_var_8:
                                    raise _var_var_20
                            _var_var_21 = time.time() * 1000
                            if _var_var_35:
                                if _var_var_37 > 0:
                                    return f"gzip[{_var_var_37}->{_var_var_38}] "
                            else:
                                pass
                            _var_var_42 = ''
                            logger.info(f"{_var_var_13} status[{_var_var_18}] addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] {_var_var_42}total[{_var_var_21 - _var_var_36:.1f}]ms")
                            log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] {_var_var_42}parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                        _var_var_21 = time.time() * 1000
                        if _var_var_35:
                            if _var_var_37 > 0:
                                return f"gzip[{_var_var_37}->{_var_var_38}] "
                        else:
                            pass
                        _var_var_42 = ''
                        logger.info(f"{_var_var_13} status[{_var_var_18}] addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] {_var_var_42}total[{_var_var_21 - _var_var_36:.1f}]ms")
                        log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] {_var_var_42}parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                        return __AEXIT_CLEANUP__
                    except asyncio.CancelledError:
                        await _var_var_33.json()
                        logger.warning(f"{_var_var_13} cancelled by WebSocket disconnect or task cancel")
                        log_warning(f"{_var_var_13} cancelled by WebSocket disconnect or task cancel")
                        raise
                        except PostStreamResponseError:
                            _var_var_20 = await _var_var_33.json()
                            if _var_var_12 > _var_var_8:
                                raise _var_var_20
                        _var_var_21 = time.time() * 1000
                        if _var_var_35:
                            if _var_var_37 > 0:
                                return f"gzip[{_var_var_37}->{_var_var_38}] "
                        _var_var_42 = ''
                        logger.info(f"{_var_var_13} status[{_var_var_18}] addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] {_var_var_42}total[{_var_var_21 - _var_var_36:.1f}]ms")
                        log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] {_var_var_42}parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                        except Exception:
                            _var_var_20 = await _var_var_33.json()
                            logger.warning('%s %s', _var_var_13, _var_var_20)
                            log_warning(f"{_var_var_13} error: {_var_var_20}")
                            if _var_var_12 >= _var_var_8:
                                raise _var_var_20
                        _var_var_21 = time.time() * 1000
                        if _var_var_35:
                            if _var_var_37 > 0:
                                return f"gzip[{_var_var_37}->{_var_var_38}] "
                        _var_var_42 = ''
                        logger.info(f"{_var_var_13} status[{_var_var_18}] addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] {_var_var_42}total[{_var_var_21 - _var_var_36:.1f}]ms")
                        log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] {_var_var_42}parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                _var_var_21 = time.time() * 1000
                if _var_var_35:
                    if _var_var_37 > 0:
                        return f"gzip[{_var_var_37}->{_var_var_38}] "
                else:
                    pass
                _var_var_42 = ''
                logger.info(f"{_var_var_13} status[{_var_var_18}] addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] {_var_var_42}total[{_var_var_21 - _var_var_36:.1f}]ms")
                log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] {_var_var_42}parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                return __AEXIT_CLEANUP__
            return await _ensure_success(_var_var_33, _var_var_13)
    except asyncio.CancelledError:
        logger.warning('%s cancelled by WebSocket disconnect or task cancel', _var_var_13)
        log_warning(f"{_var_var_13} cancelled by WebSocket disconnect or task cancel")
        raise


async def put_async(host, path, data, json, context, timeout, **kwargs):
    _add_headers(kwargs, context)
    _var_var_8 = kwargs.pop('retry', 0)
    _var_var_10 = kwargs.pop('valid', None)
    _var_var_28 = kwargs.pop('trust_env', False)
    _var_var_11 = kwargs.pop('proxies', None)
    _var_var_5 = _parse_async_timeout(timeout)
    _var_var_12 = 0
    _var_var_13 = _log(host, path, 'put_async')
    _var_var_29 = ssl.create_default_context(cafile=certifi.where())
    _var_var_30 = aiohttp.TCPConnector(ssl=_var_var_29)
    try:
        async with aiohttp.ClientSession(connector=_var_var_30, connector_owner=True, timeout=_var_var_5, trust_env=_var_var_28) as _var_var_31:
            if _var_var_12 <= _var_var_8:
                _var_var_12 += 1
                _var_var_14 = time.time() * 1000
                _var_var_15 = _parse_host(host)
                _var_var_16 = _var_var_15 + path
                _var_var_32 = _parse_proxy(_var_var_16, _var_var_11)
                _var_var_17 = time.time() * 1000
                _var_var_18 = -1
                try:
                    async with _var_var_31.put(*(_var_var_16,), **{'data': data, 'json': json, 'proxy': _var_var_32, **kwargs}) as _var_var_33:
                        _var_var_18 = _var_var_33.status
                        _var_var_19 = None
                        return __AEXIT_CLEANUP__
                    try:
                        if _var_var_10 is not None:
                            try:
                                _var_var_10(_var_var_19)
                                return await _var_var_33.json()
                            except Exception:
                                _var_var_20 = await _ensure_success(_var_var_33, _var_var_13)
                                logger.warning('%s %s', _var_var_13, _var_var_20)
                                log_warning(f"{_var_var_13} error: {_var_var_20}")
                                if _var_var_12 >= _var_var_8:
                                    raise _var_var_20
                            _var_var_21 = time.time() * 1000
                            logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                        _var_var_21 = time.time() * 1000
                        logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                        return __AEXIT_CLEANUP__
                    except asyncio.CancelledError:
                        await _var_var_33.json()
                        logger.warning('%s cancelled by WebSocket disconnect or task cancel', _var_var_13)
                        log_warning(f"{_var_var_13} cancelled by WebSocket disconnect or task cancel")
                        raise
                        except PostStreamResponseError:
                            _var_var_20 = await _var_var_33.json()
                            if _var_var_12 > _var_var_8:
                                raise _var_var_20
                        _var_var_21 = time.time() * 1000
                        logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                        except Exception:
                            _var_var_20 = await _var_var_33.json()
                            logger.warning('%s %s', _var_var_13, _var_var_20)
                            log_warning(f"{_var_var_13} error: {_var_var_20}")
                            if _var_var_12 >= _var_var_8:
                                raise _var_var_20
                        _var_var_21 = time.time() * 1000
                        logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                _var_var_21 = time.time() * 1000
                logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                return __AEXIT_CLEANUP__
            return await _ensure_success(_var_var_33, _var_var_13)
    except asyncio.CancelledError:
        logger.warning('%s cancelled by WebSocket disconnect or task cancel', _var_var_13)
        log_warning(f"{_var_var_13} cancelled by WebSocket disconnect or task cancel")
        raise


async def patch_async(host, path, data, json, context, timeout, **kwargs):
    _add_headers(kwargs, context)
    _var_var_8 = kwargs.pop('retry', 0)
    _var_var_10 = kwargs.pop('valid', None)
    _var_var_28 = kwargs.pop('trust_env', False)
    _var_var_11 = kwargs.pop('proxies', None)
    _var_var_5 = _parse_async_timeout(timeout)
    _var_var_12 = 0
    _var_var_13 = _log(host, path, 'patch_async')
    _var_var_29 = ssl.create_default_context(cafile=certifi.where())
    _var_var_30 = aiohttp.TCPConnector(ssl=_var_var_29)
    try:
        async with aiohttp.ClientSession(connector=_var_var_30, connector_owner=True, timeout=_var_var_5, trust_env=_var_var_28) as _var_var_31:
            if _var_var_12 <= _var_var_8:
                _var_var_12 += 1
                _var_var_14 = time.time() * 1000
                _var_var_15 = _parse_host(host)
                _var_var_16 = _var_var_15 + path
                _var_var_32 = _parse_proxy(_var_var_16, _var_var_11)
                _var_var_17 = time.time() * 1000
                _var_var_18 = -1
                try:
                    async with _var_var_31.patch(*(_var_var_16,), **{'data': data, 'json': json, 'proxy': _var_var_32, **kwargs}) as _var_var_33:
                        _var_var_18 = _var_var_33.status
                        _var_var_19 = None
                        return __AEXIT_CLEANUP__
                    try:
                        if _var_var_10 is not None:
                            try:
                                _var_var_10(_var_var_19)
                                return await _var_var_33.json()
                            except Exception:
                                _var_var_20 = await _ensure_success(_var_var_33, _var_var_13)
                                logger.warning('%s %s', _var_var_13, _var_var_20)
                                log_warning(f"{_var_var_13} error: {_var_var_20}")
                                if _var_var_12 >= _var_var_8:
                                    raise _var_var_20
                            _var_var_21 = time.time() * 1000
                            logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                            log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                        _var_var_21 = time.time() * 1000
                        logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                        log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                        return __AEXIT_CLEANUP__
                    except asyncio.CancelledError:
                        await _var_var_33.json()
                        logger.warning('%s cancelled by WebSocket disconnect or task cancel', _var_var_13)
                        raise
                        except PostStreamResponseError:
                            _var_var_20 = await _var_var_33.json()
                            if _var_var_12 > _var_var_8:
                                raise _var_var_20
                        _var_var_21 = time.time() * 1000
                        logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                        log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                        except Exception:
                            _var_var_20 = await _var_var_33.json()
                            logger.warning('%s %s', _var_var_13, _var_var_20)
                            log_warning(f"{_var_var_13} error: {_var_var_20}")
                            if _var_var_12 >= _var_var_8:
                                raise _var_var_20
                        _var_var_21 = time.time() * 1000
                        logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                        log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                _var_var_21 = time.time() * 1000
                logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] parse_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_17 - _var_var_14, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
                log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] parse_cost[{_var_var_17 - _var_var_14}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
                return __AEXIT_CLEANUP__
            return await _ensure_success(_var_var_33, _var_var_13)
    except asyncio.CancelledError:
        logger.warning('%s cancelled by WebSocket disconnect or task cancel', _var_var_13)
        log_warning(f"{_var_var_13} cancelled by WebSocket disconnect or task cancel")
        raise


def post_stream_async(host, path, data, json, context, timeout, **kwargs):
    _add_headers(kwargs, context)
    _var_var_28 = kwargs.pop('trust_env', False)
    _var_var_11 = kwargs.pop('proxies', None)
    _var_var_8 = kwargs.pop('retry', 0)
    _var_var_35 = kwargs.pop('use_gzip', False)
    _var_var_13 = _log(host, path, 'post_stream_async')
    _var_var_37 = 0
    _var_var_38 = 0
    if _var_var_35:
        if json is not None:
            import json as _var_var_39
            _var_var_40 = _var_var_39.dumps(json, ensure_ascii=False).encode('utf-8')
            _var_var_37 = len(_var_var_40)
            _var_var_41 = gzip.compress(_var_var_40)
            _var_var_38 = len(_var_var_41)
            data = _var_var_41
            json = None
            _var_var_0 = kwargs.get('headers', {})
            _var_var_0['Content-Encoding'] = 'gzip'
            kwargs['headers'] = _var_var_0
    _var_var_5 = _parse_async_timeout(timeout)
    _var_var_14 = time.time() * 1000
    _var_var_15 = _parse_host(host)
    _var_var_16 = _var_var_15 + path
    _var_var_32 = _parse_proxy(_var_var_16, _var_var_11)
    _var_var_17 = time.time() * 1000
    _var_var_18 = -1
    _var_var_44 = None
    _var_var_45 = 0
    _var_var_43 = {'connection_start': None, 'connection_end': None, 'request_start': None, 'request_end': None}
    async def on_connection_create_start(session, trace_config_ctx, params):
        timing_info['connection_start'] = time.time()
    _var_var_46 = on_connection_create_start
    async def on_connection_create_end(session, trace_config_ctx, params):
        timing_info['connection_end'] = time.time()
    _var_var_47 = on_connection_create_end
    async def on_request_start(session, trace_config_ctx, params):
        timing_info['request_start'] = time.time()
    _var_var_48 = on_request_start
    async def on_request_end(session, trace_config_ctx, params):
        timing_info['request_end'] = time.time()
    _var_var_49 = on_request_end
    _var_var_50 = aiohttp.TraceConfig()
    _var_var_50.on_connection_create_start.append(_var_var_46)
    _var_var_50.on_connection_create_end.append(_var_var_47)
    _var_var_50.on_request_start.append(_var_var_48)
    _var_var_50.on_request_end.append(_var_var_49)
    _var_var_29 = ssl.create_default_context(cafile=certifi.where())
    _var_var_30 = aiohttp.TCPConnector(ssl=_var_var_29)
    try:
        async with aiohttp.ClientSession(connector=_var_var_30, connector_owner=True, timeout=_var_var_5, trust_env=_var_var_28, trace_configs=[_var_var_50]) as _var_var_31:
            _var_var_12 = 0
            _var_var_33 = None
            if _var_var_12 <= _var_var_8:
                _var_var_12 += 1
                try:
                    _var_var_44 = time.time()
                    _var_var_33 = None
                    _var_var_18 = _var_var_33.status
                    if _var_var_18 >= 400:
                        return __AEXIT_CLEANUP__
                    else:
                        pass
                    async with _var_var_33 as _var_var_45:
                        return (time.time() - _var_var_44) * 1000
                except asyncio.CancelledError:
                    await _ensure_success(_var_var_33, _var_var_13)
                    logger.warning('%s cancelled by WebSocket disconnect or task cancel', _var_var_13)
                    log_warning(f"{_var_var_13} cancelled by WebSocket disconnect or task cancel")
                    if _var_var_33 is not None:
                        _var_var_33.close()
                        _var_var_33 = None
                    raise
                    except PostStreamResponseError:
                        await _ensure_success(_var_var_33, _var_var_13)
                        if _var_var_33 is not None:
                            _var_var_33.close()
                            _var_var_33 = None
                        raise
                        except Exception:
                            _var_var_20 = await _ensure_success(_var_var_33, _var_var_13)
                            logger.warning('%s %s', _var_var_13, _var_var_20)
                            log_error(f"{_var_var_13} error: {_var_var_20}")
                            if _var_var_33 is not None:
                                _var_var_33.close()
                                _var_var_33 = None
                            if _var_var_12 > _var_var_8:
                                raise
                            try:
                                _var_var_45 = (time.time() - _var_var_44) * 1000
                            _var_var_45 = (time.time() - _var_var_44) * 1000
                            async with _var_var_33 as _var_var_51:
                                _var_var_52 = b''
                                _var_var_53 = 10485760
                                _var_var_54 = None
                                if not _var_var_54:
                                    pass
                            if len(_var_var_52) + len(_var_var_54) > _var_var_53:
                                raise ValueError(f"SSE line too large: {len(_var_var_52) + len(_var_var_54)} bytes, max: {_var_var_53}")
                            _var_var_52 += _var_var_54
                            if b'\n' in _var_var_52:
                                _var_var_55 = __ANEXT__
                                _var_var_52 = False
                                if not _var_var_55:
                                    pass
                            _var_var_56 = _var_var_55.decode('utf-8').strip()
                            if not _var_var_56:
                                pass
                        if not _var_var_51:
                            if _var_var_44 is not None:
                                _var_var_57 = (time.time() - _var_var_44) * 1000
                                logger.info('%s first_chunk_cost[%.3f]ms status[%s] addr[%s]' % (_var_var_13, _var_var_57, _var_var_18, _var_var_15))
                                _var_var_51 = True
                    # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 143 (to 2430)  (offset 2714)
                if _var_var_52:
                    _var_var_56 = _var_var_52.decode('utf-8').strip()
                    if _var_var_56:
                        pass
                return __AEXIT_CLEANUP__
        try:
            return False
        except asyncio.CancelledError:
            logger.warning('%s cancelled by WebSocket disconnect or task cancel', _var_var_13)
            log_warning(f"{_var_var_13} cancelled by WebSocket disconnect or task cancel")
            raise
            except Exception:
                _var_var_20 = await None
                logger.error('%s error: %s', _var_var_13, _var_var_20)
                log_error(f"{_var_var_13} error: {_var_var_20}")
                raise
            _var_var_21 = time.time() * 1000
            _var_var_58 = 0
            if _var_var_43['connection_start']:
                if _var_var_43['connection_end']:
                    _var_var_58 = (_var_var_43['connection_end'] - _var_var_43['connection_start']) * 1000
            if _var_var_35:
                if _var_var_37 > 0:
                    return f"gzip[{_var_var_37}->{_var_var_38}] "
            _var_var_42 = ''
            logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] %sparse_cost[%.3f] connection_cost[%.3f] write_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_42, _var_var_17 - _var_var_14, _var_var_58, _var_var_45, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
            log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] {_var_var_42}parse_cost[{_var_var_17 - _var_var_14}] connection_cost[{_var_var_58}] write_cost[{_var_var_45}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")
            return __AWAITABLE__
    _var_var_21 = time.time() * 1000
    _var_var_58 = 0
    if _var_var_43['connection_start']:
        if _var_var_43['connection_end']:
            _var_var_58 = (_var_var_43['connection_end'] - _var_var_43['connection_start']) * 1000
    if _var_var_35:
        if _var_var_37 > 0:
            return f"gzip[{_var_var_37}->{_var_var_38}] "
    _var_var_42 = ''
    logger.info('%s status_code[%s] remote_addr[%s] retry[%s/%s] %sparse_cost[%.3f] connection_cost[%.3f] write_cost[%.3f] req_cost[%.3f] cost[%.3f]' % ((_var_var_13, _var_var_18, _var_var_15, _var_var_12 - 1, _var_var_8, _var_var_42, _var_var_17 - _var_var_14, _var_var_58, _var_var_45, _var_var_21 - _var_var_17, _var_var_21 - _var_var_14)))
    log_info(f"{_var_var_13} status_code[{_var_var_18}] remote_addr[{_var_var_15}] retry[{_var_var_12 - 1}/{_var_var_8}] {_var_var_42}parse_cost[{_var_var_17 - _var_var_14}] connection_cost[{_var_var_58}] write_cost[{_var_var_45}] req_cost[{_var_var_21 - _var_var_17}] cost[{_var_var_21 - _var_var_14}]")