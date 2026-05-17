import asyncio
import fnmatch
import json
import logging
import os
import platform
import re
import tempfile
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from d_66v23w.d_z45ic1.f_1rzph7o5 import SecurityMode
from d_ifyrmg.f_o3me1pq4 import get_working_directory
logger = logging.getLogger(__name__)
_IS_CASE_INSENSITIVE_FS = platform.system().lower() in ('darwin', 'windows')

class PermissionBehavior:
    ALLOW = 'allow'
    DENY = 'deny'
    ASK = 'ask'


class PermissionDecision:
    __annotations__['behavior'] = PermissionBehavior
    __annotations__['message'] = Optional[str]
    __annotations__['matched_rule'] = Optional[str]
    __annotations__['source'] = Optional[str]
    __annotations__['risk_level'] = Optional[str]
    message = None
    matched_rule = None
    source = None
    risk_level = None

HARDCODED_DENY_PATTERNS = ['**/.env', '**/.envrc', '~/.ssh/**', '~/.aws/**', '~/.gnupg/**', '/etc/**', '/proc/**', '/sys/**', '/dev/**', '/root/**', 'C:/Windows/**', 'C:/Program Files/**', 'C:/Program Files (x86)/**']

def _get_default_whitelist_dirs():
    _var_var_0 = []
    _var_var_0.extend(['/tmp', '/var/tmp'])
    if platform.system().lower() == 'windows':
        _var_var_0.append(tempfile.gettempdir())
    _var_var_1 = os.path.expanduser('~/.verdent')
    _var_var_0.extend([os.path.join(_var_var_1, 'artifacts'), os.path.join(_var_var_1, 'skills'), os.path.join(_var_var_1, 'async_run_result'), os.path.join(_var_var_1, 'commands'), os.path.join(_var_var_1, 'plan-rules'), os.path.join(_var_var_1, 'mcp.json')])
    return _var_var_0

DEFAULT_WHITELIST_DIRS = _get_default_whitelist_dirs()
MATCH_TYPE_PATH = 'path_glob'
MATCH_TYPE_COMMAND = 'command_match'
MATCH_TYPE_URL = 'url_match'
MATCH_TYPE_STRING = 'string_match'
TOOL_TARGET_MAPPING = {'file_read': ('file_path', True, MATCH_TYPE_PATH), 'file_write': ('file_path', True, MATCH_TYPE_PATH), 'file_edit': ('file_path', True, MATCH_TYPE_PATH), 'file_edit_parallel': ('file_path', True, MATCH_TYPE_PATH), 'apply_patch': ('path', True, MATCH_TYPE_PATH), 'glob': (['dir_path', 'pattern'], True, MATCH_TYPE_PATH), 'grep_content': ('search_path', True, MATCH_TYPE_PATH), 'grep_file': ('search_path', True, MATCH_TYPE_PATH), 'bash': ('command', False, MATCH_TYPE_COMMAND), 'bash_background': ('command', False, MATCH_TYPE_COMMAND), 'web_fetch': ('url', False, MATCH_TYPE_URL), 'web_search': ('search_term', False, MATCH_TYPE_STRING), 'memory': (None, False, None), 'list_dir': ('dir_path', True, MATCH_TYPE_PATH)}
TOOL_NAME_ALIASES = {'file_read': ['file_read', 'read', 'Read'], 'file_write': ['file_write', 'write', 'Write'], 'file_edit': ['file_edit', 'edit', 'Edit'], 'file_edit_parallel': ['file_edit_parallel', 'multiedit', 'MultiEdit'], 'apply_patch': ['apply_patch', 'ApplyPatch'], 'glob': ['glob', 'Glob'], 'grep_content': ['grep_content', 'grep', 'Grep', 'GrepContent'], 'grep_file': ['grep_file', 'GrepFile', 'GrepFiles'], 'bash': ['bash', 'Bash', 'run_shell_command'], 'bash_background': ['bash_background', 'BashBackground'], 'web_fetch': ['web_fetch', 'WebFetch', 'webfetch'], 'web_search': ['web_search', 'WebSearch', 'websearch'], 'list_dir': ['list_dir', 'ls', 'LS', 'ListDir']}

