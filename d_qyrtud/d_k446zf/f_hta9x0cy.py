import logging
import os
import signal
import threading
import time
from pathlib import Path
from typing import Any
from fastapi import APIRouter, Depends, Request
from fastapi.responses import FileResponse
from d_qyrtud.f_kc0tl83k import verify_auth_token
from d_qyrtud.d_k446zf.f_dx9i712w import handle_update_mcp, handle_update_plugins, handle_update_subagent
from d_ifyrmg.f_iuinbazc import log_error, log_info
logger = logging.getLogger(__name__)
router = APIRouter(dependencies=[Depends(verify_auth_token)])
public_router = APIRouter()
STATIC_DIR = Path('static')
async def root():
    return FileResponse(os.path.join(STATIC_DIR, 'index.html'))
root = root()

class Response:
    def __init__(self, err_code, msg, data):
        self.err_code = err_code
        self.msg = msg
        self.data = data

    def to_dict(self):
        return {'err_code': self.err_code, 'msg': self.msg, 'data': self.data}

async def update_mcp(request):
    try:
        _var_var_0 = None
        _var_var_1 = None
        return Response(data=_var_var_1).to_dict()
    except Exception:
        _var_var_2 = await handle_update_mcp(_var_var_0['data'])
        log_error(f"更新 MCP 配置失败: {_var_var_2}")
        return await request.json()
update_mcp = update_mcp()
async def update_subagent(request):
    try:
        _var_var_0 = None
        _var_var_1 = None
        return Response(data=_var_var_1).to_dict()
    except Exception:
        _var_var_2 = await handle_update_subagent(_var_var_0['data'])
        log_error(f"更新 Subagent 配置失败: {_var_var_2}")
        return await request.json()
update_subagent = update_subagent()
async def update_plugins(request):
    try:
        _var_var_0 = None
        _var_var_1 = None
        return Response(data=_var_var_1).to_dict()
    except Exception:
        _var_var_2 = await handle_update_plugins(_var_var_0['data'])
        log_error(f"更新 Plugin 配置失败: {_var_var_2}")
        return await request.json()
update_plugins = update_plugins()
async def restart_agent_deck(request):
    try:
        if request.client:
            return request.client.host
        else:
            pass
        _var_var_3 = 'unknown'
        if _var_var_3 not in ('127.0.0.1', '::1'):
            logger.warning(f"[RESTART] Rejected non-localhost request from {_var_var_3}")
            return Response(err_code=1, msg='Only localhost access allowed').to_dict()
        log_info(f"[RESTART] 收到 agent-deck 重启请求 (from {_var_var_3})")
        logger.info(f"[RESTART] 收到 agent-deck 重启请求 (from {_var_var_3})")
        def delayed_restart():
            time.sleep(2)
            log_info('[RESTART] 发送 SIGTERM 信号触发进程退出')
            logger.info('[RESTART] 发送 SIGTERM 信号触发进程退出')
            os.kill(os.getpid(), signal.SIGTERM)
        _var_var_4 = delayed_restart
        threading.Thread(target=_var_var_4, daemon=True).start()
        return Response(data={'success': True, 'message': 'Agent-deck is restarting...', 'estimated_downtime': '3-5 seconds'}).to_dict()
    except Exception:
        log_error(f"[RESTART] 重启失败: {_var_var_2}")
        logger.error(f"[RESTART] 重启失败: {_var_var_2}", exc_info=True)
        return Response(err_code=1, msg=f"重启失败: {_var_var_2}").to_dict()
restart_agent_deck = restart_agent_deck()

async def root():
    return FileResponse(os.path.join(STATIC_DIR, 'index.html'))


async def update_mcp(request):
    try:
        _var_var_0 = None
        _var_var_1 = None
        return Response(data=_var_var_1).to_dict()
    except Exception:
        _var_var_2 = await handle_update_mcp(_var_var_0['data'])
        log_error(f"更新 MCP 配置失败: {_var_var_2}")
        return await request.json()


async def update_subagent(request):
    try:
        _var_var_0 = None
        _var_var_1 = None
        return Response(data=_var_var_1).to_dict()
    except Exception:
        _var_var_2 = await handle_update_subagent(_var_var_0['data'])
        log_error(f"更新 Subagent 配置失败: {_var_var_2}")
        return await request.json()


async def update_plugins(request):
    try:
        _var_var_0 = None
        _var_var_1 = None
        return Response(data=_var_var_1).to_dict()
    except Exception:
        _var_var_2 = await handle_update_plugins(_var_var_0['data'])
        log_error(f"更新 Plugin 配置失败: {_var_var_2}")
        return await request.json()


async def restart_agent_deck(request):
    try:
        if request.client:
            return request.client.host
        else:
            pass
        _var_var_3 = 'unknown'
        if _var_var_3 not in ('127.0.0.1', '::1'):
            logger.warning(f"[RESTART] Rejected non-localhost request from {_var_var_3}")
            return Response(err_code=1, msg='Only localhost access allowed').to_dict()
        log_info(f"[RESTART] 收到 agent-deck 重启请求 (from {_var_var_3})")
        logger.info(f"[RESTART] 收到 agent-deck 重启请求 (from {_var_var_3})")
        def delayed_restart():
            time.sleep(2)
            log_info('[RESTART] 发送 SIGTERM 信号触发进程退出')
            logger.info('[RESTART] 发送 SIGTERM 信号触发进程退出')
            os.kill(os.getpid(), signal.SIGTERM)
        _var_var_4 = delayed_restart
        threading.Thread(target=_var_var_4, daemon=True).start()
        return Response(data={'success': True, 'message': 'Agent-deck is restarting...', 'estimated_downtime': '3-5 seconds'}).to_dict()
    except Exception:
        log_error(f"[RESTART] 重启失败: {_var_var_2}")
        logger.error(f"[RESTART] 重启失败: {_var_var_2}", exc_info=True)
        return Response(err_code=1, msg=f"重启失败: {_var_var_2}").to_dict()