import logging
import os
from pathlib import Path

class LazyFileHandler:
    def __init__(self, filename, mode='a', encoding=None, delay=True, errors=None):
        self.filename = filename
        self.mode = mode
        self.encoding = encoding
        self.errors = errors
        self._stream = None
        super().__init__(filename, mode=mode, encoding=encoding, delay=True, errors=errors)

    def _open(self):
        _var_var_0 = os.path.dirname(self.filename)
        if _var_var_0:
            if not os.path.exists(_var_var_0):
                try:
                    os.makedirs(_var_var_0, exist_ok=True)
                except OSError:
                    raise
        return super()._open()