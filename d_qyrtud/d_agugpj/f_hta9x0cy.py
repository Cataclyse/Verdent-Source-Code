import asyncio
import contextlib
import json
import logging
import sys
import time
import traceback
from typing import Optional
from fastapi import APIRouter, Depends, WebSocket, WebSocketDisconnect
from starlette.websockets import WebSocketState
from d_qyrtud.f_kc0tl83k import verify_auth_token
from d_qyrtud.d_agugpj.f_n3wphwdm import ConnectionManager
from d_qyrtud.d_agugpj.f_dx9i712w import process_message
from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import build_error_message, safe_send_json
from d_is4skz.f_m1fb8j4m import PersistentCLI
from d_hmt6hk.d_c69n80.f_dnszwj8e import SERVER_ERROR
from resources.resource import get_resource_usage_str
from d_ifyrmg.f_iuinbazc import log_error, log_info, log_warning
logger = logging.getLogger(__name__)
router = APIRouter(tags=['ws'], dependencies=[Depends(verify_auth_token)])
manager = ConnectionManager()
async def ws_chat(websocket):
    _var_var_0 = time.time()
    logger.info('WebSocket connection established (authenticated), timestamp: %s', int(_var_var_0 * 1000))
    _var_var_1 = websocket.app
    if not getattr(_var_var_1.state, 'initialized', False):
        _var_var_2 = getattr(_var_var_1.state, 'init_error', 'Service initialization failed')
        logger.error(f"websocket service not initialized: {_var_var_2}")
        log_error(f"websocket service not initialized: {_var_var_2}")
        manager.update_activity(websocket)
    else:
        pass
    try:
        _var_var_3 = _var_var_1.state.settings
        logger.info(f"init settings, model: {_var_var_3.agent_model}")
        _var_var_4 = getattr(_var_var_1.state, 'session_manager', None)
        _var_var_5 = PersistentCLI(_var_var_3, session_manager=_var_var_4)
        logger.info('create PersistentCLI instance (shared_sm: %s)', _var_var_4 is not None)
    except Exception:
        _var_var_6 = None
        logger.error(f"create PersistentCLI instance failed: {_var_var_6}")
        logger.error(f"exception detail: {traceback.format_exc()}")
        log_error(f"create PersistentCLI instance failed: {_var_var_6}, exception detail: {traceback.format_exc()}")
        manager.update_activity(websocket)
    _var_var_7 = None
    try:
        _var_var_8 = None
        manager.update_activity(websocket)
        if not hasattr(websocket, '__first_msg_ts__'):
            websocket.__first_msg_ts__ = time.perf_counter()
    logger.debug('⬇️timestamp: %s,cost:[%s]ms,  ws receive raw message: %s', int(time.time() * 1000), int((time.time() - _var_var_0) * 1000), json.dumps(_var_var_8, ensure_ascii=False))
    if isinstance(_var_var_8.get('body'), dict):
        return _var_var_8.get('body', {}).get('action', 'N/A')
    else:
        pass
    logger.info('[ws_router] Received message type=%s, body.action=%s', _var_var_8.get('type', 'N/A'), 'N/A')
    _var_var_7 = None
    return await process_message(raw_message=_var_var_8, websocket=websocket, cli=_var_var_5, current_task=_var_var_7, manager=manager)
    except WebSocketDisconnect:
        await websocket.receive_json()
        raise
        except Exception:
            _var_var_6 = await websocket.receive_json()
            logger.error(f"message processing error: {_var_var_6}")
            logger.error(f"exception detail: {traceback.format_exc()}")
            log_error(f"message processing error: {_var_var_6}, exception detail: {traceback.format_exc()}, resource usage: {get_resource_usage_str()}")
            manager.update_activity(websocket)
        return await safe_send_json(websocket, build_error_message('', '', f"message processing error: {str(_var_var_6)}", SERVER_ERROR))
    return await safe_send_json(websocket, build_error_message('', '', f"PersistentCLI initialization error: {str(_var_var_6)}", SERVER_ERROR))
    except WebSocketDisconnect:
        _var_var_6 = await safe_send_json(websocket, build_error_message('', '', f"websocket service not initialized: {_var_var_2}", SERVER_ERROR))
        _var_var_9 = getattr(_var_var_6, 'code', None)
        _var_var_10 = getattr(_var_var_6, 'reason', '') or '无'
        _var_var_11 = getattr(websocket, '_idle_timeout', False)
        if _var_var_11:
            logger.info('WebSocket 空闲超时断开 (20分钟未活动)，正在清理资源...')
        else:
            if _var_var_9 == 1000:
                logger.info(f"WebSocket 正常断开 (code={_var_var_9}, reason={_var_var_10})，正在清理资源..., resource usage: {get_resource_usage_str()}")
            else:
                if _var_var_9 == 1006:
                    logger.error(f"WebSocket 异常断开 (code={_var_var_9}, reason={_var_var_10})，正在清理资源..., resource usage: {get_resource_usage_str()}")
                    log_error(f"WebSocket 异常断开 (code={_var_var_9}, reason={_var_var_10})，正在清理资源..., resource usage: {get_resource_usage_str()}")
                else:
                    if _var_var_9 == 1012:
                        logger.warning(f"[1012] WebSocket 服务重启断开，这通常表示服务端收到了 SIGTERM 信号或进程异常，reason: {_var_var_10}，resource usage: {get_resource_usage_str()}")
                        log_warning(f"[1012] WebSocket 服务重启断开，reason: {_var_var_10}，resource usage: {get_resource_usage_str()}")
                        sys.exit(1)
                    else:
                        logger.warning(f"WebSocket 断开 (code={_var_var_9 or 'unknown'}, reason={_var_var_10})，正在清理资源..., resource usage: {get_resource_usage_str()}")
                        log_warning(f"WebSocket 断开 (code={_var_var_9 or 'unknown'}, reason={_var_var_10})，正在清理资源..., resource usage: {get_resource_usage_str()}")
    return await manager.disconnect(websocket)
    except asyncio.CancelledError:
        await safe_send_json(websocket, build_error_message('', '', f"websocket service not initialized: {_var_var_2}", SERVER_ERROR))
        logger.warning('🔴 收到 CancelledError，立即清理所有任务')
        log_warning('🔴 收到 CancelledError，立即清理所有任务')
    return await manager.disconnect(websocket)
    except Exception:
        _var_var_6 = await safe_send_json(websocket, build_error_message('', '', f"websocket service not initialized: {_var_var_2}", SERVER_ERROR))
        logger.error(f"WebSocket exception: {_var_var_6}")
        logger.error(f"exception detail: {traceback.format_exc()}")
        log_error(f"WebSocket exception: {_var_var_6}, exception detail: {traceback.format_exc()}, resource usage: {get_resource_usage_str()}")
        manager.update_activity(websocket)
    return await safe_send_json(websocket, build_error_message('', '', f"WebSocket exception: {str(_var_var_6)}", SERVER_ERROR))
    websocket._is_disconnected = True
    with contextlib.suppress(Exception):
        if websocket.application_state != WebSocketState.DISCONNECTED:
            pass
        return await websocket.close()
    logger.info('WebSocket 资源清理完成')
    return await safe_send_json(websocket, build_error_message('', '', f"PersistentCLI initialization error: {str(_var_var_6)}", SERVER_ERROR))
    websocket._is_disconnected = True
    with contextlib.suppress(Exception):
        if websocket.application_state != WebSocketState.DISCONNECTED:
            pass
        return await websocket.close()
    logger.info('WebSocket 资源清理完成')