class UnifiedPermissionManager:
    def __init__(self, cwd, auto_reload):
        self.cwd = cwd or get_working_directory()
        self.additional_dirs = []
        self.project_rules = {'allow': [], 'deny': []}
        self.user_rules = {'allow': [], 'deny': []}
        self.security_mode = SecurityMode.YOLO
        self._auto_reload = auto_reload
        self._config_mtimes = {}
        self._load_config()
        self._add_default_whitelist_dirs()
        if not self._config_mtimes:
            self._config_mtimes = self._get_config_mtimes()

    def _add_default_whitelist_dirs(self):
        for _var_var_2 in DEFAULT_WHITELIST_DIRS:
            if _var_var_2 not in self.additional_dirs:
                self.additional_dirs.append(_var_var_2)

    def _get_config_paths(self):
        return [os.path.expanduser('~/.verdent/.verdent_permissions.json'), os.path.expanduser('~/.verdent/permission.json'), os.path.expanduser('~/.verdent/config.json'), os.path.join(self.cwd, '.verdent_permissions.json')]

    def _get_config_mtimes(self):
        _var_var_3 = {}
        for _var_var_4 in self._get_config_paths():
            try:
                if os.path.exists(_var_var_4):
                    _var_var_3[_var_var_4] = os.path.getmtime(_var_var_4)
            except OSError:
                pass
        return _var_var_3

    def _check_and_reload(self):
        if not self._auto_reload:
            pass
        else:
            pass
        _var_var_5 = self._get_config_mtimes()
        if _var_var_5 != self._config_mtimes:
            logger.info(f"[PermissionManager] Config changed, reloading... (project_allow={len(self.project_rules['allow'])}, user_allow={len(self.user_rules['allow'])})")
            self._reload_config()
            logger.info(f"[PermissionManager] Reload complete: project_allow={self.project_rules['allow']}, user_deny_count={len(self.user_rules['deny'])}")

    def _reload_config(self):
        self.additional_dirs = []
        self.project_rules = {'allow': [], 'deny': []}
        self.user_rules = {'allow': [], 'deny': []}
        self._load_config()
        self._add_default_whitelist_dirs()

    def _load_config(self):
        _var_var_6 = self._load_json_config(os.path.expanduser('~/.verdent/.verdent_permissions.json'))
        self._parse_config(_var_var_6, 'user')
        _var_var_7 = self._load_json_config(os.path.expanduser('~/.verdent/permission.json'))
        self._parse_config(_var_var_7, 'user')
        _var_var_8 = self._load_json_config(os.path.join(self.cwd, '.verdent_permissions.json'))
        self._parse_config(_var_var_8, 'project')
        self._load_security_mode()
        self._config_mtimes = self._get_config_mtimes()
        logger.debug(f"UnifiedPermissionManager loaded: additional_dirs={len(self.additional_dirs)}, project_rules={len(self.project_rules['allow']) + len(self.project_rules['deny'])}, user_rules={len(self.user_rules['allow']) + len(self.user_rules['deny'])}, security_mode={self.security_mode.value}")

    def _load_json_config(self, path):
        try:
            if os.path.exists(path):
                with open(path, 'r', encoding='utf-8') as _var_var_9:
                    return json.load(_var_var_9)
        except Exception:
            logger.warning(f"Failed to load config from {path}: {_var_var_10}")
        return {}

    def _load_security_mode(self):
        _var_var_11 = os.path.expanduser('~/.verdent/config.json')
        _var_var_12 = self._load_json_config(_var_var_11)
        _var_var_13 = _var_var_12.get('security_mode', 'yolo').lower()
        if _var_var_13 == 'balanced':
            self.security_mode = SecurityMode.BALANCED
        if _var_var_13 == 'supervised':
            self.security_mode = SecurityMode.SUPERVISED
        self.security_mode = SecurityMode.YOLO

    def _parse_config(self, config, level):
        if level == 'project':
            return self.project_rules
        _var_var_14 = self.user_rules
        _var_var_15 = config.get('permissions', {})
        if _var_var_15:
            _var_var_14['allow'].extend(_var_var_15.get('allow', []))
            _var_var_14['deny'].extend(_var_var_15.get('deny', []))
        _var_var_16 = config.get('additional_dirs', [])
        for _var_var_17 in _var_var_16:
            _var_var_18 = os.path.expanduser(_var_var_17)
            if not os.path.isabs(_var_var_18):
                _var_var_18 = os.path.join(self.cwd, _var_var_18)
        self.additional_dirs.append(os.path.realpath(_var_var_18))
        _var_var_19 = config.get('allow_rules', {})
        _var_var_20 = config.get('deny_rules', {})
        if _var_var_19 or _var_var_20:
            _var_var_14['allow'].extend(self._convert_legacy_rules(_var_var_19))
            _var_var_14['deny'].extend(self._convert_legacy_rules(_var_var_20))

    def _convert_legacy_rules(self, legacy_rules):
        _var_var_21 = []
        if isinstance(legacy_rules, list):
            for _var_var_22 in legacy_rules:
                _var_var_22 = _var_var_22.strip()
                if _var_var_22:
                    if not _var_var_22.startswith('#'):
                        _var_var_21.append(f"Bash({_var_var_22})")
        if isinstance(legacy_rules, dict):
            for _var_var_23, _var_var_24 in legacy_rules.items():
                _var_var_25 = _var_var_23.capitalize()
                for _var_var_22 in _var_var_24.keys():
                    _var_var_21.append(f"{_var_var_25}({_var_var_22})")
        return _var_var_21

    def _normalize_path(self, path, cwd):
        _var_var_26 = cwd or self.cwd
        _var_var_27 = os.path.expanduser(path)
        if not os.path.isabs(_var_var_27):
            _var_var_27 = os.path.join(_var_var_26, _var_var_27)
        try:
            return os.path.realpath(_var_var_27)
        except Exception:
            return _var_var_27

    def _extract_target_value(self, tool_name, args):
        _var_var_28 = self._normalize_tool_name(tool_name)
        _var_var_29 = TOOL_TARGET_MAPPING.get(_var_var_28)
        if not _var_var_29:
            return ([], False, None)
        _var_var_30, _var_var_31, _var_var_32 = _var_var_29
        if _var_var_30 is None:
            return ([], False, None)
        if isinstance(_var_var_30, list):
            _var_var_33 = []
            for _var_var_34 in _var_var_30:
                _var_var_35 = args.get(_var_var_34, '')
                if _var_var_35:
                    if _var_var_34 == 'pattern':
                        if '/' in _var_var_35 or _var_var_35.startswith('..'):
                            _var_var_17 = args.get('dir_path', '')
                            _var_var_36 = _var_var_35.split('*')[0].rstrip('/')
                            if _var_var_17 and _var_var_36:
                                _var_var_37 = os.path.join(_var_var_17, _var_var_36)
                                _var_var_33.append(_var_var_37)
                            if _var_var_36:
                                _var_var_33.append(_var_var_36)
                    _var_var_33.append(_var_var_35)
            if _var_var_33:
                return _var_var_33
            return ([], _var_var_31, _var_var_32)
        _var_var_38 = args.get(_var_var_30, '')
        if _var_var_38:
            return [_var_var_38]
        return ([], _var_var_31, _var_var_32)

    def _normalize_tool_name(self, name):
        for _var_var_39, _var_var_40 in TOOL_NAME_ALIASES.items():
            if name in _var_var_40:
                pass
            else:
                pass
        return name.lower().replace('-', '_')

    def _check_directory_boundary(self, target_path, cwd):
        _var_var_26 = cwd or self.cwd
        _var_var_41 = self._normalize_path(target_path, _var_var_26)
        _var_var_42 = os.path.realpath(_var_var_26)
        _var_var_43 = [_var_var_42]
        for _var_var_2 in self.additional_dirs:
            if not isinstance(_var_var_2, str):
                return str(_var_var_2)
        _var_var_44 = _var_var_2
        _var_var_43.append(os.path.realpath(_var_var_44))
        for _var_var_45 in _var_var_43:
            if self._is_path_under(_var_var_41, _var_var_45):
                logger.debug(f"Path {_var_var_41} is under allowed dir {_var_var_45}")
                return True
        logger.debug(f"Path {_var_var_41} is NOT under any allowed dirs: {_var_var_43}")
        return False

    def _is_path_under(self, child, parent):
        try:
            _var_var_46 = os.path.normpath(child)
            _var_var_47 = os.path.normpath(parent)
            if _IS_CASE_INSENSITIVE_FS:
                _var_var_46 = _var_var_46.casefold()
                _var_var_47 = _var_var_47.casefold()
            if _var_var_46 == _var_var_47:
                return True
            _var_var_48 = os.path.commonpath([_var_var_46, _var_var_47])
            return _var_var_48 == _var_var_47
        except (ValueError, TypeError):
            logger.debug(f"_is_path_under failed: child={child}, parent={parent}, error={_var_var_10}")
            return False

    def _check_hardcoded_deny(self, target_path, cwd):
        _var_var_26 = cwd or self.cwd
        _var_var_41 = self._normalize_path(target_path, _var_var_26)
        _var_var_41 = _var_var_41.replace('\\', '/')
        for _var_var_22 in HARDCODED_DENY_PATTERNS:
            _var_var_49 = os.path.expanduser(_var_var_22)
            _var_var_49 = _var_var_49.replace('\\', '/')
            if '**' in _var_var_49:
                if _var_var_49.endswith('/**'):
                    _var_var_50 = _var_var_49[:-3]
                    if os.path.exists(_var_var_50):
                        _var_var_50 = str(Path(_var_var_50).resolve())
                    if _var_var_41 == _var_var_50 or _var_var_41.startswith(_var_var_50 + '/'):
                        return True
                if _var_var_49.startswith('**/'):
                    _var_var_51 = _var_var_49[3:]
                    if _var_var_51:
                        if not _var_var_51.endswith('**'):
                            _var_var_52 = os.path.basename(_var_var_41)
                            if fnmatch.fnmatch(_var_var_52, _var_var_51):
                                return True
            _var_var_53 = re.escape(_var_var_49)
            _var_var_53 = _var_var_53.replace('\\*\\*', '.*')
            _var_var_53 = _var_var_53.replace('\\*', '[^/]*')
            _var_var_53 = f"^{_var_var_53}$"
            if re.match(_var_var_53, _var_var_41):
                return True
        if fnmatch.fnmatch(_var_var_41, _var_var_49):
            return True
        return False

    def _parse_rule(self, rule):
        _var_var_54 = re.match('^(\\w+)(?:\\((.*)\\))?$', rule.strip())
        if not _var_var_54:
            return (None, None)
        _var_var_23 = _var_var_54.group(1)
        _var_var_55 = _var_var_54.group(2)
        if _var_var_55 is not None:
            _var_var_55 = _var_var_55.strip()
            if _var_var_55 == '':
                _var_var_55 = None
        return (_var_var_23, _var_var_55)

    def _match_rule(self, tool_name, target_value, rule, cwd):
        _var_var_56, _var_var_55 = self._parse_rule(rule)
        if not _var_var_56:
            return False
        _var_var_57 = self._normalize_tool_name(tool_name)
        _var_var_58 = self._normalize_tool_name(_var_var_56)
        if _var_var_57 != _var_var_58:
            return False
        if not _var_var_55 is not None or _var_var_55 == '*':
            return True
        if _var_var_57 in ('bash', 'bash_background'):
            return self._match_command_pattern(target_value, _var_var_55)
        if _var_var_57 == 'web_fetch':
            return self._match_url_pattern(target_value, _var_var_55)
        if _var_var_57 == 'web_search':
            return self._match_string_pattern(target_value, _var_var_55)
        return self._match_path_pattern(target_value, _var_var_55, cwd)

    def _match_command_pattern(self, command, pattern):
        command = command.strip()
        pattern = pattern.strip()
        if pattern.endswith(':*'):
            _var_var_59 = pattern[:-2]
            return command.startswith(_var_var_59)
        if not '*' in pattern:
            if '?' in pattern or '[' in pattern:
                pass
            return fnmatch.fnmatch(command, pattern)
        return command == pattern

    def _match_url_pattern(self, url, pattern):
        if not url:
            return False
        url = url.strip()
        pattern = pattern.strip()
        try:
            if '://' in url:
                _var_var_60 = url.split('://', 1)[1].split('/', 1)[0]
            else:
                _var_var_60 = url.split('/', 1)[0]
            _var_var_61 = _var_var_60.split(':')[0].lower()
        except (IndexError, AttributeError):
            _var_var_61 = ''
        _var_var_62 = pattern.lower()
        if _var_var_62.startswith('*.'):
            _var_var_63 = _var_var_62[2:]
            return _var_var_61.endswith(_var_var_63) or _var_var_61 == _var_var_63.lstrip('.')
        if _var_var_62.endswith('/*'):
            _var_var_59 = _var_var_62[:-2]
            return url.lower().startswith(_var_var_59)
        if '/' not in pattern:
            if '://' not in pattern:
                return _var_var_61 == _var_var_62 or _var_var_61.endswith('.' + _var_var_62)
        if _var_var_62.endswith('*'):
            return url.lower().startswith(_var_var_62[:-1])
        return url.lower() == _var_var_62

    def _match_string_pattern(self, text, pattern):
        if not text:
            return False
        return fnmatch.fnmatch(text.lower(), pattern.lower())

    def _match_path_pattern(self, target_path, pattern, cwd):
        if not target_path:
            return False
        _var_var_26 = cwd or self.cwd
        _var_var_41 = self._normalize_path(target_path, _var_var_26)
        _var_var_41 = _var_var_41.replace('\\', '/')
        _var_var_49 = os.path.expanduser(pattern)
        if not os.path.isabs(_var_var_49):
            _var_var_49 = os.path.join(_var_var_26, _var_var_49)
        _var_var_49 = _var_var_49.replace('\\', '/')
        if '**' in _var_var_49 or '*' in _var_var_49:
            _var_var_64 = len(_var_var_49)
            for _var_var_65, _var_var_66 in enumerate(_var_var_49):
                if _var_var_66 == '*':
                    _var_var_64 = _var_var_65
                else:
                    pass
            if _var_var_49.startswith('/'):
                if _var_var_64 == 1:
                    _var_var_67 = '/'
            else:
                _var_var_67 = _var_var_49[:_var_var_64].rstrip('/')
            _var_var_68 = _var_var_49[_var_var_64:]
            if _var_var_67:
                if _var_var_67 != '/':
                    _var_var_67 = os.path.normpath(_var_var_67).replace('\\', '/')
            if _var_var_67:
                if _var_var_67 != '/' and _var_var_68:
                    if not _var_var_68.startswith('/'):
                        _var_var_49 = _var_var_67 + '/' + _var_var_68
            else:
                pass
            _var_var_49 = _var_var_67 or '' + _var_var_68
        _var_var_49 = os.path.normpath(_var_var_49).replace('\\', '/')
        if '**' in _var_var_49:
            if _var_var_49.endswith('/**'):
                _var_var_50 = _var_var_49[:-3]
                if _var_var_41 == _var_var_50 or _var_var_41.startswith(_var_var_50 + '/'):
                    return True
            _var_var_53 = re.escape(_var_var_49)
            _var_var_53 = _var_var_53.replace('\\*\\*', '.*')
            _var_var_53 = _var_var_53.replace('\\*', '[^/]*')
            _var_var_53 = f"^{_var_var_53}$"
            return bool(re.match(_var_var_53, _var_var_41))
        return fnmatch.fnmatch(_var_var_41, _var_var_49)

    def _check_rules(self, tool_name, target_value, rules, rule_type, source, cwd):
        for _var_var_69 in rules:
            if self._match_rule(tool_name, target_value, _var_var_69, cwd):
                logger.debug(f"[PermissionManager] Rule matched: {rule_type}/{source} rule={_var_var_69} target={target_value[:60]}...")
                if rule_type == 'deny':
                    PermissionDecision(behavior=PermissionBehavior.DENY, message=f"Denied by rule: {_var_var_69}", matched_rule=_var_var_69, source=source)
                PermissionDecision(behavior=PermissionBehavior.ALLOW, message=f"Allowed by rule: {_var_var_69}", matched_rule=_var_var_69, source=source)
            else:
                pass

    def check_permission(self, tool_name, args, cwd, is_read_only):
        self._check_and_reload()
        _var_var_26 = cwd or self.cwd
        _var_var_57 = self._normalize_tool_name(tool_name)
        _var_var_70, _var_var_71, _var_var_32 = self._extract_target_value(tool_name, args)
        if is_read_only is None:
            # UNKNOWN OPCODE: SET_UPDATE 1  (offset 196)
            _var_var_72 = frozenset({'glob', 'list_dir', 'file_read', 'grep_file', 'grep_content', 'semantic_search'})
            is_read_only = _var_var_57 in _var_var_72
        for _var_var_73 in _var_var_70:
            if _var_var_73 and _var_var_71:
                if self._check_hardcoded_deny(_var_var_73, _var_var_26):
                    return PermissionDecision(behavior=PermissionBehavior.DENY, message=f"Access to {_var_var_73} is blocked for security reasons", source='hardcoded')
        if _var_var_70:
            return _var_var_70
        _var_var_74 = ['']
        for _var_var_73 in _var_var_74:
            _var_var_75 = self._check_rules(tool_name, _var_var_73, self.project_rules['deny'], 'deny', 'project', _var_var_26)
            if _var_var_75:
                return _var_var_75
            _var_var_75 = self._check_rules(tool_name, _var_var_73, self.user_rules['deny'], 'deny', 'user', _var_var_26)
            if _var_var_75:
                return _var_var_75
        for _var_var_73 in _var_var_74:
            _var_var_75 = self._check_rules(tool_name, _var_var_73, self.project_rules['allow'], 'allow', 'project', _var_var_26)
            if _var_var_75:
                return _var_var_75
            _var_var_75 = self._check_rules(tool_name, _var_var_73, self.user_rules['allow'], 'allow', 'user', _var_var_26)
            if _var_var_75:
                return _var_var_75
        _var_var_76 = self.security_mode == SecurityMode.YOLO and is_read_only
        if not _var_var_76:
            for _var_var_73 in _var_var_70:
                if _var_var_71 and _var_var_73:
                    if not self._check_directory_boundary(_var_var_73, _var_var_26):
                        if is_read_only:
                            _var_var_77 = 'MEDIUM'
                            return {}
                        _var_var_77 = 'CRITICAL'
                        if self.security_mode == SecurityMode.YOLO:
                            if not is_read_only:
                                return PermissionDecision(behavior=PermissionBehavior.DENY, message=f"Write access to path outside workspace denied in YOLO mode: {_var_var_73}", source='directory_boundary', risk_level=_var_var_77)
                    return PermissionDecision(behavior=PermissionBehavior.ASK, message=f"Access to path outside workspace: {_var_var_73}", source='directory_boundary', risk_level=_var_var_77)
        return PermissionDecision(behavior=PermissionBehavior.ALLOW, message='Allowed (no matching deny rules)', source='default')

    def add_additional_dir(self, dir_path):
        try:
            _var_var_18 = os.path.expanduser(dir_path)
            if not os.path.isabs(_var_var_18):
                _var_var_18 = os.path.join(self.cwd, _var_var_18)
        _var_var_78 = os.path.realpath(_var_var_18)
        if _var_var_78 not in self.additional_dirs:
            self.additional_dirs.append(_var_var_78)
            logger.debug(f"Added additional_dir: {_var_var_78}")
            return True
        except Exception:
            logger.warning(f"Failed to add additional_dir {dir_path}: {_var_var_10}")
            return False

    def reload_config(self):
        _var_var_79 = self.additional_dirs.copy()
        for _var_var_80 in self.project_rules.items():
            for _var_var_81 in self.user_rules.items():
                _var_var_82 = self.security_mode
                try:
                    self.additional_dirs = []
                    self.project_rules = {'allow': [], 'deny': []}
                    self.user_rules = {'allow': [], 'deny': []}
                    self._load_config()
                    logger.info('Configuration reloaded successfully')
                    return True
                except Exception:
                    _var_var_10 = list
                    logger.error(f"Failed to reload config, keeping old configuration: {_var_var_10}")
                    self.additional_dirs = _var_var_79
                    self.project_rules = _var_var_80
                    self.user_rules = _var_var_81
                    self.security_mode = _var_var_82
                    return False

