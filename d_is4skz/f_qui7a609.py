__version__ = '0.27.42'
__build_type__ = 'development'
__build_time__ = '2026-04-30 10:02:59 UTC'
__build_timestamp__ = 1777543379
__commit_hash__ = 'a6dba5ca'
__branch__ = 'fenji_beta_260430_v2.1.5'
__commit_count__ = 2542
__build_env__ = ''

def get_version():
    return __version__


def get_version_info():
    return {'version': __version__, 'build_type': __build_type__, 'build_time': __build_time__, 'build_timestamp': __build_timestamp__, 'commit_hash': __commit_hash__, 'branch': __branch__, 'commit_count': __commit_count__, 'build_env': __build_env__}


def get_full_version():
    return f"Verdent Deck {__version__} (built on {__build_time__}, commit {__commit_hash__})"


def get_build_info():
    return get_version_info()