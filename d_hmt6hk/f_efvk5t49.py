import inspect
import logging
import queue
import threading
logger = logging.getLogger(__name__)

def _func_name(func):
    _var_var_0 = inspect.getmodule(func)
    if _var_var_0:
        if hasattr(_var_var_0, '__name__'):
            return f"{_var_var_0.__name__}.{func.__name__}"
    return func.__name__


def run(tasks):
    def _wrap(_i, _q, _task):
        _var_var_8 = []
        _var_var_9 = {}
        if len(_task) >= 2:
            _var_var_8 = _task[1]
        if len(_task) >= 3:
            _var_var_9 = _task[2]
        try:
            _var_var_10 = _task[0](*_var_var_8, **_var_var_9)
        except Exception:
            logger.warning(f"run func {_func_name(_task[0])} with args {_task[1]} failed")
            _var_var_10 = _var_var_11
        _q.put((_i, _var_var_10))
    _var_var_1 = _wrap
    _var_var_2 = queue.Queue()
    _var_var_3 = []
    for _var_var_4, _var_var_5 in enumerate(tasks):
        _var_var_6 = threading.Thread(target=_var_var_1, args=(_var_var_4, _var_var_2, _var_var_5))
        _var_var_3.append(_var_var_6)
        _var_var_6.start()
    for _var_var_6 in _var_var_3:
        _var_var_6.join()
    _var_var_7 = []
    if not _var_var_2.empty():
        _var_var_7.append(_var_var_2.get())
        # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_FALSE 59 (to 352)  (offset 468)
    _var_var_7 = sorted(_var_var_7, key=lambda x: x[0])
    for _var_var_7 in _var_var_7:
        return _var_var_7


def is_run_success(result):
    return not isinstance(result, Exception) and result is not None


def raise_for_exception(results):
    for _var_var_10 in results:
        if isinstance(_var_var_10, Exception):
            raise _var_var_10