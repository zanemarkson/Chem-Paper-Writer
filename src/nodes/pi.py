from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langgraph.runtime import Runtime
from langgraph.types import Command
from langgraph.graph import END

from typing import Literal
import logging
logger = logging.getLogger(__name__)

from .. import prompt_template
from ..header import ToDo, LabPlan, ManuscriptReview, LabContext
from ..header import AngryEmail, ResearchOutput, ResearchProgress

from ..skills import Skill, format_skill_catalog_for_prompt, format_tool_descriptions_for_prompt

from ..settings import MAX_PAPER_REV_EPOCH, MAX_CONCURRENT_GRAD_STUDENTS, GRAD_STUDENTS_MAX_ATTEMPTS

# # Overall State
# class ResearchProgress(TypedDict):
#     research_topic: str
#     next_steps: list[ToDo]
#     research_output_list: Annotated[list[ResearchOutput], merge_output]
#     postdoc_feedback: str
#     epoch: int
#     # okayed: bool
#     final_draft: str
#     ready_to_submit: bool
#     postdoc_fired: bool

# class LabPlan(BaseModel):
#     """
#     This is for the whole lab: a list of grad students, each with a skill, subtask, and tools.
#     """
#     rationales: str = Field(  default=""
#                             , description="Short explanation on why the chosen skills are selected. Also provide the reason why not others."
#                             )
#     plan: list[ToDo]



def PI(research_progress: ResearchProgress, runtime: Runtime[LabContext]):
    """The PI node: given the research topic and the current progress, assign skills and subtasks to grad students."""
    # 1. Gather information from the graph state, a.k.a. the research_progress TypedDict
    research_topic = research_progress["research_topic"]
    if not research_topic:
        raise ValueError("Research topic is empty. Cannot proceed.")
    epoch = research_progress["epoch"]
    if epoch is None or epoch < 0:
        raise ValueError("Invalid epoch. Cannot proceed.")
    postdoc_feedback = research_progress["postdoc_feedback"]
    if epoch == 0 and postdoc_feedback:
        postdoc_feedback = ""  # ignore feedback on the first round
    # okayed = research_progress["okayed"]
    wip_draft = research_progress["final_draft"]
    if not wip_draft:
        wip_draft = ""  # Set to empty string if no draft exists yet
    ready_to_submit = research_progress["ready_to_submit"]

    # 2. Gather information from the runtime context, a.k.a. the LabContext dataclass
    skill_catalog = runtime.context.skill_catalog
    tool_catalog = runtime.context.tool_catalog

    # 3. Check current progress
    ready_to_giveup = epoch >= MAX_PAPER_REV_EPOCH
    if ready_to_submit or ready_to_giveup:
        # Either we are ready to submit or ready to give up, we will just submit as is ...
        return Command(goto=END, update={
            "final_draft": wip_draft,
            "ready_to_submit": ready_to_submit,
            "postdoc_feedback": postdoc_feedback,
        })

    # 4. Assemble the prompt for the PI
    skill_catalog_str = format_skill_catalog_for_prompt(skill_catalog)
    tool_catalog_str = format_tool_descriptions_for_prompt(skill_catalog, tool_catalog)

    PI_system_prompt = prompt_template.PI_SYSTEM_TEMPLATE.format(
        skill_catalog=skill_catalog_str, tool_catalog=tool_catalog_str)

    PI_user_prompt = prompt_template.PI_USER_TEMPLATE.format(
        research_topic=research_topic)

    if postdoc_feedback and not ready_to_submit:
        previous_next_steps = research_progress["next_steps"]
        PI_replan_prompt = prompt_template.REPLAN_SUFFIX_TEMPLATE.format(
            previous_plan=previous_next_steps, postdoc_feedback=postdoc_feedback)
    else:
        PI_replan_prompt = ""

    # 5. Call the LLM to get the next plan
    next_epoch_lab_plan = runtime.context.research_llm.with_structured_output(LabPlan).invoke(
        [SystemMessage(content=PI_system_prompt), HumanMessage(content=PI_user_prompt + "\n" + PI_replan_prompt)]
    )

    if not isinstance(next_epoch_lab_plan, LabPlan):
        raise TypeError(f"Expected LabPlan, got {type(next_epoch_lab_plan)}")

    # 6. Return the next plan (actually needs cleaning up ...)
    # Need to make sure the tools needed in the plan are actually available in the tool catalog, and that the skills are valid.

    return {"next_steps": next_epoch_lab_plan.plan,
            "epoch": epoch+1,
            "pi_thoughts": AIMessage(content=next_epoch_lab_plan.rationales)}

