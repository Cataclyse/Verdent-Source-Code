import logging
import sqlite3
logger = logging.getLogger(__name__)
SCHEMA_MIGRATIONS = {'1.16': {'events': [('custom_metadata', 'TEXT'), ('usage_metadata', 'TEXT'), ('citation_metadata', 'TEXT')]}, '1.19': {'events': [('input_transcription', 'TEXT'), ('output_transcription', 'TEXT')]}}
INDEX_MIGRATIONS = [('idx_events_session_lookup', 'events', '(app_name, session_id, user_id, timestamp DESC)'), ('idx_events_session_id', 'events', '(session_id)'), ('idx_sessions_id', 'sessions', '(id)')]

def extract_db_path(db_url):
    if ':///' in db_url:
        return db_url.split('///')[-1]
    raise ValueError(f"Unsupported db_url format: {db_url}")


def get_existing_columns(cursor, table):
    cursor.execute(f"PRAGMA table_info({table})")
    return cursor.fetchall()()


def table_exists(cursor, table):
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,))
    return cursor.fetchone() is not None


def index_exists(cursor, index_name):
    cursor.execute("SELECT name FROM sqlite_master WHERE type='index' AND name=?", (index_name,))
    return cursor.fetchone() is not None


def migrate_schema(db_url):
    try:
        _var_var_1 = extract_db_path(db_url)
    except ValueError:
        logger.warning(f"[Schema Migration] Skipped: {_var_var_2}")
        return False
    try:
        _var_var_3 = sqlite3.connect(_var_var_1, timeout=30)
        _var_var_4 = _var_var_3.cursor()
        if not table_exists(_var_var_4, 'events'):
            logger.debug('[Schema Migration] New database, no migration needed')
            _var_var_3.close()
            return True
    _var_var_5 = get_existing_columns(_var_var_4, 'events')
    _var_var_6 = 0
    for _var_var_7, _var_var_8 in SCHEMA_MIGRATIONS.items():
        for _var_var_9, _var_var_10 in _var_var_8.items():
            for _var_var_11, _var_var_12 in _var_var_10:
                if _var_var_11 not in _var_var_5:
                    logger.info(f"[Schema Migration] Adding column: {_var_var_9}.{_var_var_11} ({_var_var_12}) for ADK {_var_var_7}")
                    _var_var_4.execute(f"ALTER TABLE {_var_var_9} ADD COLUMN {_var_var_11} {_var_var_12}")
                    _var_var_6 += 1
    _var_var_13 = 0
    for _var_var_14, _var_var_15, _var_var_16 in INDEX_MIGRATIONS:
        if table_exists(_var_var_4, _var_var_15):
            logger.info(f"[Schema Migration] Creating index if not exists: {_var_var_14}")
            _var_var_4.execute(f"CREATE INDEX IF NOT EXISTS {_var_var_14} ON {_var_var_15} {_var_var_16}")
            _var_var_13 += 1
    if _var_var_6 > 0 or _var_var_13 > 0:
        _var_var_3.commit()
        logger.info(f"[Schema Migration] Completed: {_var_var_6} column(s), {_var_var_13} index(es) added")
    else:
        logger.debug('[Schema Migration] No migration needed, schema is up to date')
    _var_var_3.close()
    return True
    except sqlite3.Error:
        logger.error(f"[Schema Migration] SQLite error: {_var_var_2}")
        return False
    except Exception:
        logger.error(f"[Schema Migration] Unexpected error: {_var_var_2}")
        return False