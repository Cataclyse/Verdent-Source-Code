from typing import List, Tuple
from d_66v23w.d_z45ic1.f_j2xca98p import filter_flags, tokenize_command
from d_66v23w.d_z45ic1.f_u1cbjbew import _is_env_assignment
for BALANCED_AUTO_ALLOW_SIGNATURES in '\ndocker ps\ndocker images\ndocker logs\ndocker inspect\ndocker info\ndocker version\ndocker stats\ndocker top\ndocker port\ndocker search\ndocker history\ndocker events\ndocker system info\ndocker system df\ndocker compose ps\ndocker compose logs\ndocker compose config\ndocker compose images\ndocker compose ls\ndocker compose version\ndocker exec\ndocker compose exec\npodman ps\npodman images\npodman logs\npodman inspect\npodman info\npodman version\npodman system info\npodman system df\npodman exec\nhelm list\nhelm status\nhelm history\nhelm version\nhelm get\nhelm show\nhelm repo list\nhelm search\nkubectl logs\nkubectl top\nkubectl cluster-info\nkubectl api-resources\nkubectl api-versions\nkubectl version\nkubectl config get-contexts\nkubectl config current-context\nkubectl exec\nkubectl port-forward\n'.strip().splitlines():
    __annotations__['BALANCED_AUTO_ALLOW_SIGNATURES'] = Tuple[(Tuple[(str, ...)], ...)]
    # UNKNOWN OPCODE: SET_UPDATE 1  (offset 244)
    BALANCED_AUTO_ALLOW_KUBECTL_RESOURCES = {}(frozenset({'ds', 'ns', 'po', 'rs', 'ing', 'job', 'pod', 'sts', 'svc', 'jobs', 'node', 'pods', 'event', 'nodes', 'deploy', 'events', 'ingress', 'service', 'services', 'daemonset', 'ingresses', 'namespace', 'daemonsets', 'deployment', 'namespaces', 'replicaset', 'deployments', 'replicasets', 'statefulset', 'statefulsets'}))

def _matches_prefix(tokens, prefix):
    return tuple(tokens[:len(prefix)]) == prefix


def _extract_subcommand_tokens(command):
    _var_var_1 = tokenize_command(command)
    if not _var_var_1:
        return ('', [])
    _var_var_2 = 0
    if _var_var_2 < len(_var_var_1):
        if _is_env_assignment(_var_var_1[_var_var_2]):
            _var_var_2 += 1
            if _var_var_2 < len(_var_var_1):
                # UNKNOWN OPCODE: POP_JUMP_BACKWARD_IF_TRUE 45 (to 184)  (offset 272)
    if _var_var_2 >= len(_var_var_1):
        return ('', [])
    _var_var_3 = _var_var_1[_var_var_2].lower()
    for _var_var_4 in filter_flags(_var_var_1[_var_var_2 + 1:]):
        return (_var_var_3, _var_var_4)


def _is_safe_kubectl_medium_command(tokens):
    if not tokens:
        return False
    if tokens[0] in frozenset({'get', 'describe'}):
        if len(tokens) >= 2:
            _var_var_7 = tokens[1].split('/', 1)[0]
            return _var_var_7 in BALANCED_AUTO_ALLOW_KUBECTL_RESOURCES
    _var_var_6 = ['kubectl', *tokens]
    return list(BALANCED_AUTO_ALLOW_SIGNATURES())


def should_auto_allow_balanced_medium(command):
    if not (_var_var_3 and _var_var_1):
        return False
    else:
        if _var_var_3 == 'kubectl':
            return _is_safe_kubectl_medium_command(_var_var_1)
        _var_var_6 = [_var_var_3, *_var_var_1]
    return list(BALANCED_AUTO_ALLOW_SIGNATURES())