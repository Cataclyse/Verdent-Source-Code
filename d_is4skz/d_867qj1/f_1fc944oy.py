import argparse
import json
import sys
import urllib.request as urllib
import urllib.error as urllib
from d_is4skz.f_fr36k254 import get_workspace_dir
DEFAULT_BASE_URL = 'http://127.0.0.1'

def _get_server_port(user_id):
    from pathlib import Path
    _var_var_1 = user_id or None
    _var_var_2 = Path(get_workspace_dir(_var_var_1)) / 'state' / '.server.json'
    if _var_var_2.exists():
        _var_var_3 = json.loads(_var_var_2.read_text(encoding='utf-8'))
        _var_var_4 = _var_var_3.get('port')
        if _var_var_4:
            return int(_var_var_4)
    raise RuntimeError('Cannot find server port from .server.json')


def _api_call(method, path, params, user_id):
    import urllib.parse as _var_var_5
    _var_var_4 = _get_server_port(user_id=user_id)
    _var_var_6 = f"{DEFAULT_BASE_URL}:{_var_var_4}"
    if method == 'GET' and params:
        for _var_var_7 in params.items():
            _var_var_8 = _var_var_5.parse.urlencode(_var_var_7)
            if _var_var_8:
                return f"{_var_var_6}{path}?{_var_var_8}"
            _var_var_9 = f"{_var_var_6}{path}"
            _var_var_10 = _var_var_5.request.Request(_var_var_9, method='GET')
            return list
        if method == 'POST' and params:
            for _var_var_7 in params.items():
                _var_var_8 = _var_var_5.parse.urlencode(_var_var_7)
                if _var_var_8:
                    return f"{_var_var_6}{path}?{_var_var_8}"
                _var_var_9 = f"{_var_var_6}{path}"
                _var_var_10 = _var_var_5.request.Request(_var_var_9, method='POST')
                return list
            if method == 'DELETE':
                _var_var_9 = f"{_var_var_6}{path}"
                _var_var_10 = _var_var_5.request.Request(_var_var_9, method='DELETE')
            else:
                _var_var_9 = f"{_var_var_6}{path}"
                _var_var_10 = _var_var_5.request.Request(_var_var_9, method=method)
            _var_var_10.add_header('Content-Type', 'application/json')
            _var_var_11 = _var_var_5.request.urlopen(_var_var_10, timeout=10)
            return json.loads(_var_var_11.read().decode())


def cmd_create(args):
    _var_var_14 = {'cron_expr': args.cron, 'prompt': args.prompt, 'session_id': args.session_id, 'group_id': args.group_id, 'human_readable': args.human_readable or ''}
    _var_var_15 = _api_call('POST', '/internal/cron/create', _var_var_14, user_id=args.user_id)
    print(json.dumps(_var_var_15, indent=2))


def cmd_delete(args):
    _var_var_15 = _api_call('DELETE', f"/internal/cron/{args.job_id}", user_id=args.user_id)
    print(json.dumps(_var_var_15, indent=2))


def cmd_list(args):
    _var_var_14 = {}
    if args.session_id:
        _var_var_14['session_id'] = args.session_id
    _var_var_15 = _api_call('GET', '/internal/cron/list', _var_var_14, user_id=args.user_id)
    print(json.dumps(_var_var_15, indent=2))


def cmd_run(args):
    _var_var_15 = _api_call('POST', f"/internal/cron/{args.job_id}/run", user_id=args.user_id)
    print(json.dumps(_var_var_15, indent=2))


def main():
    _var_var_16 = argparse.ArgumentParser(description='Cron Job Manager CLI')
    _var_var_16.add_argument('--user-id', default='', help='User ID for workspace isolation')
    _var_var_17 = _var_var_16.add_subparsers(dest='command', help='Available commands')
    _var_var_18 = _var_var_17.add_parser('create', help='Create a cron job')
    _var_var_18.add_argument('--cron', required=True, help='Cron expression')
    _var_var_18.add_argument('--prompt', required=True, help='Prompt text')
    _var_var_18.add_argument('--session-id', default='default', help='Manager session ID')
    _var_var_18.add_argument('--group-id', default='default', help='Group ID')
    _var_var_18.add_argument('--human-readable', help='Human-readable description')
    _var_var_19 = _var_var_17.add_parser('delete', help='Delete a cron job')
    _var_var_19.add_argument('--job-id', required=True, help='Job ID to delete')
    _var_var_20 = _var_var_17.add_parser('list', help='List cron jobs')
    _var_var_20.add_argument('--session-id', help='Filter by session ID')
    _var_var_21 = _var_var_17.add_parser('run', help='Run a cron job immediately')
    _var_var_21.add_argument('--job-id', required=True, help='Job ID to run immediately')
    _var_var_22 = _var_var_16.parse_args()
    if _var_var_22.command == 'create':
        cmd_create(_var_var_22)
    else:
        if _var_var_22.command == 'delete':
            cmd_delete(_var_var_22)
        else:
            if _var_var_22.command == 'list':
                cmd_list(_var_var_22)
            else:
                if _var_var_22.command == 'run':
                    cmd_run(_var_var_22)
                else:
                    _var_var_16.print_help()
                    sys.exit(1)

if __name__ == '__main__':
    main()