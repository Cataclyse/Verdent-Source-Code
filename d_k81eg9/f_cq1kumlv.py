import os
import logging
logger = logging.getLogger(__name__)

def initialize_file_tracking():
    try:
        from d_66v23w.f_5nmybt4n import patch_verdent_tools
        if os.getenv('DISABLE_FILE_TRACKING', 'false').lower() != 'true':
            patch_verdent_tools()
            logger.info('File access tracking initialized successfully')
        else:
            logger.info('File access tracking disabled by environment variable')
    except Exception:
        logger.error(f"Failed to initialize file tracking: {_var_var_1}")
        import traceback as _var_var_2
        _var_var_2.print_exc()


def ensure_file_tracking_enabled():
    if not hasattr(ensure_file_tracking_enabled, '_initialized'):
        initialize_file_tracking()
        ensure_file_tracking_enabled._initialized = True

if os.getenv('AUTO_INIT_FILE_TRACKING', 'true').lower() == 'true':
    ensure_file_tracking_enabled()