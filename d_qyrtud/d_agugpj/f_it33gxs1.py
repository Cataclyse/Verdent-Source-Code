import asyncio
import logging
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from datetime import datetime
logger = logging.getLogger(__name__)

class PermissionRequest:
    __annotations__['request_id'] = str
    __annotations__['tool_name'] = str
    __annotations__['command'] = str
    __annotations__['risk_level'] = str
    __annotations__['matched_rules'] = List[str]
    __annotations__['created_at'] = datetime
    __annotations__['async_response_event'] = Optional[asyncio.Event]
    __annotations__['response'] = Optional[str]
    created_at = field(default_factory=datetime.now)
    async_response_event = field(default=None)
    response = None


class PermissionRequestManager:
    __annotations__['_instance'] = Optional['PermissionRequestManager']
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            pass
        else:
            self._initialized = True
            self._pending_requests = {}

    def create_request(self, tool_name, command, risk_level, matched_rules):
        _var_var_0 = str(uuid.uuid4())
        _var_var_1 = PermissionRequest(request_id=_var_var_0, tool_name=tool_name, command=command, risk_level=risk_level, matched_rules=matched_rules or [])
        self._pending_requests[_var_var_0] = _var_var_1
        logger.info(f"Created permission request: {_var_var_0} for {tool_name}: {command[:50]}...")
        return _var_var_1

    async def wait_for_response(self, request_id):
        _var_var_1 = self._pending_requests.get(request_id)
        if not _var_var_1:
            logger.warning(f"Permission request not found: {request_id}")
        else:
            pass
        if _var_var_1.response is not None:
            logger.debug(f"Permission request {request_id} already has response: {_var_var_1.response}")
            _var_var_2 = _var_var_1.response
            self._cleanup_request(request_id)
            return _var_var_2
        if _var_var_1.async_response_event is None:
            _var_var_1.async_response_event = asyncio.Event()
        if _var_var_1.response is not None:
            logger.debug(f"Permission request {request_id} response arrived during event creation: {_var_var_1.response}")
            _var_var_2 = _var_var_1.response
            self._cleanup_request(request_id)
            return _var_var_2
        _var_var_2 = _var_var_1.response
        logger.debug(f"Permission request {request_id} completed with: {_var_var_2}")
        self._cleanup_request(request_id)
        return _var_var_2

    def handle_response(self, request_id, action):
        _var_var_1 = self._pending_requests.get(request_id)
        if not _var_var_1:
            logger.warning(f"Permission request not found for response: {request_id}")
            return False
        _var_var_1.response = action
        if _var_var_1.async_response_event:
            _var_var_1.async_response_event.set()
        logger.info(f"Permission request {request_id} responded with: {action}")
        return True

    def cancel_request(self, request_id, reason):
        _var_var_1 = self._pending_requests.get(request_id)
        if not _var_var_1:
            logger.debug(f"Cancel request {request_id}: not found")
            return False
        _var_var_1.response = 'deny'
        if _var_var_1.async_response_event:
            _var_var_1.async_response_event.set()
        self._cleanup_request(request_id)
        logger.info(f"Permission request {request_id} cancelled: {reason}")
        return True

    def cleanup_request(self, request_id):
        self._cleanup_request(request_id)

    def _cleanup_request(self, request_id):
        if request_id in self._pending_requests:
            logger.debug(f"Cleaning up permission request: {request_id}")
            # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 126)

    def get_pending_request(self, request_id):
        return self._pending_requests.get(request_id)

    def get_pending_count(self):
        return len(self._pending_requests)

    def clear_all(self):
        _var_var_3 = len(self._pending_requests)
        for _var_var_1 in self._pending_requests.values():
            _var_var_1.response = 'deny'
            if _var_var_1.async_response_event:
                _var_var_1.async_response_event.set()
        self._pending_requests.clear()
        if _var_var_3 > 0:
            logger.info(f"Cleared {_var_var_3} pending permission requests")

_manager_instance = None
__annotations__['_manager_instance'] = Optional[PermissionRequestManager]

def get_permission_request_manager():
    if _manager_instance is None:
        _manager_instance = PermissionRequestManager()
    return _manager_instance