from contextvars import ContextVar
import logging
_log_disabled = ContextVar('log_disabled', default=False)
__annotations__['_log_disabled'] = ContextVar[bool]
_filter_installed = False
__annotations__['_filter_installed'] = bool

class ContextAwareFilter:
    def filter(self, record):
        return not _log_disabled.get()


def install_context_filter():
    if _filter_installed:
        pass
    else:
        _var_var_0 = logging.getLogger()
        _var_var_0.addFilter(ContextAwareFilter())
        _filter_installed = True


def disable_logging():
    _log_disabled.set(True)


def enable_logging():
    _log_disabled.set(False)


def is_logging_disabled():
    return _log_disabled.get()