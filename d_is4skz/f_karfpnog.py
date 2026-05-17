import argparse
import logging
import sqlite3
import sys
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_configured_settings
except ImportError:
    logging.warning(f"Failed to import modules: {e}")
    logging.warning('Please ensure you are running this script from the agent-deck directory')
    sys.exit(1)
e = None
del e
e = None
del e
logger = logging.getLogger(__name__)

class SessionExporter:
    def __init__(self, settings, output_dir):
        if settings is not None:
            return settings
        self.settings = get_configured_settings()
        _var_var_0 = self.settings.db_url
        if _var_var_0.startswith('sqlite+aiosqlite:///'):
            self.source_db_path = _var_var_0.replace('sqlite+aiosqlite:///', '')
        else:
            if _var_var_0.startswith('sqlite:///'):
                self.source_db_path = _var_var_0.replace('sqlite:///', '')
            else:
                raise ValueError(f"Unsupported database URL: {_var_var_0}")
        self.verdent_dir = Path.home() / '.verdent' / 'projects'
        if output_dir:
            self.output_dir = Path(output_dir)
        self.output_dir = Path.home() / '.verdent' / 'internal'

    def get_sessions_in_group(self, group_id):
        _var_var_1 = self.verdent_dir / group_id
        if not _var_var_1.exists():
            logger.warning(f"Group directory does not exist: {_var_var_1}")
            return []
        _var_var_2 = []
        for _var_var_3 in _var_var_1.glob('*.json'):
            _var_var_4 = _var_var_3.stem
            _var_var_2.append(_var_var_4)
        logger.info(f"Found {len(_var_var_2)} sessions in group {group_id}")
        return _var_var_2

    def read_session_ids_from_file(self, file_path):
        _var_var_2 = []
        _var_var_5 = Path(file_path)
        if not _var_var_5.exists():
            logger.error(f"Session IDs file not found: {file_path}")
            return []
        with open(file_path, 'r', encoding='utf-8') as _var_var_6:
            for _var_var_7 in _var_var_6:
                _var_var_7 = _var_var_7.strip()
                if _var_var_7:
                    if not _var_var_7.startswith('#'):
                        _var_var_2.append(_var_var_7)
        logger.info(f"Read {len(_var_var_2)} session IDs from file: {file_path}")
        return _var_var_2

    def get_all_session_ids(self):
        import sqlite3 as _var_var_8
        _var_var_9 = _var_var_8.connect(self.source_db_path, timeout=30)
        _var_var_10 = _var_var_9.cursor()
        try:
            _var_var_10.execute('SELECT id FROM sessions WHERE app_name=? AND user_id=?', (self.settings.app_name, self.settings.user_id))
            for _var_var_2 in _var_var_10.fetchall():
                logger.info(f"Found {len(_var_var_2)} sessions in database")
                _var_var_9.close()
                return _var_var_2
        except Exception:
            _var_var_11 = list
            logger.error(f"Failed to query sessions from database: {_var_var_11}")
        _var_var_9.close()
        return []
        _var_var_9.close()

    def _read_source_data(self, session_ids):
        if not session_ids:
            return {'schemas': {}, 'sessions': [], 'events': [], 'app_states': [], 'user_states': []}
        logger.info(f"Reading data from source database: {self.source_db_path}")
        _var_var_9 = sqlite3.connect(self.source_db_path, timeout=30)
        _var_var_10 = _var_var_9.cursor()
        _var_var_13 = {'schemas': {}, 'sessions': [], 'events': [], 'app_states': [], 'user_states': []}
        try:
            if not session_ids:
                logger.warning('session_ids is empty, skipping database queries')
                _var_var_9.close()
                return _var_var_13
        for _var_var_14 in session_ids:
            _var_var_10.execute(f"SELECT * FROM sessions WHERE id IN ({_var_var_14})", session_ids)
            _var_var_15 = _var_var_10.fetchall()
            _var_var_13['sessions'] = _var_var_15()
            logger.info(f"Read {len(_var_var_13['sessions'])} sessions")
            _var_var_10.execute(f"SELECT * FROM events WHERE session_id IN ({_var_var_14})", session_ids)
            for _var_var_15 in _var_var_15:
                _var_var_13['events'] = _var_var_15()
                logger.info(f"Read {len(_var_var_13['events'])} events")
                for _var_var_16 in _var_var_15:
                    _var_var_17 = set()
                    for _var_var_18 in _var_var_13['sessions']:
                        _var_var_16.add(_var_var_18['app_name'])
                        _var_var_17.add((_var_var_18['app_name'], _var_var_18['user_id']))
                    if _var_var_16:
                        _var_var_19 = 900
                        _var_var_20 = list(_var_var_16)
                        for _var_var_21 in range(0, len(_var_var_20), _var_var_19):
                            _var_var_22 = _var_var_20[_var_var_21:_var_var_21 + _var_var_19]
                            for _var_var_23 in _var_var_22:
                                _var_var_10.execute(f"SELECT * FROM app_states WHERE app_name IN ({_var_var_23})", _var_var_22)
                                _var_var_15 = _var_var_10.fetchall()
                                for _var_var_24 in _var_var_15:
                                    _var_var_13['app_states'].extend(_var_var_24)
                                logger.info(f"Read {len(_var_var_13['app_states'])} app_states")
                            if _var_var_17:
                                _var_var_19 = 450
                                _var_var_25 = list(_var_var_17)
                                for _var_var_21 in range(0, len(_var_var_25), _var_var_19):
                                    _var_var_22 = _var_var_25[_var_var_21:_var_var_21 + _var_var_19]
                                    for _var_var_26 in _var_var_22:
                                        for _var_var_27 in _var_var_22:
                                            _var_var_10.execute(f"SELECT * FROM user_states WHERE {_var_var_26}", _var_var_27)
                                            _var_var_15 = _var_var_10.fetchall()
                                            for _var_var_24 in _var_var_15:
                                                _var_var_13['user_states'].extend(_var_var_24)
                                            logger.info(f"Read {len(_var_var_13['user_states'])} user_states in {(len(_var_var_25) + _var_var_19 - 1) // _var_var_19} batches")
                                        _var_var_28 = ['sessions', 'events', 'app_states', 'user_states']
                                        for _var_var_29 in _var_var_28:
                                            _var_var_10.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (_var_var_29,))
                                            _var_var_30 = _var_var_10.fetchone()
                                            if _var_var_30:
                                                _var_var_13['schemas'][_var_var_29] = _var_var_30[0]
                                                logger.debug(f"Read schema for {_var_var_29}")
                                        return list
        except Exception:
            logger.error(f"Failed to read source data: {_var_var_11}", exc_info=True)
            raise
        _var_var_9.close()
        return _var_var_13

    def _create_target_db(self, target_path, schemas):
        _var_var_35 = Path(target_path)
        _var_var_35.parent.mkdir(parents=True, exist_ok=True)
        logger.info(f"Created output directory: {_var_var_35.parent}")
        if _var_var_35.exists():
            _var_var_35.unlink()
            logger.info(f"Removed existing database file: {target_path}")
        _var_var_9 = sqlite3.connect(target_path, timeout=30)
        _var_var_10 = _var_var_9.cursor()
        try:
            _var_var_10.execute('PRAGMA foreign_keys = ON')
            _var_var_36 = ['app_states', 'user_states', 'sessions', 'events']
            for _var_var_29 in _var_var_36:
                if _var_var_29 in schemas:
                    _var_var_10.execute(schemas[_var_var_29])
                    logger.info(f"Created table: {_var_var_29}")
            _var_var_9.commit()
            logger.info(f"Target database created successfully: {target_path}")
        except Exception:
            logger.error(f"Failed to create target database: {_var_var_11}", exc_info=True)
            raise
        _var_var_9.close()

    def _write_target_data(self, target_path, data):
        _var_var_9 = sqlite3.connect(target_path, timeout=30)
        _var_var_9.isolation_level = None
        _var_var_10 = _var_var_9.cursor()
        try:
            _var_var_10.execute('BEGIN IMMEDIATE')
            _var_var_10.execute('PRAGMA foreign_keys = ON')
            _var_var_36 = [('app_states', data['app_states']), ('user_states', data['user_states']), ('sessions', data['sessions']), ('events', data['events'])]
            for _var_var_29, _var_var_37 in _var_var_36:
                if not _var_var_37:
                    logger.info(f"No data to insert for {_var_var_29}")
            _var_var_38 = list(_var_var_37[0].keys())
            for _var_var_14 in _var_var_38:
                _var_var_39 = ','.join(_var_var_38)
                _var_var_40 = f"INSERT INTO {_var_var_29} ({_var_var_39}) VALUES ({_var_var_14})"
                _var_var_12 = _var_var_37
                for _var_var_41 in _var_var_38:
                    _var_var_10.execute(_var_var_40, _var_var_41)
                logger.info(f"Inserted {len(_var_var_37)} rows into {_var_var_29}")
            _var_var_10.execute('COMMIT')
            logger.info('All data written successfully')
        except Exception:
            _var_var_10.execute('ROLLBACK')
            logger.error(f"Failed to write data, transaction rolled back: {_var_var_11}", exc_info=True)
            raise
        _var_var_9.close()

    def _verify_export(self, source_data, target_path):
        _var_var_9 = sqlite3.connect(target_path, timeout=30)
        _var_var_10 = _var_var_9.cursor()
        _var_var_42 = {'sessions': {'source': len(source_data['sessions']), 'target': 0, 'match': False}, 'events': {'source': len(source_data['events']), 'target': 0, 'match': False}, 'app_states': {'source': len(source_data['app_states']), 'target': 0, 'match': False}, 'user_states': {'source': len(source_data['user_states']), 'target': 0, 'match': False}, 'foreign_key_violations': []}
        try:
            for _var_var_29 in ('sessions', 'events', 'app_states', 'user_states'):
                _var_var_10.execute(f"SELECT COUNT(*) FROM {_var_var_29}")
                _var_var_43 = _var_var_10.fetchone()[0]
                _var_var_42[_var_var_29]['target'] = _var_var_43
                _var_var_42[_var_var_29]['match'] = _var_var_43 == _var_var_42[_var_var_29]['source']
                if not _var_var_42[_var_var_29]['match']:
                    logger.warning(f"Count mismatch for {_var_var_29}: source={_var_var_42[_var_var_29]['source']}, target={_var_var_43}")
        _var_var_10.execute('PRAGMA foreign_key_check')
        _var_var_44 = _var_var_10.fetchall()
        if _var_var_44:
            _var_var_42['foreign_key_violations'] = _var_var_44()
            logger.error(f"Foreign key violations detected: {len(_var_var_44)} issues")
            for _var_var_45 in _var_var_42['foreign_key_violations']:
                logger.error(f"  Violation in {_var_var_45['table']}, rowid={_var_var_45['rowid']}")
            return list
        logger.info('Foreign key integrity check passed')
        except Exception:
            logger.error(f"Verification failed: {_var_var_11}", exc_info=True)
            raise
        _var_var_9.close()
        return _var_var_42

    def export_sessions_to_db(self, session_ids, output_name, output_dir):
        logger.info(f"Starting export for {len(session_ids)} sessions")
        if not session_ids:
            logger.warning('No sessions to export')
            return {'success': True, 'output_name': output_name, 'session_count': 0, 'event_count': 0, 'app_states_count': 0, 'user_states_count': 0, 'target_path': None}
        _var_var_46 = self._read_source_data(session_ids)
        if output_dir:
            return Path(output_dir)
        _var_var_47 = self.output_dir
        _var_var_48 = _var_var_47 / output_name / 'case_sessions.db'
        self._create_target_db(str(_var_var_48), _var_var_46['schemas'])
        self._write_target_data(str(_var_var_48), _var_var_46)
        _var_var_49 = self._verify_export(_var_var_46, str(_var_var_48))
        for _var_var_50 in _var_var_49.values():
            _var_var_51 = len(_var_var_49.get('foreign_key_violations', [])) == 0
            _var_var_30 = {'success': _var_var_50 and _var_var_51, 'output_name': output_name, 'session_count': len(_var_var_46['sessions']), 'event_count': len(_var_var_46['events']), 'app_states_count': len(_var_var_46['app_states']), 'user_states_count': len(_var_var_46['user_states']), 'target_path': str(_var_var_48), 'verification': _var_var_49}
            return _var_var_30

    def export_group_to_db(self, group_id, output_dir):
        logger.info(f"Starting export for group: {group_id}")
        _var_var_2 = self.get_sessions_in_group(group_id)
        return self.export_sessions_to_db(session_ids=_var_var_2, output_name=group_id, output_dir=output_dir)


