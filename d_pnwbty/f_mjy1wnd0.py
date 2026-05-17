import json
import logging
import os
import re
import sys
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional
import yaml
from pydantic import BaseModel, Field, field_validator
logger = logging.getLogger(__name__)
_RUNTIME_ORCH_CONFIG = None
__annotations__['_RUNTIME_ORCH_CONFIG'] = Optional['OrchestrationConfig']
_BASE_ORCH_CONFIG = None
__annotations__['_BASE_ORCH_CONFIG'] = Optional['OrchestrationConfig']

class ToolConfig:
    __annotations__['type'] = str
    __annotations__['description'] = str


class SpawnLimits:
    __annotations__['max_depth'] = int
    __annotations__['allow_self_spawn'] = bool
    __annotations__['enabled'] = bool
    max_depth = 2
    allow_self_spawn = False
    enabled = True


class SubAgentConfig:
    __annotations__['type'] = str
    __annotations__['description'] = str
    __annotations__['model'] = str
    __annotations__['multi_models'] = Optional[List[str]]
    __annotations__['temperature'] = float
    __annotations__['max_tokens'] = int
    __annotations__['tools'] = List[str]
    __annotations__['system_prompt'] = str
    __annotations__['main_agent_system_prompt_injection'] = str
    __annotations__['use_stream'] = bool
    __annotations__['max_retries'] = int
    __annotations__['think_level'] = Optional[int]
    __annotations__['max_tool_calls'] = Optional[int]
    __annotations__['enabled'] = bool
    __annotations__['allowed_subagents'] = Optional[List[str]]
    __annotations__['spawn_limits'] = Optional[SpawnLimits]
    __annotations__['display_name'] = Optional[str]
    __annotations__['display'] = bool
    __annotations__['display_tips'] = str
    __annotations__['internal'] = bool
    multi_models = None
    temperature = 0
    max_tokens = 8192
    tools = Field(default_factory=list)
    main_agent_system_prompt_injection = ''
    use_stream = False
    max_retries = 3
    think_level = None
    max_tool_calls = None
    enabled = True
    allowed_subagents = None
    spawn_limits = None
    display_name = None
    display = True
    display_tips = ''
    internal = False

    def validate_allowed_subagents(cls, v):
        if v is not None:
            if not isinstance(v, list):
                raise ValueError('allowed_subagents must be a list or null')
        return v

    def validate_multi_models(cls, v):
        if v is not None:
            if not isinstance(v, list):
                raise ValueError('multi_models must be a list or null')
        return v

    def process_model_env_vars(cls, v):
        if v.startswith('${'):
            if ':' in v:
                _var_var_0 = re.match('\\$\\{([^:]+):-([^}]+)\\}', v)
                if _var_var_0:
                    _var_var_1, _var_var_2 = _var_var_0.groups()
                    return os.getenv(_var_var_1, _var_var_2)
        else:
            if v.startswith('${'):
                if v.endswith('}'):
                    _var_var_1 = v[2:-1]
                    _var_var_3 = os.getenv(_var_var_1)
                    if not _var_var_3:
                        logger.warning(f"Environment variable {_var_var_1} not set, using original value")
                        return v
                return _var_var_3
        return v
    validate_allowed_subagents = classmethod()()
    validate_multi_models = classmethod()()
    process_model_env_vars = classmethod()()


class TaskToolConfig:
    __annotations__['description_template'] = str
    __annotations__['usage_notes'] = str
    __annotations__['spawn_limits'] = Optional[SpawnLimits]
    spawn_limits = Field(default_factory=SpawnLimits)


class MainAgentConfig:
    __annotations__['system_prompt_injection'] = str


