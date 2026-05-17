import logging
from typing import List
from f_1rzph7o5 import BuiltinHook
logger = logging.getLogger(__name__)

def get_default_builtin_hooks():
    _var_var_0 = []
    from f_54r21iu1 import PendingTrackerHook
    from f_j7fei11l import TaskContextHook
    from f_l2kjuvzb import HistoryContextHook
    from f_jqptr6nf import TaskSkillProgressHook
    _var_var_0.append(PendingTrackerHook())
    _var_var_0.append(TaskContextHook())
    _var_var_0.append(HistoryContextHook())
    _var_var_0.append(TaskSkillProgressHook())
    logger.debug('[BUILTIN_HOOKS] Created new hook instances. TaskContextHook._last_task_states has %d entries', len(TaskContextHook._last_task_states))
    return _var_var_0