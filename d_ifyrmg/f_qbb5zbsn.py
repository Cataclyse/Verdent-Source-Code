import os
import sys
import shutil
import subprocess
import shlex
from pathlib import Path

def setup_packaged_path():
    _var_var_0 = os.environ.copy()
    if hasattr(sys, '_MEIPASS'):
        _var_var_1 = Path(sys._MEIPASS) / 'bin'
        _var_var_2 = str(_var_var_1) + os.pathsep + os.environ.get('PATH', '')
        os.environ['PATH'] = _var_var_2
    else:
        pass


def is_tmux_available():
    if not shutil.which('tmux'):
        return False
    try:
        subprocess.run(['tmux', '-V'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        return False