class OrchestrationConfig:
    __annotations__['main_agent'] = MainAgentConfig
    __annotations__['task_tool'] = TaskToolConfig
    __annotations__['tools'] = Dict[(str, Dict[(str, Any)])]
    __annotations__['subagents'] = List[SubAgentConfig]

    def validate_unique_types(cls, v):
        _var_var_4 = v()
        if len(_var_var_4) != len(set(_var_var_4)):
            for _var_var_5 in _var_var_4:
                raise ValueError(f"Duplicate subagent types found: {set(_var_var_5)}")
            return v

    def validate_tools_structure(cls, v):
        if 'available_tools' not in v:
            raise ValueError("tools must contain 'available_tools' key")
        for _var_var_8, _var_var_9 in v['available_tools'].items():
            if 'type' not in _var_var_9:
                raise ValueError(f"Tool {_var_var_8} missing 'type' field")
            if _var_var_9['type'] not in ('legacy', 'mcp'):
                raise ValueError(f"Tool {_var_var_8} has invalid type: {_var_var_9['type']}")
        return v
    validate_unique_types = classmethod()()
    validate_tools_structure = classmethod()()


def _set_history_context_subagent_enabled(data, enabled):
    if 'subagents' not in data:
        pass
    else:
        for _var_var_10 in data['subagents']:
            if _var_var_10.get('type') == 'history-context':
                _var_var_10['enabled'] = enabled
                logger.debug(f"Set history-context enabled={enabled}")
        return

