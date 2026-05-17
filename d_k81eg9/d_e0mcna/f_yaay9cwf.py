import logging
from pathlib import Path
from typing import Optional
logger = logging.getLogger(__name__)

class ManagerCompactLoader:
    def __init__(self, memories_dir):
        if memories_dir is None:
            from d_is4skz.f_fr36k254 import resolve_workspace_dir
            _var_var_1 = Path(resolve_workspace_dir())
            memories_dir = _var_var_1 / 'memories'
        self.memories_dir = memories_dir
        _var_var_1 = self.memories_dir.parent
        self.soul_path = _var_var_1 / 'SOUL.md'
        self.memory_path = _var_var_1 / 'MEMORY.md'

    def load_soul(self):
        return self._load_file(self.soul_path, 'SOUL')

    def load_memory(self):
        _var_var_2 = self._load_file(self.memory_path, 'MEMORY')
        _var_var_3 = self._load_rules_bundle()
        if _var_var_2 and _var_var_3:
            return f"{_var_var_2}\n\n{_var_var_3}"
        if _var_var_3:
            return _var_var_3
        return _var_var_2

    def load_manager_lessons(self, max_chars):
        _var_var_4 = self._load_file(self.memories_dir / 'manager-lessons.md', 'manager-lessons').strip()
        _var_var_5 = []
        _var_var_6 = self.memories_dir.parent / 'Manager' / 'lessons.jsonl'
        if _var_var_6.exists():
            try:
                import json as _var_var_7
                for _var_var_8 in _var_var_6.read_text(encoding='utf-8').strip().splitlines():
                    _var_var_8 = _var_var_8.strip()
                    if not _var_var_8:
                        pass
                try:
                    _var_var_9 = _var_var_7.loads(_var_var_8)
                    _var_var_10 = _var_var_9.get('topic', '')
                    _var_var_11 = _var_var_9.get('lesson', '')
                    if _var_var_10 and _var_var_11:
                        _var_var_5.append(f"- **{_var_var_10}**: {_var_var_11}")
                except Exception:
                    pass
            except Exception:
                logger.warning(f"Failed to load Manager lessons.jsonl: {_var_var_12}")
        else:
            pass
        if not _var_var_4:
            if not _var_var_5:
                return ''
        if not _var_var_4:
            _var_var_13 = '\n'.join(_var_var_5)
        else:
            pass
        if not _var_var_5:
            _var_var_13 = _var_var_4
        else:
            pass
        _var_var_14 = max_chars - len(_var_var_4) - 20
        if _var_var_14 > 100:
            _var_var_15 = '\n'.join(_var_var_5)
            if len(_var_var_15) > _var_var_14:
                _var_var_15 = _var_var_15[-_var_var_14:]
                _var_var_16 = _var_var_15.find('\n')
                if _var_var_16 != -1:
                    _var_var_15 = _var_var_15[_var_var_16 + 1:]
                _var_var_15 = f"(... earlier entries truncated ...)\n{_var_var_15}"
            _var_var_13 = f"{_var_var_4}\n\n{_var_var_15}"
        else:
            _var_var_13 = _var_var_4
        if len(_var_var_13) <= max_chars:
            return _var_var_13
        return _var_var_13[:max_chars].rsplit('\n', 1)[0] + '\n(... truncated ...)'

    def load_memories_directory_listing(self):
        if not self.memories_dir.exists():
            logger.info(f"Memories dir not found: {self.memories_dir}")
            return ''
        _var_var_17 = []
        for _var_var_18 in sorted(self.memories_dir.iterdir()):
            if _var_var_18.is_file():
                _var_var_17.append(f"- {_var_var_18.name}")
            if _var_var_18.is_dir():
                _var_var_17.append(f"- {_var_var_18.name}/")
        if not _var_var_17:
            return ''
        _var_var_19 = '\n'.join(_var_var_17)
        logger.info(f"Loaded memories directory listing: {len(_var_var_17)} entries")
        return _var_var_19

    def load_project_lessons(self, project_name):
        _var_var_20 = self.memories_dir.parent / project_name / 'lessons.jsonl'
        if not _var_var_20.exists():
            return ''
        try:
            _var_var_21 = _var_var_20.read_text(encoding='utf-8').strip().splitlines()
            if not _var_var_21:
                return ''
        import json as _var_var_7
        _var_var_17 = []
        for _var_var_8 in _var_var_21:
            _var_var_8 = _var_var_8.strip()
            if not _var_var_8:
                pass
        try:
            _var_var_9 = _var_var_7.loads(_var_var_8)
            _var_var_10 = _var_var_9.get('topic', '')
            _var_var_11 = _var_var_9.get('lesson', '')
            if _var_var_10 and _var_var_11:
                _var_var_17.append(f"- **{_var_var_10}**: {_var_var_11}")
        except Exception:
            pass
        if not _var_var_17:
            return ''
        logger.info(f"Loaded {len(_var_var_17)} lessons for project {project_name}")
        return '\n'.join(_var_var_17)
        except Exception:
            logger.warning(f"Failed to load lessons for project {project_name}: {_var_var_12}")
            return ''

    def load_active_task_skills(self):
        _var_var_22 = self.memories_dir.parent / 'task-skills'
        if not _var_var_22.exists():
            return ''
        try:
            import yaml as _var_var_23
        except ImportError:
            logger.warning('PyYAML not available, cannot load task skills')
        _var_var_17 = []
        for _var_var_18 in sorted(_var_var_22.iterdir()):
            if not _var_var_18.is_dir():
                pass
        _var_var_24 = _var_var_18 / 'state.yaml'
        if not _var_var_24.exists():
            _var_var_25 = _var_var_18 / 'SKILL.md'
            if _var_var_25.exists():
                _var_var_17.append(f"- {_var_var_18.name}: SKILL.md exists (no state.yaml)")
        try:
            _var_var_26 = _var_var_23.safe_load(_var_var_24.read_text(encoding='utf-8'))
            if not (_var_var_26 and isinstance(_var_var_26, dict)):
                pass
            _var_var_27 = _var_var_26.get('status', 'unknown')
            if _var_var_27 == 'completed':
                pass
            _var_var_28 = _var_var_26.get('current_phase', '?')
            _var_var_29 = _var_var_26.get('current_step', '?')
            _var_var_17.append(f"- {_var_var_18.name}: status={_var_var_27} | phase={_var_var_28} | step={_var_var_29}\n  File: {_var_var_24}")
        except Exception:
            _var_var_12 = ''
            logger.warning(f"Failed to load task skill state {_var_var_24}: {_var_var_12}")
        if not _var_var_17:
            return ''
        logger.info(f"Loaded {len(_var_var_17)} active task skills")
        return '\n'.join(_var_var_17)

    def _load_rules_bundle(self):
        _var_var_30 = self.memories_dir / 'rules'
        if not _var_var_30.exists():
            logger.info(f"Rules dir not found: {_var_var_30}")
            return ''
        _var_var_31 = []
        for _var_var_32 in sorted(_var_var_30.glob('*.md')):
            _var_var_13 = self._load_file(_var_var_32, f"rule:{_var_var_32.name}")
            if not _var_var_13:
                pass
        try:
            _var_var_33 = _var_var_32.relative_to(self.memories_dir.parent)
        except ValueError:
            _var_var_33 = _var_var_32.name
        _var_var_31.append(f"## {_var_var_33}\n\n{_var_var_13}")
        if not _var_var_31:
            return ''
        logger.info(f"Loaded {len(_var_var_31)} rule files for MEMORY injection")
        return '# Memory Rules\n\n' + '\n\n'.join(_var_var_31)

    def _load_file(path, label):
        if not path.exists():
            logger.info(f"{label} file not found: {path}")
            return ''
        try:
            _var_var_13 = path.read_text(encoding='utf-8')
            logger.info(f"Loaded {label} from {path} ({len(_var_var_13)} chars)")
            return _var_var_13.strip()
        except Exception:
            logger.warning(f"Failed to load {label} from {path}: {_var_var_12}")
            return ''
    _load_file = ('path', Path, 'label', str, 'return', str)()