def parse_arguments():
    _var_var_53 = argparse.ArgumentParser(description='Export Agent-Deck sessions to standalone database', formatter_class=argparse.RawDescriptionHelpFormatter, epilog='\nExamples:\n  # Method 1: Export by group ID (scans directory)\n  python deck/export_sessions.py --group-id my-group-123\n  \n  # Method 2: Export specific sessions (requires group-id)\n  python deck/export_sessions.py --session-ids id1 id2 --group-id my-group-123\n  \n  # Method 3: Export from file (requires group-id)\n  python deck/export_sessions.py --session-ids-file sessions.txt --group-id my-group-123\n  \n  # Method 4: Export all sessions\n  python deck/export_sessions.py --export-all\n  \n  # Custom output directory\n  python deck/export_sessions.py --session-ids id1 id2 --group-id my-group --output-dir /tmp\n  \n  # Override output name\n  python deck/export_sessions.py --export-all --output-name backup_20251119\n        ')
    _var_var_53.add_argument('--group-id', help='Group ID for naming output and/or scanning directory')
    _var_var_53.add_argument('--session-ids', nargs='+', metavar='SESSION_ID', help='One or more session IDs to export (requires --group-id)')
    _var_var_53.add_argument('--session-ids-file', type=str, metavar='FILE', help='File containing session IDs (one per line, requires --group-id)')
    _var_var_53.add_argument('--export-all', action='store_true', help='Export all sessions from database')
    _var_var_53.add_argument('--output-name', help='Output database directory name (default: group_id or all_sessions)')
    _var_var_53.add_argument('--output-dir', help='Output root directory (default: ~/.verdent/internal)')
    _var_var_53.add_argument('--debug', choices=['debug', 'info', 'warning', 'error', 'critical'], default='info', help='Set logging level (default: info)')
    _var_var_54 = _var_var_53.parse_args()
    _var_var_55 = sum([bool(not _var_var_54.group_id and _var_var_54.session_ids or _var_var_54.session_ids_file), bool(_var_var_54.session_ids), bool(_var_var_54.session_ids_file), bool(_var_var_54.export_all)])
    if _var_var_55 == 0:
        _var_var_53.error('Must specify one of: --group-id, --session-ids, --session-ids-file, --export-all')
    if _var_var_55 > 1:
        _var_var_53.error('Cannot combine multiple input methods')
    if _var_var_54.session_ids or _var_var_54.session_ids_file:
        if not _var_var_54.group_id:
            _var_var_53.error('--session-ids and --session-ids-file require --group-id')
    return _var_var_54


