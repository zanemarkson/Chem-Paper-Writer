""" Deailing with Skills ... """

import os
import re
from dataclasses import dataclass
from typing import TypedDict
from functools import lru_cache
from pathlib import Path

from langchain_core.tools import BaseTool

from .util import extract_front_matter_text, parse_frontmatter
from tools import build_tool_catalog


# Some Macros

DEFAULT_SKILLS_DIR = Path(os.getenv("AGENT_TEAM_SKILLS_DIR",
                                    Path(__file__).resolve().parent.parent / "skills"))
FRONTMATTER_PATTERN = re.compile(r"\A---\n(.*?)\n---\n(.*)\Z", re.S)


# class for skills
@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    pre_defined_tools: tuple[str, ...]
    instructions: str


def load_skill(skill_path: Path, tool_catalog: dict[str, BaseTool]) -> Skill:
    """
    Load a skill from its SKILL.md file, validating its frontmatter and tools.

    Remember: This is SKILL, not TOOL! Hence frontmatter/meta data as well as instructions/body
    are loaded into the Skill object. The orchestrator will pick skills by their description, and
    the skill's instructions will be used to prompt the graduate student agent nodes.
    """

    m = extract_front_matter_text(skill_path)
    if not m:
        raise ValueError(f"{skill_path}: missing --- frontmatter ---")
    meta, body = parse_frontmatter(m.group(1)), m.group(2).strip()
    name = skill_path.parent.name
    if meta.get("name") != name:
        raise ValueError(f"{skill_path}: frontmatter name {meta.get('name')!r} != folder name {name!r}")
    if not meta.get("description"):
        raise ValueError(f"{skill_path}: description is required (the orchestrator picks skills by it)")
    if "tools" in meta:  # old key; silently ignoring it would leave the skill with no tools
        raise ValueError(f"{skill_path}: The field name 'tools' was deprecated; use 'pre_defined_tools' instead.")
    pre_defined = tuple(t.strip() for t in meta.get("pre_defined_tools", "").split(",") if t.strip())
    unknown = set(pre_defined) - tool_catalog.keys()
    if unknown:  
        # What we are checking here is that when reading through a skill definition, no tool is mentioned that is not in the tool catalog. 
        # The orchestrator will later check that the skill's pre_defined_tools are a subset of the allowed tools for the subtask.
        raise ValueError(f"{skill_path}: unknown tools {sorted(unknown)}; known: {sorted(tool_catalog)}")
    return Skill(name=name, description=meta["description"], pre_defined_tools=pre_defined, instructions=body)


def load_all_skills_from_dir(skills_dir: Path, tool_catalog: dict[str, BaseTool]) -> dict[str, Skill]:
    """Return {skill_name: Skill} for every skills_dir/*/SKILL.md."""
    if tool_catalog is None:
        tool_catalog = build_tool_catalog()
    skill_file_path_list = sorted(Path(skills_dir).glob("*/SKILL.md"))
    if not skill_file_path_list:
        raise ValueError(f"no skills found in {skills_dir}")
    return {path.parent.name: load_skill(path, tool_catalog) for path in skill_file_path_list} # All Skills (all_skill_objects)


def format_skill_catalog_for_prompt(all_skill_objects: dict[str, Skill]) -> str:
    """One entry per skill: name, description and predefined tools. Never the instructions.
    This is for the orchestrator prompt, not the specialist system prompt.
    """
    catalog_line_list = []
    for skill_definition in all_skill_objects.values():
        catalog_line_list.append(f"- {skill_definition.name}: {skill_definition.description}")
        catalog_line_list.append(f"    predefined tools: {', '.join(skill_definition.pre_defined_tools) or '(none)'}")
    return "\n".join(catalog_line_list)


def format_tool_descriptions_for_prompt(all_skill_objects: dict[str, Skill], tool_catalog: dict[str, BaseTool]) -> str:
    """
    One line per tool that at least one skill may use: '- name: docstring'.
    Note: Here we are not checking whether a tool requested by skill.md actually exists in the tool repository/catalog.
    Because, supposebly, earlier when creating the runtime context, a.k.a. the lab context, we have already
    called the function to build the tool catalog. Over there, we already checked the existence of "unknown"s.
    If there was unknown tool, the entire program would have already raised an error and stopped. 
    So here we can safely assume that all tools mentioned in skill.md are valid and exist in the tool catalog.
    """

    tool_names_mentioned_in_skills = sorted({
        tool_name for skill_definition in all_skill_objects.values() for tool_name in skill_definition.pre_defined_tools
    })
    TOOL_OBJECT_DICT = tool_catalog
    # BaseTool objects have a `description` attribute, which is used here to generate the prompt for the orchestrator.
    return "\n".join(
        f"- {tool_name}: {TOOL_OBJECT_DICT[tool_name].description}" for tool_name in tool_names_mentioned_in_skills
    ) or "(no tools)"
    









