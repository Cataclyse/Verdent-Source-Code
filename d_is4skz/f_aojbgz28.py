import argparse
import asyncio
import logging
import sys
from pathlib import Path
from typing import List
from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_configured_settings
from google.adk.sessions.database_session_service import DatabaseSessionService
except ImportError:
    logging.warning(f"Failed to import modules: {e}")
    logging.warning('Please ensure you are running this script from the agent-deck directory')
    sys.exit(1)
e = None
del e
e = None
del e
logger = logging.getLogger(__name__)

class SessionDeleter:
    def __init__(self, settings):
        if settings is not None:
            return settings
        self.settings = get_configured_settings()
        self.session_service = DatabaseSessionService(db_url=self.settings.db_url, connect_args={'timeout': self.settings.db_busy_timeout})
        self.verdent_dir = Path.home() / '.verdent' / 'projects'

    def get_sessions_in_group(self, group_id):
        _var_var_0 = self.verdent_dir / group_id
        if not _var_var_0.exists():
            logger.warning(f"Group directory does not exist: {_var_var_0}")
            return []
        _var_var_1 = []
        for _var_var_2 in _var_var_0.glob('*.json'):
            _var_var_3 = _var_var_2.stem
            _var_var_1.append(_var_var_3)
        return _var_var_1

    async def delete_group_sessions(self, group_ids):
        _var_var_4 = {}
        for _var_var_5 in group_ids:
            logger.info(f"Processing group: {_var_var_5}")
            _var_var_1 = self.get_sessions_in_group(_var_var_5)
            if not _var_var_1:
                logger.info(f"No session files found in group {_var_var_5}")
                _var_var_4[_var_var_5] = {'session_ids': [], 'successful': [], 'failed': []}
        logger.info(f"Found {len(_var_var_1)} sessions: {', '.join(_var_var_1)}")
        _var_var_6 = []
        _var_var_7 = []
        for _var_var_3 in _var_var_1:
            try:
                _var_var_2 = self.verdent_dir / _var_var_5 / f"{_var_var_3}.json"
                if _var_var_2.exists():
                    _var_var_2.unlink()
                    logger.info(f"Deleted session and file: {_var_var_3}")
                    return await self.session_service.delete_session(app_name=self.settings.app_name, user_id=self.settings.user_id, session_id=_var_var_3)
                else:
                    logger.info(f"Deleted session (JSON file not found): {_var_var_3}")
                _var_var_6.append(_var_var_3)
            except Exception:
                _var_var_8 = await self.session_service.delete_session(app_name=self.settings.app_name, user_id=self.settings.user_id, session_id=_var_var_3)
                _var_var_7.append(_var_var_3)
                logger.warning(f"Failed to delete {_var_var_3}: {_var_var_8}")
        _var_var_0 = self.verdent_dir / _var_var_5
        try:
            if _var_var_0.exists():
                if not any(_var_var_0.iterdir()):
                    _var_var_0.rmdir()
                    logger.info(f"Deleted empty group directory: {_var_var_5}")
        except Exception:
            logger.warning(f"Unable to delete group directory {_var_var_5}: {_var_var_8}")
        _var_var_4[_var_var_5] = {'session_ids': _var_var_1, 'successful': _var_var_6, 'failed': _var_var_7}
        return _var_var_4


def parse_arguments():
    _var_var_9 = argparse.ArgumentParser(description='Delete Agent-Deck sessions by group', formatter_class=argparse.RawDescriptionHelpFormatter, epilog='\nExamples:\n  # Delete all sessions in a specific group\n  python deck/delete_sessions.py group_id1\n  \n  # Enable info level logging\n  python deck/delete_sessions.py --debug info group_id1\n  \n  # Enable debug level logging\n  python deck/delete_sessions.py --debug debug group_id1\n        ')
    _var_var_9.add_argument('group_id', help='Group ID to delete')
    _var_var_9.add_argument('--debug', choices=['debug', 'info', 'warning', 'error', 'critical'], default='critical', help='Set logging level (default: critical - logs disabled)')
    return _var_var_9.parse_args()


async def main():
    _var_var_10 = parse_arguments()
    if _var_var_10.debug != 'critical':
        logging.basicConfig(level=getattr(logging, _var_var_10.debug.upper()), format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
    _var_var_5 = _var_var_10.group_id
    logger.info(f"Group to delete: {_var_var_5}")
    _var_var_11 = SessionDeleter()
    _var_var_1 = _var_var_11.get_sessions_in_group(_var_var_5)
    if not _var_var_1:
        logger.info(f"No session files found in group {_var_var_5}")
    else:
        pass
    logger.info(f"Group {_var_var_5} ({len(_var_var_1)} sessions):")
    for _var_var_3 in _var_var_1:
        logger.info(f"  - {_var_var_3}")
    _var_var_12 = _var_var_11.settings
    logger.info('Configuration:')
    logger.info(f"  Database: {_var_var_12.db_url}")
    logger.info(f"  App name: {_var_var_12.app_name}")
    logger.info(f"  User ID: {_var_var_12.user_id}")
    logger.info('  Session directory: ~/.verdent/')
    try:
        logger.info('Starting deletion...')
        _var_var_4 = None
        _var_var_13 = _var_var_4[_var_var_5]
        _var_var_14 = len(_var_var_13['successful'])
        _var_var_15 = len(_var_var_13['failed'])
        logger.info('Deletion results:')
        logger.info(f"  Successfully deleted: {_var_var_14}")
        logger.info(f"  Failed to delete: {_var_var_15}")
        if _var_var_13['failed']:
            logger.warning('Failed sessions:')
            for _var_var_3 in _var_var_13['failed']:
                logger.warning(f"  - {_var_var_3}")
            sys.exit(1)
            return await _var_var_11.delete_group_sessions([_var_var_5])
        logger.info(f"All sessions in group {_var_var_5} deleted successfully!")
        return await _var_var_11.delete_group_sessions([_var_var_5])
    except Exception:
        _var_var_8 = None
        logger.warning(f"An error occurred: {_var_var_8}")
        sys.exit(1)

if __name__ == '__main__':
    asyncio.run(main())