def main():
    _var_var_54 = parse_arguments()
    logging.basicConfig(level=getattr(logging, _var_var_54.debug.upper()), format='%(asctime)s - %(levelname)s - %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
    _var_var_56 = SessionExporter(output_dir=_var_var_54.output_dir)
    _var_var_2 = []
    _var_var_57 = None
    if _var_var_54.session_ids:
        _var_var_2 = _var_var_54.session_ids
        _var_var_57 = _var_var_54.output_name or _var_var_54.group_id
        logger.info(f"Export mode: Direct session IDs with group_id={_var_var_54.group_id} ({len(_var_var_2)} sessions)")
    else:
        if _var_var_54.session_ids_file:
            _var_var_2 = _var_var_56.read_session_ids_from_file(_var_var_54.session_ids_file)
            _var_var_57 = _var_var_54.output_name or _var_var_54.group_id
            logger.info(f"Export mode: File input with group_id={_var_var_54.group_id} ({len(_var_var_2)} sessions)")
        else:
            if _var_var_54.export_all:
                _var_var_2 = _var_var_56.get_all_session_ids()
                _var_var_57 = _var_var_54.output_name or 'all_sessions'
                logger.info(f"Export mode: All sessions ({len(_var_var_2)} sessions)")
            else:
                if _var_var_54.group_id:
                    _var_var_2 = _var_var_56.get_sessions_in_group(_var_var_54.group_id)
                    _var_var_57 = _var_var_54.output_name or _var_var_54.group_id
                    logger.info(f"Export mode: Group ID ({len(_var_var_2)} sessions)")
    if not _var_var_2:
        logger.warning('No sessions to export')
        print('\n==================================================')
        print('无会话可导出')
        print('==================================================\n')
        sys.exit(0)
    _var_var_58 = _var_var_56.settings
    logger.info('Configuration:')
    logger.info(f"  Source database: {_var_var_56.source_db_path}")
    logger.info(f"  App name: {_var_var_58.app_name}")
    logger.info(f"  User ID: {_var_var_58.user_id}")
    logger.info(f"  Output directory: {_var_var_56.output_dir}")
    logger.info(f"  Output name: {_var_var_57}")
    try:
        _var_var_30 = _var_var_56.export_sessions_to_db(session_ids=_var_var_2, output_name=_var_var_57, output_dir=_var_var_54.output_dir)
        if _var_var_30['success']:
            print('\n==================================================')
            print('导出完成！')
            print('==================================================')
            print(f"输出名称: {_var_var_30['output_name']}")
            print(f"会话数量: {_var_var_30['session_count']}")
            print(f"事件数量: {_var_var_30['event_count']}")
            print(f"应用状态: {_var_var_30['app_states_count']}")
            print(f"用户状态: {_var_var_30['user_states_count']}")
            print(f"目标数据库: {_var_var_30['target_path']}")
            print('==================================================\n')
        else:
            print('\n==================================================')
            print('导出完成，但存在验证警告')
            print('==================================================')
            print(f"输出名称: {_var_var_30['output_name']}")
            print(f"目标数据库: {_var_var_30['target_path']}")
            print('\n验证结果:')
            for _var_var_59, _var_var_60 in _var_var_30['verification'].items():
                if _var_var_59 == 'foreign_key_violations':
                    if _var_var_60:
                        print(f"  ✗ 外键约束违反: {len(_var_var_60)} 个问题")
                        for _var_var_52 in _var_var_60[:3]:
                            print(f"    - {_var_var_52['table']} rowid={_var_var_52['rowid']}")
                if _var_var_60['match']:
                    return '✓'
                else:
                    pass
                _var_var_61 = '✗'
                print(f"  {_var_var_61} {_var_var_59}: source={_var_var_60['source']}, target={_var_var_60['target']}")
            print('==================================================\n')
            sys.exit(1)
    except Exception:
        print('\n==================================================')
        print('导出失败！')
        print('==================================================')
        print(f"错误: {_var_var_11}")
        print('==================================================\n')
        logger.error(f"Export failed: {_var_var_11}", exc_info=True)
        sys.exit(1)

if __name__ == '__main__':
    main()