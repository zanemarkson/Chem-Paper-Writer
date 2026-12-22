""" header.h """
from functools import lru_cache
from pathlib import Path

from typing import Literal, Annotated, TypedDict
from pydantic import BaseModel, Field, create_model
from dataclasses import dataclass

from langchain_core.language_models import BaseChatModel
from langchain_core.tools import BaseTool

from .skills import Skill, load_skill, load_all_skills_from_dir, format_skill_catalog_for_prompt, format_tool_descriptions_for_prompt
from tools import build_tool_catalog

# == Illustration of how data structures are flowing I/O through the graph == #





# == Header for defining some of those data types used for requesting LLM structured output == #
TOOLS_DESCRIPTION = ("Tools this specialist gets for this subtask, chosen only from that skill's "
                     "allowed tools; empty if the subtask needs none")

class ToDo(BaseModel):
    """This is for 1 grad student: a skill from the pool, the subtask, and the tools it can use."""
    skill: str = Field(description="Name of a skill from the catalog")
    subtask: str = Field(description="The concrete piece of the research topic this graduate student must handle")
    tools: list[str] = Field(default_factory=list, description=TOOLS_DESCRIPTION)


class LabPlan(BaseModel):
    """
    This is for the whole lab: a list of grad students, each with a skill, subtask, and tools.
    """
    rationales: str = Field(  default=""
                            , description="Short explanation on why the chosen skills are selected. Also provide the reason why not others."
                            )
    plan: list[ToDo]


class ManuscriptReview(BaseModel):
    """
    This is the feedback from the postdoc on the merged manuscript draft, and what to do next.
    """
    ready_to_submit: bool = Field(description="True if the merged manuscript is good enough to submit; false if it needs another round")
    postdoc_feedback: str = Field(description="What is missing or wrong, and which skills should change next round")
    final_draft: str = Field(description="The best merged manuscript draft based on graduate students' outputs so far")


# == Graph State and Runtime Context for the agent nodes == #

# Individual Input "State" for grad students / PostDoc (pass into agent nodes in place of system state)
class AngryEmail(TypedDict):
    postdoc_feedback: str
    todo: ToDo
    topic: str


# Individual Output from grad students / PostDoc
class ResearchOutput(TypedDict):
    manuscript: str
    # subtask: str
    # skill: str



# auxiliary function to help define graph state (ResearchProgress)
def merge_output( existing: list[ResearchOutput] | None,
                  delta: list[ResearchOutput] | None) -> list[ResearchOutput]:
    """Reducer for parallel writes: append"""
    if delta is None:
        return []
    return (existing or []) + delta


# Overall State
class ResearchProgress(TypedDict):
    topic: str
    next_steps: list[ToDo]
    outcome: Annotated[list[ResearchOutput], merge_output]
    postdoc_feedback: str
    epoch: int
    # okayed: bool
    final_draft: str
    ready_to_submit: bool
    postdoc_fired: bool



@dataclass
class LabContext:
    """ 
    Runtime Context Runtime[Context] that holds information helping the graph executing 
    & setting up stage for skills and tools.

    IMPORTANT: Here the skill catalog is a list of Skill objects, which are loaded from the SKILL.md files in the skills directory.
    They are the actual Skill objects, not just names. This is the only place the complete Skill objects are stored, 
    such that they can be passed into the agent nodes for use in their tasks.
    """
    research_llm: BaseChatModel
    review_llm: BaseChatModel
    skill_catelog: dict[str, Skill]
    tool_catelog: dict[str, BaseTool]


def create_lab_context(research_llm: BaseChatModel, review_llm: BaseChatModel, skills_dir: Path = Path("skills")) -> LabContext:
    """Create a LabContext with the skill catalog and tool catalog loaded from the skills directory."""
    tool_catalog = build_tool_catalog()
    skill_catalog = load_all_skills_from_dir(skills_dir, tool_catalog)
    return LabContext(research_llm=research_llm, review_llm=review_llm, skill_catelog=skill_catalog, tool_catelog=tool_catalog)







