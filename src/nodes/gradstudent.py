
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from langgraph.runtime import Runtime
from langgraph.types import Command
from langgraph.graph import END, START
from langchain.agents import create_agent

from typing import Literal
import logging
logger = logging.getLogger(__name__)

from .. import prompt_template
from ..header import ToDo, LabPlan, ManuscriptReview, LabContext
from ..header import AngryEmail, ResearchOutput, ResearchProgress

from ..skills import Skill, format_skill_catalog_for_prompt, format_tool_descriptions_for_prompt

from ..settings import MAX_PAPER_REV_EPOCH, MAX_CONCURRENT_GRAD_STUDENTS, GRAD_STUDENTS_MAX_ATTEMPTS

# class ToDo(BaseModel):
#     """This is for 1 grad student: a skill from the pool, the subtask, and the tools it can use."""
#     skill: str = Field(description="Name of a skill from the catalog")
#     subtask: str = Field(description="The concrete piece of the research topic this graduate student must handle")
#     tools: list[str] = Field(default_factory=list, description=TOOLS_DESCRIPTION)

# class AngryEmail(TypedDict):
#     postdoc_feedback: str
#     todo: ToDo
#     research_topic: str

# class ResearchOutput(TypedDict):
#     manuscript: str
#     subtask: str
#     skill: str

def GradStudent(angry_email: AngryEmail, runtime: Runtime[LabContext]):

    # 1. Gather information from the private "input" object, 
    # which is supposed to be a ToDo pydantic model send in via the "Send" command in the Graph.
    # This "Send" part will be written in the Graph definition, not in the PI node definition.
    skill_name = angry_email["todo"].skill
    subtask = angry_email["todo"].subtask
    available_tools = angry_email["todo"].tools
    research_topic = angry_email["research_topic"]
    postdoc_feedback = angry_email["postdoc_feedback"]

    # [Note]: The "plan"/angry email that is passed in here is constructed during ther Send operation in Graph definition
    # ... all details were actually grabbed from the State, a.k.a the ResearchProgress ... including the LabPlan ...
    # That means ... when PI node generated the team plan and attach back to the graph state, PI should have already 
    # verified whether the tools are in the tool catalog or toolbox. Yes, grad student can check again, but since all
    # the info, including the tools and skills were sent in via angry email, grad student will have to assume PI has
    # already taken care of the verification/normalization


    # 2. Gather information from the runtime context, a.k.a. the LabContext dataclass
    skill_catalog = runtime.context.skill_catalog
    tool_catalog = runtime.context.tool_catalog

    # 3. Validate the skill and tools against the catalog. 
    # // Like I said, I can do this check here, but grad student could just assume PI has already done this.
    if skill_name not in skill_catalog:
        raise ValueError(f"Unknown skill {skill_name!r}; known skills: {sorted(skill_catalog)}")
    if not all(tool in tool_catalog for tool in available_tools):
        unknown_tools = [tool for tool in available_tools if tool not in tool_catalog]
        raise ValueError(f"Unknown tools {unknown_tools!r}; known tools: {sorted(tool_catalog)}")

    # 4. Prepare the prompt for the graduate student agent
    skill = skill_catalog[skill_name]
    graduate_student_system_prompt = skill.instructions
    graduate_student_user_prompt = prompt_template.GRAD_STUDENT_USER_TEMPLATE.format(research_topic=research_topic, subtask=subtask)
    
    if postdoc_feedback:
        graduate_student_manuscript_review_prompt = prompt_template.GRAD_STUDENT_MANUSCRIPT_REVIEW_TEMPLATE.format(postdoc_feedback=postdoc_feedback)
        graduate_student_user_prompt = graduate_student_user_prompt + '\n' + graduate_student_manuscript_review_prompt

    # 5. LLM and invoke ... maybe react
    this_llm = runtime.context.research_llm

    if available_tools:
         available_tools_objects = [tool_catalog[itool] for itool in available_tools]
         graduate_student_agent = create_agent(this_llm, available_tools_objects, system_prompt=graduate_student_system_prompt)
         graduate_student_agent_final_state = graduate_student_agent.invoke({"messages": [HumanMessage(graduate_student_user_prompt)]})
         manuscript_draft_text = graduate_student_agent_final_state["messages"][-1].text
    else:
        this_response = this_llm.invoke([SystemMessage(graduate_student_system_prompt), 
                                         HumanMessage(graduate_student_user_prompt)])
        manuscript_draft_text = this_response.text

    # 6. Return out
    return {"research_output_list": [{
        "skill": skill_name,
        "subtask": subtask,
        "manuscript": manuscript_draft_text,
    }]}
    
