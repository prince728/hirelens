import json
import re
import unicodedata
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path

ALIAS_FILE = Path(__file__).with_name("skill_aliases.json")


@dataclass
class NormalizedSkill:
    original: str
    canonical: str
    recognized: bool


@dataclass
class NormalizationResult:
    skills: list[NormalizedSkill] = field(default_factory=list)
    canonical: list[str] = field(default_factory=list)         
    unrecognized: list[str] = field(default_factory=list)        


def _key(text: str) -> str:
    text = unicodedata.normalize("NFKC", text).strip().lower()
    return re.sub(r"[\s._\-/]+", "", text)


@lru_cache(maxsize=1)
def _alias_map() -> dict[str, str]:
    table = json.loads(ALIAS_FILE.read_text(encoding="utf-8"))
    mapping: dict[str, str] = {}
    for canonical, aliases in table.items():
        for name in [canonical, *aliases]:
            k = _key(name)
            if k in mapping and mapping[k] != canonical:
                raise ValueError(
                    f"Alias clash in skill_aliases.json: '{name}' maps to both "
                    f"'{mapping[k]}' and '{canonical}'"
                )
            mapping[k] = canonical
    return mapping


def normalize_skill(name: str) -> NormalizedSkill:
    original = " ".join(name.split())
    canonical = _alias_map().get(_key(original))
    if canonical:
        return NormalizedSkill(original, canonical, True)
    return NormalizedSkill(original, original, False)


def normalize_skills(names: list[str]) -> NormalizationResult:
    result = NormalizationResult()
    seen: set[str] = set()
    seen_unknown: set[str] = set()

    for name in names:
        if not name or not name.strip():
            continue
        skill = normalize_skill(name)
        result.skills.append(skill)

        if skill.canonical.lower() not in seen:
            seen.add(skill.canonical.lower())
            result.canonical.append(skill.canonical)
        if not skill.recognized and skill.original.lower() not in seen_unknown:
            seen_unknown.add(skill.original.lower())
            result.unrecognized.append(skill.original)

    return result