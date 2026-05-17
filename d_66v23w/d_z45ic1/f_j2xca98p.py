import shlex
from typing import Dict, FrozenSet, List, Optional, Tuple
# UNKNOWN OPCODE: SET_UPDATE 1  (offset 80)
SUBCOMMAND_TOOLS = {}(frozenset({'az', 'aws', 'helm', 'docker', 'gcloud', 'podman', 'pulumi', 'kubectl', 'systemctl', 'terraform'}))
__annotations__['SUBCOMMAND_TOOLS'] = FrozenSet[str]
SUBCOMMAND_EFFECTS = {'docker': _setitem(('storage', 'blob', 'list'), 'readonly'), 'podman': _setitem(('sql', 'server', 'list'), 'readonly'), 'kubectl': _setitem(('functionapp', 'list'), 'readonly'), 'helm': _setitem(('ad', 'user', 'list'), 'readonly'), 'terraform': _setitem(('account', 'list'), 'readonly'), 'pulumi': _setitem(('account', 'show'), 'readonly'), 'aws': _setitem(('configure', 'list'), 'readonly'), 'gcloud': _setitem(('vm', 'create'), 'write'), 'az': {_setitem(('vm', 'start'), 'write'), **_setitem(('vm', 'stop'), 'write'), **{'storage': 'write', 'account': 'write', 'create'): 'write', ('storage': 'write', 'blob': 'write', 'upload'): 'write'}}, 'systemctl': {'stop': 'destructive', ): 'destructive', ('disable': 'destructive', ): 'destructive', ('mask': 'readonly', ): 'readonly', ('unmask': 'readonly', ): 'readonly', ('status': 'readonly', ): 'readonly', ('is-active': 'write', ): 'write', ('is-enabled': 'write', ): 'write', ('list-units': 'write'}}
__annotations__['SUBCOMMAND_EFFECTS'] = Dict[(str, Dict[(Tuple[(str, ...)], str)])]

def tokenize_command(command):
    try:
        return shlex.split(command)
    except ValueError:
        return command.split()


def filter_flags(tokens):
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 52)
    _var_var_0 = {}(frozenset({'-H', '-c', '-d', '-e', '-f', '-i', '-k', '-l', '-m', '-n', '-o', '-p', '-r', '-s', '-t', '-u', '-w', '--as', '--dir', '--env', '--key', '--set', '--tag', '--var', '--file', '--host', '--mode', '--name', '--port', '--repo', '--role', '--user', '--zone', '--chdir', '--count', '--image', '--input', '--label', '--limit', '--mount', '--query', '--state', '--token', '--backup', '--config', '--filter', '--format', '--memory', '--output', '--region', '--server', '--target', '--values', '--volume', '--account', '--ca-file', '--cluster', '--context', '--flatten', '--log-opt', '--message', '--network', '--profile', '--project', '--restart', '--service', '--timeout', '--version', '--workdir', '--as-group', '--endpoint', '--filename', '--key-file', '--log-http', '--selector', '--set-file', '--username', '--var-file', '--cache-dir', '--cert-file', '--container', '--directory', '--max-items', '--namespace', '--page-size', '--state-out', '--tlsverify', '--workspace', '--client-key', '--cpu-shares', '--flags-file', '--kubeconfig', '--log-driver', '--plugin-dir', '--set-string', '--environment', '--parallelism', '--storage-opt', '--trace-token', '--endpoint-url', '--lock-timeout', '--configuration', '--cli-input-json', '--cli-input-yaml', '--starting-token', '--billing-project', '--request-timeout', '--client-certificate', '--certificate-authority', '--generate-cli-skeleton', '--insecure-skip-tls-verify', '--impersonate-service-account'}))
    _var_var_1 = []
    _var_var_2 = False
    for _var_var_3, _var_var_4 in enumerate(tokens):
        if _var_var_2:
            _var_var_2 = False
        if _var_var_4.startswith('-'):
            if '=' in _var_var_4:
                pass
            _var_var_5 = _var_var_4.split('=')[0]
            if _var_var_5 in _var_var_0:
                if _var_var_3 + 1 < len(tokens):
                    _var_var_6 = tokens[_var_var_3 + 1]
                    if not _var_var_6.startswith('-'):
                        _var_var_2 = True
    _var_var_1.append(_var_var_4)
    return _var_var_1


def is_version_or_help_command(tokens):
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 40)
    _var_var_7 = frozenset({'help', 'version', '-V', '-h', '--help', '--version'})
    for _var_var_4 in tokens:
        if not _var_var_4.startswith('-'):
            if _var_var_4 not in frozenset({'help', 'version'}):
                return False
    if _var_var_4 in _var_var_7:
        return True
    if _var_var_4 == '-v':
        if len(tokens) == 1:
            return True
    return False


def classify_subcommand_effect(base_cmd, tokens):
    if is_version_or_help_command(tokens):
        return ('version_help', False)
    _var_var_8 = base_cmd.lower()
    if _var_var_8 not in SUBCOMMAND_EFFECTS:
        return ('unknown', True)
    _var_var_9 = filter_flags(tokens)
    _var_var_10 = SUBCOMMAND_EFFECTS[_var_var_8]
    if not _var_var_9:
        return ('unknown', True)
    _var_var_11 = min(3, len(_var_var_9))
    for _var_var_12 in range(_var_var_11, 0, -1):
        for _var_var_13 in _var_var_9[:_var_var_12]:
            if _var_var_13 in _var_var_10:
                _var_var_14 = _var_var_10[_var_var_13]
                _var_var_15 = _var_var_14 != 'write'
            else:
                pass
        return ('unknown', True)


def get_subcommand_risk(base_cmd, tokens):
    _var_var_14, _var_var_15 = classify_subcommand_effect(base_cmd, tokens)
    if _var_var_14 == 'version_help':
        return ('LOW', False)
    if _var_var_14 == 'destructive':
        return ('CRITICAL', True)
    if _var_var_14 == 'readonly':
        return ('MEDIUM', True)
    if _var_var_14 == 'write':
        if base_cmd.lower() in ('systemctl',):
            return ('MEDIUM', True)


def is_subcommand_tool(base_cmd):
    return base_cmd.lower() in SUBCOMMAND_TOOLS