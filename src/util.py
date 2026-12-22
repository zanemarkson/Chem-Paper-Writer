""" Some auxiliary util functions """

import os
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


# Some Macros
FRONTMATTER_PATTERN = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.S) # re.S makes . match newlines


# Extract Front Matter from SKILL.md
def extract_front_matter_text(skill_path: Path) -> re.Match[str] | None:
    regex_string = FRONTMATTER_PATTERN 
    fm = regex_string.match(skill_path.read_text(encoding="utf-8"))
    return fm

# Parse Front Matter into Dict
def parse_frontmatter(block: str) -> dict[str, str]:
    meta = {}
    for line in block.splitlines():
        if line.strip():
            key, _, value = line.partition(":")
            meta[key.strip()] = value.strip()
    return meta