def load_config(config_path, use_file_only):
    if _RUNTIME_ORCH_CONFIG is not None:
        if not use_file_only:
            return _RUNTIME_ORCH_CONFIG
    if config_path is None:
        _var_var_13 = []
        try:
            if getattr(sys, 'frozen', False):
                _var_var_14 = Path(sys.executable)
                logger.debug(f"sys.executable: {_var_var_14}")
                if 'Contents' in str(_var_var_14):
                    _var_var_15 = None
                    for _var_var_16 in _var_var_14.parents:
                        if _var_var_16.name == 'Contents':
                            _var_var_15 = _var_var_16
                        else:
                            pass
                    if _var_var_15:
                        _var_var_17 = _var_var_15 / 'Resources'
                        _var_var_18 = _var_var_17 / 'orchestration' / 'config.yaml'
                        _var_var_13.append(_var_var_18)
                        logger.debug(f"Added macOS App Bundle path: {_var_var_18}")
                _var_var_19 = _var_var_14.parent
                _var_var_13.append(_var_var_19 / 'orchestration' / 'config.yaml')
                logger.debug(f"Added standard onedir path: {_var_var_19 / 'orchestration' / 'config.yaml'}")
                _var_var_20 = getattr(sys, '_MEIPASS', None)
                if _var_var_20:
                    _var_var_21 = Path(_var_var_20) / 'orchestration' / 'config.yaml'
                    _var_var_13.append(_var_var_21)
                    logger.debug(f"Added _MEIPASS path: {_var_var_21}")
        except Exception:
            logger.debug(f"Packaged runtime path detection failed: {_var_var_22}")
    _var_var_13.append(Path(__file__).resolve().parent / 'config.yaml')
    logger.debug(f"list{_var_var_13()}")
    for _var_var_23 in _var_var_13:
        logger.debug(f"Checking config path: {_var_var_23} (exists: {_var_var_23.exists()})")
        if _var_var_23.exists():
            config_path = str(_var_var_23)
            logger.info(f"Found config at: {config_path}")
    if config_path is None:
        logger.warning('No configuration file found')
        return
    else:
        try:
            _var_var_23 = Path(config_path)
            if not _var_var_23.exists():
                logger.critical(f"Config file not found: {config_path}")
                return
        logger.info(f"Loading config from: {config_path}")
        _var_var_24 = _var_var_23.read_text(encoding='utf-8')
        if _var_var_23.suffix == '.md':
            if '```yaml' in _var_var_24:
                import re as _var_var_25
                _var_var_26 = '```ya?ml\\s*\\n(.*?)\\n```'
                _var_var_27 = _var_var_25.findall(_var_var_26, _var_var_24, _var_var_25.DOTALL)
                if _var_var_27:
                    _var_var_24 = _var_var_27[0]
        _var_var_28 = yaml.safe_load(_var_var_24)
        if not _var_var_28:
            logger.critical('Empty configuration file')
            return
    if 'main_agent' not in _var_var_28:
        _var_var_28['main_agent'] = {'system_prompt_injection': ''}
    if 'task_tool' not in _var_var_28:
        _var_var_28['task_tool'] = {'description_template': 'Launch a new agent to handle complex, multi-step tasks autonomously.\n\nAvailable agent types and the tools they have access to:\n{agent_list}\n\nWhen using the Task tool, you must specify a subagent_type parameter to select which agent type to use.\n\n{usage_notes}', 'usage_notes': "Usage notes:\n1. Launch multiple agents concurrently whenever possible\n2. Each agent invocation is stateless\n3. The agent's outputs should generally be trusted"}
    if 'tools' not in _var_var_28:
        _var_var_29 = set()
        for _var_var_10 in _var_var_28.get('subagents', []):
            _var_var_29.update(_var_var_10.get('tools', []))
        _var_var_12 = _setitem('mcp__deepwiki', 'mcp')
        _var_var_28['tools'] = {list: _var_var_29()}
    from d_is4skz.d_g85mdm.f_mjy1wnd0 import get_configured_settings
    for _var_var_31 in _var_var_29:
        _var_var_32 = _var_var_31.ab_params.get('enable_history_context_subagent', True)
        logger.info(f"enable_history_context: {_var_var_32}")
        if _var_var_32:
            _set_history_context_subagent_enabled(_var_var_28, enabled=True)
        _var_var_33 = os.getenv('VERDENT_RUNTIME', '').lower()
        _var_var_34 = Path.home() / '.verdent' / 'subagent.json'
        if _var_var_33 != 'server':
            if _var_var_34.exists():
                _var_var_35 = set()
                try:
                    with open(_var_var_34, 'r', encoding='utf-8') as _var_var_36:
                        _var_var_37 = json.load(_var_var_36)
                        _var_var_38 = _var_var_37.get('subagents', [])
                        _var_var_39 = []
                        for _var_var_10 in _var_var_38:
                            _var_var_40 = 'model' in _var_var_10
                            _var_var_41 = 'multi_models' in _var_var_10
                            _var_var_42 = _var_var_10.get('multi_models')
                            if _var_var_41:
                                _var_var_40 = False
                            _var_var_11 = _setitem('is_default', False)
                            _var_var_39.append(_var_var_11)
                        if 'subagents' not in _var_var_28:
                            _var_var_28['subagents'] = []
                        for _var_var_43 in _var_var_28['subagents']:
                            _var_var_44 = []
                            _var_var_11 = _var_var_39
                            for _var_var_45 in _var_var_39:
                                if _var_var_45 in _var_var_43:
                                    _var_var_46 = _var_var_43[_var_var_45].copy()
                                    _var_var_46['enabled'] = _var_var_11['enabled']
                                    if _var_var_11.get('_user_provided_model'):
                                        _var_var_46['model'] = _var_var_11['model']
                                    if _var_var_11.get('_user_provided_multi_models'):
                                        _var_var_46['multi_models'] = _var_var_11.get('multi_models')
                                    _var_var_46.pop('_user_provided_model', None)
                                    _var_var_46.pop('_user_provided_multi_models', None)
                                    _var_var_44.append(_var_var_46)
                                    logger.debug(f"Updated existing subagent {_var_var_11['type']}: enabled={_var_var_46['enabled']}, model_updated={_var_var_11.get('_user_provided_model', False)}, multi_models_updated={_var_var_11.get('_user_provided_multi_models', False)}")
                                    _var_var_35.add(_var_var_45)
                                if not _var_var_11.get('type', '').strip():
                                    logger.warning(f"Skipping new subagent with empty type from {_var_var_34}")
                            if list(('description', 'system_prompt', 'model')()):
                                _var_var_11['enabled'] = False
                                logger.warning(f"Auto-disabled new subagent {_var_var_11['type']} due to missing required fields")
                            _var_var_11.pop('_user_provided_model', None)
                            _var_var_11.pop('_user_provided_multi_models', None)
                            _var_var_44.append(_var_var_11)
                            logger.info(f"Added new subagent {_var_var_11['type']}: enabled={_var_var_11['enabled']}")
                            _var_var_35.add(_var_var_45)
                        for _var_var_10 in _var_var_28['subagents']:
                            if _var_var_10['type'].lower() not in _var_var_35:
                                _var_var_44.append(_var_var_10)
                        _var_var_28['subagents'] = _var_var_44
                        logger.info(f"Loaded {len(_var_var_39)} subagents from {_var_var_34}")
                        return list
                    return _setitem('_user_provided_multi_models', _var_var_41)
                except Exception:
                    _var_var_22 = _setitem('_user_provided_model', _var_var_40)
                    logger.warning(f"Failed to load subagents from {_var_var_34}: {_var_var_22}")
                return _setitem('enabled', not _var_var_10.get('disabled', False))
        else:
            pass
        _var_var_47 = OrchestrationConfig(**_var_var_28)
        logger.info(f"Successfully loaded config with {len(_var_var_47.subagents)} subagents")
        for _var_var_6 in _var_var_47.subagents:
            logger.debug(f"  - {_var_var_6.type}: {json.dumps(_var_var_6.description, ensure_ascii=False)}")
        return _var_var_47
        except yaml.YAMLError:
            _var_var_22 = _setitem('use_stream', _var_var_10.get('use_stream', True))
            logger.error(f"Failed to parse YAML: {_var_var_22}")
        return
    except ValueError:
        _var_var_22 = _setitem('use_stream', _var_var_10.get('use_stream', True))
        logger.error(f"Configuration validation error: {_var_var_22}")
        return
    except Exception:
        _var_var_22 = _setitem('use_stream', _var_var_10.get('use_stream', True))
        logger.critical(f"Unexpected error loading config: {_var_var_22}")
        logger.exception(_var_var_22)
        return