def format_template_sections(soul, memory):
    _var_var_31 = []
    if soul:
        _var_var_31.append('**SOUL (agent identity, preserved by code)**:')
        _var_var_31.append(soul)
        _var_var_31.append('')
    if memory:
        _var_var_31.append('**MEMORY (long-term memory, preserved by code)**:')
        _var_var_31.append(memory)
        _var_var_31.append('')
    if not _var_var_31:
        return '(no template sections extracted)'
    return '\n'.join(_var_var_31)


def format_memories_directory(listing, memories_dir):
    if not listing:
        return ''
    if memories_dir:
        return f"`{memories_dir}`"
    _var_var_34 = 'workspace memories'
    return f"\n---\n**Available Memory Files** ({_var_var_34}):\n{listing}\n"


def format_soul(soul):
    if not soul:
        return ''
    return f"\n---\n**SOUL (Agent Identity)**:\n{soul}\n"


def format_memory(memory):
    if not memory:
        return ''
    return f"\n---\n**MEMORY (Long-term Memory)**:\n{memory}\n"


def format_project_lessons(lessons):
    if not lessons:
        return ''
    return f"\n---\n**Project Lessons** (accumulated insights from previous sessions):\n{lessons}\n"


def format_active_task_skills(task_skills):
    if not task_skills:
        return ''
    return f"\n---\n**Active Task Skills** (resume these before starting new work):\n{task_skills}\nIMMEDIATE: Use `task_skill read {{skill_id}}` to check state, then read SKILL.md and continue execution.\n"