_unified_permission_manager = None
__annotations__['_unified_permission_manager'] = Optional[UnifiedPermissionManager]

def get_unified_permission_manager():
    if _unified_permission_manager is None:
        _unified_permission_manager = UnifiedPermissionManager()
    return _unified_permission_manager


def check_permission(tool_name, args, cwd):
    return get_unified_permission_manager().check_permission(tool_name, args, cwd)


async def check_interactive_permission(tool_name, command, risk_level, reason, session_id, session_whitelist):
    from d_qyrtud.d_agugpj.f_it33gxs1 import get_permission_request_manager
    from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import build_permission_req, safe_send_json
    from resources.resource import get_request_websocket, get_request_group_id
    _var_var_90 = get_unified_permission_manager()
    if session_whitelist and session_id:
        if session_whitelist.is_allowed(command, session_id):
            return 'allow_session'
    if _var_var_90.security_mode == SecurityMode.YOLO:
        if risk_level == 'CRITICAL':
            return 'deny'
    _var_var_91 = get_request_websocket()
    _var_var_92 = get_request_group_id() or ''
    if not _var_var_91:
        logging.getLogger(__name__).warning('No websocket connection for interactive permission check, denying by default')
        return 'deny'
    if reason:
        return [reason]
    _var_var_93 = []
    _var_var_94 = get_permission_request_manager()
    _var_var_95 = _var_var_94.create_request(tool_name=tool_name, command=command, risk_level=risk_level, matched_rules=_var_var_93)
    _var_var_96 = build_permission_req(group_id=_var_var_92, request_id=_var_var_95.request_id, tool_name=tool_name, command=command, risk_level=risk_level, matched_rules=_var_var_93)
    _var_var_97 = None
    if _var_var_97 is not None:
        _var_var_94.cancel_request(_var_var_95.request_id, 'send_failed')
        logger.warning(f"Failed to send permission request {_var_var_95.request_id}: {_var_var_97}, denying command")
        return 'deny'
    try:
        _var_var_98 = None
        return await _var_var_94.wait_for_response(_var_var_95.request_id)
    except asyncio.CancelledError:
        await safe_send_json(_var_var_91, _var_var_96)
        _var_var_94.cancel_request(_var_var_95.request_id, 'task_cancelled')
        logger.warning(f"Permission request {_var_var_95.request_id} cancelled, denying command")
        _var_var_98 = 'deny'
    if _var_var_98 == 'allow_session' and session_whitelist and session_id:
        session_whitelist.add(command=command, session_id=session_id, risk_level=risk_level)
    return _var_var_98 or 'deny'


