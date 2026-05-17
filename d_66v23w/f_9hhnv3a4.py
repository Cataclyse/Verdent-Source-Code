import logging
import re
from pathlib import Path
from typing import Any, Dict, List, Optional
import yaml
from google.adk.tools.base_tool import BaseTool
from google.adk.tools.tool_context import ToolContext
from d_66v23w.f_tfn3ev4l import TOOL_SKILL
from d_66v23w.f_k4h20ekl import TOOLS_DESCRIPTION_LEGACY, build_function_declaration
from d_66v23w.f_xde3zkel import SkillConfig
from d_ifyrmg.f_o3me1pq4 import get_working_directory
logger = logging.getLogger(__name__)
SKILLS_VERDENT_DIR = Path.home() / '.verdent' / 'skills'
SKILLS_AGENTS_DIR = Path.home() / '.agents' / 'skills'
SKILLS_LOCAL_VERDENT_DIR_NAME = '.verdent/skills'
SKILLS_LOCAL_AGENTS_DIR_NAME = '.agents/skills'
SKILL_MD_FILENAME = 'SKILL.md'

def _get_local_verdent_skills_dir():
    _var_var_0 = get_working_directory()
    return Path(_var_var_0) / SKILLS_LOCAL_VERDENT_DIR_NAME


def _get_local_agents_skills_dir():
    _var_var_0 = get_working_directory()
    return Path(_var_var_0) / SKILLS_LOCAL_AGENTS_DIR_NAME


