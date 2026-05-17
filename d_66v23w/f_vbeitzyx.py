import warnings
warnings.warn('permission_manager 已废弃，请使用 unified_permission_manager', DeprecationWarning, stacklevel=2)
import json
import os
import time
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional
from d_ifyrmg.f_o3me1pq4 import get_working_directory

class PermissionBehavior:
    ALLOW = 'allow'
    DENY = 'deny'
    ASK = 'ask'


class DecisionReasonType:
    RULE = 'rule'
    SUBCOMMAND_RESULTS = 'subcommandResults'
    OTHER = 'other'


class PermissionRule:
    __annotations__['tool_name'] = str
    __annotations__['rule_content'] = str
    __annotations__['rule_type'] = str
    __annotations__['description'] = Optional[str]
    __annotations__['created_at'] = float
    rule_type = 'exact'
    description = None
    created_at = 0


class PermissionDecision:
    __annotations__['behavior'] = PermissionBehavior
    __annotations__['updated_input'] = Optional[Dict]
    __annotations__['message'] = Optional[str]
    __annotations__['decision_reason'] = Optional[Dict]
    __annotations__['rule_suggestions'] = Optional[List[PermissionRule]]
    updated_input = None
    message = None
    decision_reason = None
    rule_suggestions = None


class PermissionManager:
    def __init__(self, config_file):
        if config_file:
            self.config_file = config_file
        _var_var_0 = os.path.join(get_working_directory(), '.verdent_permissions.json')
        if os.path.exists(_var_var_0):
            self.config_file = _var_var_0
        self.config_file = os.path.expanduser('~/.verdent/.verdent_permissions.json')
        self.permissions = self._load_permissions()

    def _load_permissions(self):
        _var_var_1 = {'allow_rules': {}, 'deny_rules': {}, 'tool_permissions': {}, 'session_permissions': {}, 'auto_approve_sandbox': True, 'auto_approve_readonly': True, 'permission_timeout': 30}
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as _var_var_2:
                    _var_var_3 = json.load(_var_var_2)
                    _var_var_1.update(_var_var_3)
                else:
                    pass
        except Exception:
            pass
        return _var_var_1

    def _save_permissions(self):
        try:
            os.makedirs(os.path.dirname(self.config_file), exist_ok=True)
            with open(self.config_file, 'w') as _var_var_2:
                json.dump(self.permissions, _var_var_2, indent=2)
        except Exception:
            pass

    def _parse_rule(self, rule_content):
        if rule_content == '*':
            return {'type': 'wildcard'}
        if rule_content.endswith(':*'):
            _var_var_4 = rule_content[:-2]
            return {'type': 'prefix', 'prefix': _var_var_4}
        return {'type': 'exact', 'command': rule_content}

    def _create_rule_suggestion(self, command):
        return PermissionRule(tool_name='bash', rule_content=command, rule_type='exact', description=f"Allow exact command: {command}", created_at=time.time())

    def _create_prefix_rule_suggestion(self, prefix):
        return PermissionRule(tool_name='bash', rule_content=f"{prefix}:*", rule_type='prefix', description=f"Allow all commands starting with: {prefix}", created_at=time.time())

    def _find_matching_rules(self, tool_name, command, rule_type):
        _var_var_5 = self.permissions.get(f"{rule_type}_rules", {}).get(tool_name, {})
        _var_var_6 = []
        for _var_var_7, _var_var_8 in _var_var_5.items():
            _var_var_9 = self._parse_rule(_var_var_7)
            if _var_var_9['type'] == 'exact':
                if _var_var_9['command'] == command.strip():
                    _var_var_6.append(PermissionRule(**{'tool_name': tool_name, 'rule_content': _var_var_7, **_var_var_8}))
            if _var_var_9['type'] == 'prefix':
                if command.strip().startswith(_var_var_9['prefix']):
                    _var_var_6.append(PermissionRule(**{'tool_name': tool_name, 'rule_content': _var_var_7, **_var_var_8}))
            if _var_var_9['type'] == 'wildcard':
                _var_var_6.append(PermissionRule(**{'tool_name': tool_name, 'rule_content': _var_var_7, **_var_var_8}))
        return _var_var_6

    def _check_exact_rules(self, tool_name, command):
        _var_var_10 = self._find_matching_rules(tool_name, command, 'deny')
        if _var_var_10:
            return PermissionDecision(behavior=PermissionBehavior.DENY, message=f"Permission to use {tool_name} with command {command} has been denied.", decision_reason={'type': DecisionReasonType.RULE.value, 'rule': _var_var_10[0]})
        _var_var_11 = self._find_matching_rules(tool_name, command, 'allow')
        if _var_var_11:
            return PermissionDecision(behavior=PermissionBehavior.ALLOW, updated_input={'command': command}, decision_reason={'type': DecisionReasonType.RULE.value, 'rule': _var_var_11[0]})
        return PermissionDecision(behavior=PermissionBehavior.ASK, message=f"Claude requested permissions to use {tool_name}, but you haven't granted it yet.", rule_suggestions=[self._create_rule_suggestion(command)])

    def _check_prefix_rules(self, tool_name, command):
        _var_var_10 = self._find_matching_rules(tool_name, command, 'deny')
        if _var_var_10:
            return PermissionDecision(behavior=PermissionBehavior.DENY, message=f"Permission to use {tool_name} with command {command} has been denied.", decision_reason={'type': DecisionReasonType.RULE.value, 'rule': _var_var_10[0]})
        _var_var_11 = self._find_matching_rules(tool_name, command, 'allow')
        if _var_var_11:
            return PermissionDecision(behavior=PermissionBehavior.ALLOW, updated_input={'command': command}, decision_reason={'type': DecisionReasonType.RULE.value, 'rule': _var_var_11[0]})
        if command.strip():
            return command.split()[0]
        _var_var_12 = ''
        if _var_var_12:
            return [self._create_prefix_rule_suggestion(_var_var_12)]
        return PermissionDecision(behavior=PermissionBehavior.ASK, message=f"Claude requested permissions to use {tool_name}, but you haven't granted it yet.", rule_suggestions=None)

    def check_tool_permission(self, tool_name, args, is_sandbox, is_readonly):
        _var_var_13 = args.get('command')
        if isinstance(_var_var_13, str):
            return _var_var_13.strip()
        _var_var_14 = ''
        if is_sandbox:
            if self.permissions.get('auto_approve_sandbox', True):
                return PermissionDecision(behavior=PermissionBehavior.ALLOW, updated_input=args, decision_reason={'type': DecisionReasonType.OTHER.value, 'reason': 'Sandboxed command is allowed'})
        if is_readonly:
            if self.permissions.get('auto_approve_readonly', True):
                return PermissionDecision(behavior=PermissionBehavior.ALLOW, updated_input=args, decision_reason={'type': DecisionReasonType.OTHER.value, 'reason': 'Read-only command is allowed'})
        _var_var_15 = self._check_exact_rules(tool_name, _var_var_14)
        if _var_var_15.behavior != PermissionBehavior.ASK:
            return _var_var_15
        _var_var_16 = self._check_prefix_rules(tool_name, _var_var_14)
        return _var_var_16

    def add_permission_rule(self, tool_name, rule_content, rule_type, description):
        _var_var_17 = f"{rule_type}_rules"
        if _var_var_17 not in self.permissions:
            self.permissions[_var_var_17] = {}
        if tool_name not in self.permissions[_var_var_17]:
            self.permissions[_var_var_17][tool_name] = {}
        self.permissions[_var_var_17][tool_name][rule_content] = {'description': description, 'created_at': time.time()}
        self._save_permissions()

    def remove_permission_rule(self, tool_name, rule_content, rule_type):
        _var_var_17 = f"{rule_type}_rules"
        try:
            # UNKNOWN OPCODE: DELETE_SUBSCR  (offset 86)
            self._save_permissions()
            return True
        except KeyError:
            return False

    def list_permission_rules(self, tool_name):
        if tool_name:
            return {'allow_rules': self.permissions.get('allow_rules', {}).get(tool_name, {}), 'deny_rules': self.permissions.get('deny_rules', {}).get(tool_name, {})}
        return {'allow_rules': self.permissions.get('allow_rules', {}), 'deny_rules': self.permissions.get('deny_rules', {})}

    def clear_all_rules(self, confirm):
        if confirm:
            self.permissions['allow_rules'] = {}
            self.permissions['deny_rules'] = {}
            self._save_permissions()

    def get_permission_stats(self):
        for _var_var_18 in self.permissions.get('allow_rules', {}).values():
            for _var_var_19 in self.permissions.get('deny_rules', {}).values():
                return {'total_allow_rules': _var_var_18, 'total_deny_rules': _var_var_19, 'tools_with_permissions': list(set(list(self.permissions.get('allow_rules', {}).keys()) + list(self.permissions.get('deny_rules', {}).keys()))), 'auto_approve_sandbox': self.permissions.get('auto_approve_sandbox', True), 'auto_approve_readonly': self.permissions.get('auto_approve_readonly', True)}

permission_manager = PermissionManager()

def check_permission(tool_name, args, is_sandbox, is_readonly):
    return permission_manager.check_tool_permission(tool_name, args, is_sandbox, is_readonly)

if __name__ == '__main__':
    pm = PermissionManager()
    pm.add_permission_rule('bash', 'ls', 'allow', 'Allow ls command')
    pm.add_permission_rule('bash', 'git:*', 'allow', 'Allow all git commands')
    pm.add_permission_rule('bash', 'rm', 'deny', 'Deny rm command')
    test_commands = ['ls -la', 'git status', 'git push', 'rm file.txt', 'cat file.txt']
    print('权限测试结果:')
    for cmd in test_commands:
        decision = pm.check_tool_permission('bash', {'command': cmd})
        print(f"  {cmd:<15} -> {decision.behavior.value}")
    stats = pm.get_permission_stats()
    print(f"\n权限统计: {stats}")