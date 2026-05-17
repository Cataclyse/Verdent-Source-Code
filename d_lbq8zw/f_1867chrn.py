from __future__ import annotations
from typing import Optional, Dict
from datetime import timedelta
from contextlib import AsyncExitStack
import asyncio
from mcp import ClientSession

async def safe_create_session(self, headers=None):
    _var_var_0 = self._merge_headers(headers)
    _var_var_1 = self._generate_session_key(_var_var_0)
    if _var_var_1 in self._sessions:
        async with self._session_lock as _var_var_2:
            _var_var_3 = __AWAITABLE__
            if not self._is_session_disconnected(_var_var_2):
                return __AEXIT_CLEANUP__
        try:
            return await _var_var_3.aclose()
        except Exception:
            pass
        # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 410)
        return _var_var_1
        # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 430)
    _var_var_3 = AsyncExitStack()
    try:
        _var_var_4 = self._create_client(_var_var_0)
        _var_var_5 = None
        from google.adk.tools.mcp_tool import StdioConnectionParams
        if isinstance(self._connection_params, StdioConnectionParams):
            _var_var_2 = None
            return await _var_var_3.enter_async_context(ClientSession(*_var_var_5[:2], **{'read_timeout_seconds': timedelta(seconds=self._connection_params.timeout)}))
        else:
            _var_var_2 = None
        self._sessions[_var_var_1] = (_var_var_2, _var_var_3)
        return __AEXIT_CLEANUP__
    except asyncio.CancelledError:
        await _var_var_2.initialize()
        if _var_var_3:
            pass
        raise
        except Exception:
            await _var_var_3.aclose()
            if _var_var_3:
                pass
            raise
        if not None:
            await _var_var_3.enter_async_context(ClientSession(*_var_var_5[:2]))
    await await _var_var_3.aclose()