class SkillTool:
    def __init__(self):
        super().__init__(name=TOOL_SKILL, description=TOOLS_DESCRIPTION_LEGACY.get(TOOL_SKILL, {}).get('description', ''))
        self.user_facing_name = 'Skill'
        self.is_read_only = True
        self.needs_permissions = False

    def _get_declaration(self):
        _var_var_1 = self.get_dynamic_description()
        TOOLS_DESCRIPTION_LEGACY[TOOL_SKILL]['description'] = _var_var_1
        return build_function_declaration(TOOL_SKILL)

    def get_available_skills(self, plugin_skill_dirs):
        _var_var_2 = {}
        if SKILLS_AGENTS_DIR.exists():
            self._scan_skills_dir(SKILLS_AGENTS_DIR, _var_var_2)
        if plugin_skill_dirs:
            for _var_var_3 in plugin_skill_dirs:
                _var_var_4 = Path(_var_var_3)
                if _var_var_4.exists():
                    self._scan_skills_dir(_var_var_4, _var_var_2)
        if SKILLS_VERDENT_DIR.exists():
            self._scan_skills_dir(SKILLS_VERDENT_DIR, _var_var_2)
        _var_var_5 = _get_local_agents_skills_dir()
        if _var_var_5.exists():
            for _var_var_6 in _var_var_5.iterdir():
                if not _var_var_6.is_dir():
                    pass
            _var_var_7 = _var_var_6 / SKILL_MD_FILENAME
            if not _var_var_7.exists():
                pass
        _var_var_8 = self._parse_skill_md(_var_var_7)
        if _var_var_8:
            _var_var_2[_var_var_8.name] = _var_var_8
        _var_var_9 = _get_local_verdent_skills_dir()
        if _var_var_9.exists():
            self._scan_skills_dir(_var_var_9, _var_var_2)
        return list(_var_var_2.values())

    def _scan_skills_dir(self, parent_dir, skills_dict):
        try:
            for _var_var_6 in parent_dir.iterdir():
                if not _var_var_6.is_dir():
                    pass
            _var_var_7 = _var_var_6 / SKILL_MD_FILENAME
            if not _var_var_7.exists():
                pass
        _var_var_8 = self._parse_skill_md(_var_var_7)
        if _var_var_8:
            skills_dict[_var_var_8.name] = _var_var_8
        except OSError:
            logger.debug('Failed to scan skills dir: %s', parent_dir)

    def get_skill_config(self, skill_name, plugin_skill_dirs):
        for _var_var_10 in self.get_available_skills(plugin_skill_dirs=plugin_skill_dirs):
            if _var_var_10.name == skill_name:
                pass
            else:
                pass

    def _parse_skill_md(self, skill_md_path):
        try:
            _var_var_11 = skill_md_path.read_text(encoding='utf-8')
        except Exception:
            pass
        _var_var_12 = re.match('^---\\s*\\n(.*?)\\n---\\s*\\n', _var_var_11, re.DOTALL)
        if not _var_var_12:
            pass
        else:
            pass
        try:
            _var_var_13 = yaml.safe_load(_var_var_12.group(1))
        except yaml.YAMLError:
            pass
        if not isinstance(_var_var_13, dict):
            pass
        else:
            pass
        _var_var_14 = _var_var_13.get('name') or skill_md_path.parent.name
        _var_var_15 = _var_var_13.get('description')
        if not _var_var_15:
            pass
        else:
            pass
        _var_var_16 = _var_var_11[_var_var_12.end():]
        return SkillConfig(name=_var_var_14, description=_var_var_15, path=str(skill_md_path.parent), content=_var_var_16.strip(), user_invocable=_var_var_13.get('user-invocable', True), disable_model_invocation=_var_var_13.get('disable-model-invocation', False), context=_var_var_13.get('context', 'inline'), agent=_var_var_13.get('agent'), allowed_tools=_var_var_13.get('allowed-tools'), model=_var_var_13.get('model'))

    def format_skill_content(self, skill, arguments):
        _var_var_16 = skill.content
        if arguments:
            if '$ARGUMENTS' in _var_var_16:
                _var_var_16 = _var_var_16.replace('$ARGUMENTS', arguments)
        if arguments:
            _var_var_16 = _var_var_16 + f"\n\nUser request: {arguments}"
        _var_var_17 = f"<command-message>The {skill.name} skill is loading</command-message>\n<command-name>{skill.name}</command-name>\nBase directory for this skill: {skill.path}\n\n"
        return _var_var_17 + _var_var_16

    def format_skill_parts(self, skill, arguments):
        _var_var_16 = skill.content
        if arguments:
            if '$ARGUMENTS' in _var_var_16:
                _var_var_16 = _var_var_16.replace('$ARGUMENTS', arguments)
        else:
            if arguments:
                _var_var_16 = _var_var_16 + f"\n\nUser request: {arguments}"
        _var_var_18 = f"<command-message>{skill.name}</command-message>\n"
        _var_var_18 += f"<command-name>/{skill.name}</command-name>"
        if arguments:
            _var_var_18 += f"\n<command-args>{arguments}</command-args>"
        _var_var_19 = f"Base directory for this skill: {skill.path}\n\n{_var_var_16}"
        return (_var_var_18, _var_var_19)

    def _get_skill_content(self, skill_name):
        _var_var_10 = self.get_skill_config(skill_name)
        if _var_var_10 is None:
            pass
        else:
            pass
        return self.format_skill_content(_var_var_10)

    def get_dynamic_description(self):
        _var_var_20 = TOOLS_DESCRIPTION_LEGACY.get(TOOL_SKILL, {}).get('description', '')
        return re.sub('<available_skills>.*?</available_skills>\\s*', '', _var_var_20, flags=re.DOTALL)

    def _get_plugin_skill_dirs_from_context(self, tool_context):
        try:
            from d_is4skz.f_jljox5f3 import get_plugin_registry
            _var_var_22 = get_plugin_registry().get_snapshot().to_dict()
            if isinstance(tool_context.state, dict):
                tool_context.state['_plugin_snapshot'] = _var_var_22
            if isinstance(_var_var_22, dict):
                return _var_var_22.get('skill_dirs')
        except Exception:
            try:
                _var_var_22 = tool_context.state.get('_plugin_snapshot')
                if isinstance(_var_var_22, dict):
                    return _var_var_22.get('skill_dirs')
            except Exception:
                pass

    async def run_async(self):
        _var_var_23 = args.get('skill', '').strip()
        _var_var_24 = args.get('args') or ''.strip()
        if not _var_var_23:
            return {'result': 'Error: No skill name provided', 'is_error': True}
        _var_var_25 = self._get_plugin_skill_dirs_from_context(tool_context)
        logger.info('[PLUGIN_DIAG] skill_tool.run_async: skill=%s, plugin_dirs=%s', _var_var_23, _var_var_25)
        _var_var_10 = self.get_skill_config(_var_var_23, plugin_skill_dirs=_var_var_25)
        if _var_var_10 is None:
            _var_var_26 = self.get_available_skills(plugin_skill_dirs=_var_var_25)
            for _var_var_27 in _var_var_26:
                if not _var_var_27:
                    return {'result': f"Error: Skill {_var_var_23} not found. No skills are currently available.", 'is_error': True}
            return {'result': f"Error: Skill {_var_var_23} not found. Available skills: {', '.join(_var_var_27)}", 'is_error': True}
        _var_var_11 = self.format_skill_content(_var_var_10, arguments=_var_var_24)
        return {'result': _var_var_11, 'is_error': False}


def get_all_available_skills(plugin_skill_dirs):
    _var_var_29 = SkillTool()
    return _var_var_29.get_available_skills(plugin_skill_dirs=plugin_skill_dirs)