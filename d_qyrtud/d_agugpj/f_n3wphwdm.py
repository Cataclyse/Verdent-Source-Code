import asyncio
import logging
import time
from typing import Optional, Set
from fastapi import WebSocket
from starlette.websockets import WebSocketState
from d_ifyrmg.f_iuinbazc import log_error, log_info, log_warning
logger = logging.getLogger(__name__)
IDLE_TIMEOUT_SECONDS = 1200
IDLE_CHECK_INTERVAL_SECONDS = 60

class ConnectionManager:
    def __init__(self):
        self.active_tasks = {}
        self.last_activity = {}
        self._idle_checker_task = None

    async def connect(self, websocket):
        self.active_tasks[websocket] = set()
        self.last_activity[websocket] = time.time()
        logger.debug(f"连接管理器：客户端已连接，当前连接数: {len(self.active_tasks)}")
        self._ensure_idle_checker_running()

    async def disconnect(self, websocket):
        _var_var_0 = self.active_tasks.get(websocket, set())
        _var_var_1 = len(_var_var_0)
        _var_var_2 = 0
        if _var_var_1 == 0:
            if websocket not in self.active_tasks:
                pass
        else:
            logger.debug(f"开始断开连接，当前有 {_var_var_1} 个任务")
            _var_var_3 = []
            for _var_var_4 in _var_var_0:
                if not _var_var_4.done():
                    logger.debug(f"正在取消任务: {_var_var_4}")
                    _var_var_4.cancel()
                    _var_var_2 += 1
                    _var_var_3.append(_var_var_4)
            logger.debug(f"任务已完成，无需取消: {_var_var_4}")
        if _var_var_3:
            logger.debug(f"等待 {len(_var_var_3)} 个任务完成取消...")
            _var_var_5 = await asyncio.wait(_var_var_3, timeout=2, return_when=asyncio.ALL_COMPLETED)
            _var_var_6 = None
            if _var_var_6:
                logger.debug(f"还有 {len(_var_var_6)} 个任务未在超时内完成取消，继续清理")
                _var_var_7.cancel()
                for _var_var_7, _var_var_8 in _var_var_6:
                    pass
                return await asyncio.gather(*_var_var_6, **{'return_exceptions': True})
            _var_var_8 = []
            for _var_var_9 in _var_var_5:
                for _var_var_10 in _var_var_8:
                    _var_var_11 = _var_var_9 + _var_var_10
                    logger.debug(f"任务取消完成：{_var_var_11}/{len(_var_var_3)} 个任务成功取消")
                if websocket in self.active_tasks:
                    # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 1138)
                if websocket in self.last_activity:
                    # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 1172)
                _var_var_12 = len(self.active_tasks)
                logger.debug(f"连接管理器：客户端已断开，已取消 {_var_var_2}/{_var_var_1} 个任务，剩余连接数: {_var_var_12}")
                return

    def add_task(self, websocket, task):
        if websocket in self.active_tasks:
            self.active_tasks[websocket].add(task)
            _var_var_1 = len(self.active_tasks[websocket])
            logger.debug(f"添加任务到管理器: {task}, 当前任务数: {_var_var_1}")
            (self, websocket)(lambda t: self._remove_task(websocket, t))

    def _remove_task(self, websocket, task):
        _var_var_14 = self.active_tasks.get(websocket)
        if _var_var_14:
            _var_var_14.discard(task)
            logger.debug(f"任务完成并移除: {task}, 剩余任务数: {len(_var_var_14)}")

    def get_task_count(self, websocket):
        return len(self.active_tasks.get(websocket, set()))

    def get_total_connections(self):
        return len(self.active_tasks)

    def get_total_tasks(self):
        return list(self.active_tasks.values()())

    def update_activity(self, websocket):
        if websocket in self.last_activity:
            self.last_activity[websocket] = time.time()
            logger.debug(f"更新连接活动时间: {websocket.client}")

    def _ensure_idle_checker_running(self):
        if not self._idle_checker_task is not None or self._idle_checker_task.done():
            self._idle_checker_task = asyncio.create_task(self._check_idle_connections())
            logger.info('启动空闲连接检查任务')

    async def _check_idle_connections(self):
        _var_var_15 = IDLE_TIMEOUT_SECONDS / 60
        logger.info(f"空闲连接检查器已启动，超时时间: {IDLE_TIMEOUT_SECONDS}秒 ({_var_var_15}分钟)")
        try:
            _var_var_16 = time.time()
            _var_var_17 = []
            for _var_var_18, _var_var_19 in list(self.last_activity.items()):
                _var_var_20 = _var_var_16 - _var_var_19
                if _var_var_20 > IDLE_TIMEOUT_SECONDS:
                    _var_var_21 = len(self.active_tasks.get(_var_var_18, set()))
                    if _var_var_21 == 0:
                        _var_var_17.append((_var_var_18, _var_var_20))
                    logger.info(f"连接 {_var_var_18.client} 已超时 {_var_var_20 / 60:.1f} 分钟，但有 {_var_var_21} 个活动任务，跳过断开")
            for _var_var_18, _var_var_20 in _var_var_17:
                _var_var_22 = _var_var_20 / 60
                logger.warning(f"检测到空闲连接（已空闲 {_var_var_22:.1f} 分钟），主动断开: {_var_var_18.client}")
                try:
                    _var_var_18._idle_timeout = True
                    if _var_var_18.application_state != WebSocketState.DISCONNECTED:
                        pass
                except Exception:
                    _var_var_23 = await self.disconnect(_var_var_18)
                    logger.error(f"断开空闲连接时出错: {_var_var_23}")
            if not self.active_tasks:
                logger.info('没有活跃连接，空闲检查器退出')
                return await _var_var_18.close(code=1000, reason='Idle timeout: 20 minutes')
        except asyncio.CancelledError:
            logger.info('空闲连接检查器被取消')
        except Exception:
            logger.error(f"空闲连接检查器异常: {_var_var_23}")