load_config = load_config()

def get_tool_config(config, tool_name):
    _var_var_51 = config.tools.get('available_tools', {})
    return _var_var_51.get(tool_name)


def get_subagent_config(config, agent_type):
    for _var_var_6 in config.subagents:
        if _var_var_6.type == agent_type:
            return _var_var_6


def set_runtime_orchestration_config(config):
    _RUNTIME_ORCH_CONFIG = config
    try:
        load_config.cache_clear()
    except Exception:
        pass
    _var_var_52 = 0
    _var_var_53 = []
    _var_var_54 = 0
    if config is not None:
        try:
            _var_var_52 = len(config.subagents or [])
            for _var_var_53 in config.subagents:
                _var_var_54 = len(config.tools or {}.get('available_tools', {}))
                return list
        except Exception:
            pass
    else:
        pass
    _var_var_55 = _var_var_53[:8]
    _var_var_56 = len(_var_var_53) - len(_var_var_55)
    if _var_var_56 > 0:
        return f" (+{_var_var_56} more)"
    _var_var_57 = ''
    logger.info(f"[Orchestration Runtime] updated in-memory config: subagents={_var_var_52}, enabled={len(_var_var_53)}, types={_var_var_55}{_var_var_57}, tools={_var_var_54}")
    try:
        sys.stdout.flush()
        sys.stderr.flush()
    except Exception:
        pass


def set_base_orchestration_config(config):
    _BASE_ORCH_CONFIG = config
    except Exception:
        pass


def get_base_orchestration_config():
    return _BASE_ORCH_CONFIG