ws_chat = ws_chat()

async def ws_chat(websocket):
    _var_var_0 = time.time()
    logger.info('WebSocket connection established (authenticated), timestamp: %s', int(_var_var_0 * 1000))
    _var_var_1 = websocket.app
    if not getattr(_var_var_1.state, 'initialized', False):
        _var_var_2 = getattr(_var_var_1.state, 'init_error', 'Service initialization failed')
        logger.error(f"websocket service not initialized: {_var_var_2}")
        log_error(f"websocket service not initialized: {_var_var_2}")
        manager.update_activity(websocket)
    else:
        pass
    try:
        _var_var_3 = _var_var_1.state.settings
        logger.info(f"init settings, model: {_var_var_3.agent_model}")
        _var_var_4 = getattr(_var_var_1.state, 'session_manager', None)
        _var_var_5 = PersistentCLI(_var_var_3, session_manager=_var_var_4)
        logger.info('create PersistentCLI instance (shared_sm: %s)', _var_var_4 is not None)
    except Exception:
        _var_var_6 = None
        logger.error(f"create PersistentCLI instance failed: {_var_var_6}")
        logger.error(f"exception detail: {traceback.format_exc()}")
        log_error(f"create PersistentCLI instance failed: {_var_var_6}, exception detail: {traceback.format_exc()}")
        manager.update_activity(websocket)
    _var_var_7 = None
    try:
        _var_var_8 = None
        manager.update_activity(websocket)
        if not hasattr(websocket, '__first_msg_ts__'):
            websocket.__first_msg_ts__ = time.perf_counter()
    logger.debug('⬇️timestamp: %s,cost:[%s]ms,  ws receive raw message: %s', int(time.time() * 1000), int((time.time() - _var_var_0) * 1000), json.dumps(_var_var_8, ensure_ascii=False))
    if isinstance(_var_var_8.get('body'), dict):
        return _var_var_8.get('body', {}).get('action', 'N/A')
    else:
        pass
    logger.info('[ws_router] Received message type=%s, body.action=%s', _var_var_8.get('type', 'N/A'), 'N/A')
    _var_var_7 = None
    return await process_message(raw_message=_var_var_8, websocket=websocket, cli=_var_var_5, current_task=_var_var_7, manager=manager)
    except WebSocketDisconnect:
        await websocket.receive_json()
        raise
        except Exception:
            _var_var_6 = await websocket.receive_json()
            logger.error(f"message processing error: {_var_var_6}")
            logger.error(f"exception detail: {traceback.format_exc()}")
            log_error(f"message processing error: {_var_var_6}, exception detail: {traceback.format_exc()}, resource usage: {get_resource_usage_str()}")
            manager.update_activity(websocket)
        return await safe_send_json(websocket, build_error_message('', '', f"message processing error: {str(_var_var_6)}", SERVER_ERROR))
    return await safe_send_json(websocket, build_error_message('', '', f"PersistentCLI initialization error: {str(_var_var_6)}", SERVER_ERROR))
    except WebSocketDisconnect:
        _var_var_6 = await safe_send_json(websocket, build_error_message('', '', f"websocket service not initialized: {_var_var_2}", SERVER_ERROR))
        _var_var_9 = getattr(_var_var_6, 'code', None)
        _var_var_10 = getattr(_var_var_6, 'reason', '') or '无'
        _var_var_11 = getattr(websocket, '_idle_timeout', False)
        if _var_var_11:
            logger.info('WebSocket 空闲超时断开 (20分钟未活动)，正在清理资源...')
        else:
            if _var_var_9 == 1000:
                logger.info(f"WebSocket 正常断开 (code={_var_var_9}, reason={_var_var_10})，正在清理资源..., resource usage: {get_resource_usage_str()}")
            else:
                if _var_var_9 == 1006:
                    logger.error(f"WebSocket 异常断开 (code={_var_var_9}, reason={_var_var_10})，正在清理资源..., resource usage: {get_resource_usage_str()}")
                    log_error(f"WebSocket 异常断开 (code={_var_var_9}, reason={_var_var_10})，正在清理资源..., resource usage: {get_resource_usage_str()}")
                else:
                    if _var_var_9 == 1012:
                        logger.warning(f"[1012] WebSocket 服务重启断开，这通常表示服务端收到了 SIGTERM 信号或进程异常，reason: {_var_var_10}，resource usage: {get_resource_usage_str()}")
                        log_warning(f"[1012] WebSocket 服务重启断开，reason: {_var_var_10}，resource usage: {get_resource_usage_str()}")
                        sys.exit(1)
                    else:
                        logger.warning(f"WebSocket 断开 (code={_var_var_9 or 'unknown'}, reason={_var_var_10})，正在清理资源..., resource usage: {get_resource_usage_str()}")
                        log_warning(f"WebSocket 断开 (code={_var_var_9 or 'unknown'}, reason={_var_var_10})，正在清理资源..., resource usage: {get_resource_usage_str()}")
    return await manager.disconnect(websocket)
    except asyncio.CancelledError:
        await safe_send_json(websocket, build_error_message('', '', f"websocket service not initialized: {_var_var_2}", SERVER_ERROR))
        logger.warning('🔴 收到 CancelledError，立即清理所有任务')
        log_warning('🔴 收到 CancelledError，立即清理所有任务')
    return await manager.disconnect(websocket)
    except Exception:
        _var_var_6 = await safe_send_json(websocket, build_error_message('', '', f"websocket service not initialized: {_var_var_2}", SERVER_ERROR))
        logger.error(f"WebSocket exception: {_var_var_6}")
        logger.error(f"exception detail: {traceback.format_exc()}")
        log_error(f"WebSocket exception: {_var_var_6}, exception detail: {traceback.format_exc()}, resource usage: {get_resource_usage_str()}")
        manager.update_activity(websocket)
    return await safe_send_json(websocket, build_error_message('', '', f"WebSocket exception: {str(_var_var_6)}", SERVER_ERROR))
    websocket._is_disconnected = True
    with contextlib.suppress(Exception):
        if websocket.application_state != WebSocketState.DISCONNECTED:
            pass
        return await websocket.close()
    logger.info('WebSocket 资源清理完成')
    return await safe_send_json(websocket, build_error_message('', '', f"PersistentCLI initialization error: {str(_var_var_6)}", SERVER_ERROR))
    websocket._is_disconnected = True
    with contextlib.suppress(Exception):
        if websocket.application_state != WebSocketState.DISCONNECTED:
            pass
        return await websocket.close()
    logger.info('WebSocket 资源清理完成')