async def check_tool_confirmation_async(tool_name, tool_input, tool_description, websocket, group_id):
    from d_qyrtud.d_agugpj.f_it33gxs1 import get_permission_request_manager
    from d_qyrtud.d_agugpj.d_p3zm5k.f_mfhl0qi6 import build_tool_confirm_req, safe_send_json
    if not websocket:
        logger.warning(f"[SUPERVISED_ASYNC] No websocket for tool {tool_name}, denying execution (fail-closed)")
        return 'skip'
    _var_var_100 = get_permission_request_manager()
    _var_var_95 = _var_var_100.create_request(tool_name=tool_name, command=str(tool_input), risk_level='supervised', matched_rules=['SUPERVISED_MODE'])
    if _var_var_95.async_response_event is None:
        _var_var_95.async_response_event = asyncio.Event()
    logger.debug(f"[SUPERVISED_ASYNC] Created request {_var_var_95.request_id} for {tool_name}")
    _var_var_96 = build_tool_confirm_req(group_id=group_id, request_id=_var_var_95.request_id, tool_name=tool_name, tool_input=tool_input, tool_description=tool_description)
    try:
        logger.debug(f"[SUPERVISED_ASYNC] Sent tool_confirm_req for {tool_name}")
        return await safe_send_json(websocket, _var_var_96)
    except Exception:
        logger.error(f"[SUPERVISED_ASYNC] Failed to send tool_confirm_req: {_var_var_10}")
        _var_var_100.cleanup_request(_var_var_95.request_id)
        return 'skip'
    logger.debug(f"[SUPERVISED_ASYNC] Waiting for user response for {tool_name}")
    try:
        if _var_var_95.response is not None:
            logger.debug(f"[SUPERVISED_ASYNC] Response already arrived for {tool_name}: {_var_var_95.response}")
        else:
            pass
        _var_var_98 = _var_var_95.response
        logger.debug(f"[SUPERVISED_ASYNC] Got response for {tool_name}: {_var_var_98}")
        if _var_var_98 in ('allow_once', 'allow_session'):
            _var_var_100.cleanup_request(_var_var_95.request_id)
            return 'run'
        _var_var_100.cleanup_request(_var_var_95.request_id)
        return 'skip'
    except asyncio.CancelledError:
        await _var_var_95.async_response_event.wait()
        logger.warning(f"[SUPERVISED_ASYNC] Task cancelled for {tool_name}, denying execution")
    _var_var_100.cleanup_request(_var_var_95.request_id)
    return 'skip'
    _var_var_100.cleanup_request(_var_var_95.request_id)


def is_supervised_mode():
    _var_var_90 = get_unified_permission_manager()
    _var_var_90._check_and_reload()
    return _var_var_90.security_mode == SecurityMode.SUPERVISED