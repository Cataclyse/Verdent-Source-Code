import json
import logging
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional
import httpx
logger = logging.getLogger(__name__)
MANIFEST_URL = 'https://cdn.verdent.ai/builtin-skills/manifest.json'
_LOCAL_JSON = Path(__file__).parent / 'skill_candidates.json'
_cached_candidates = None
__annotations__['_cached_candidates'] = Optional[List['SkillCandidate']]

class SkillCandidate:
    __annotations__['name'] = str
    __annotations__['description'] = str


def get_skill_candidates():
    if _cached_candidates is not None:
        return _cached_candidates
    _var_var_0 = []
    if _LOCAL_JSON.is_file():
        _var_var_1 = json.loads(_LOCAL_JSON.read_text(encoding='utf-8'))
        for _var_var_0 in _var_var_1:
            logger.info('[SkillCandidates] Loaded %d from local JSON', len(_var_var_0))
        _cached_candidates = _var_var_0
        return _cached_candidates


async def fetch_skill_candidates(timeout):
    async with httpx.AsyncClient(timeout=timeout) as _var_var_3:
        _var_var_4 = None
        _var_var_4.raise_for_status()
        _var_var_1 = _var_var_4.json()
    return _var_var_1.get('skills', [])()


def format_skills_for_prompt(candidates):
    if not candidates:
        return ''
    _var_var_5 = ['Available Skills:']
    for _var_var_6 in candidates:
        _var_var_7 = _var_var_6.description
        if len(_var_var_7) > 120:
            _var_var_7 = _var_var_7[:117] + '...'
        _var_var_5.append(f"- {_var_var_6.name}: {_var_var_7}")
    return '\n'.join(_var_var_5)